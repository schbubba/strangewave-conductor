import asyncio
import json
import time
import websockets
import logging

logger = logging.getLogger(__name__)

class WebSocketClient:
    def __init__(self, interface_uuid, ssl_ctx=None, max_reconnect_attempts=3, reconnect_delay=1.0):
        self.interface_uuid = interface_uuid
        self.ssl_ctx = ssl_ctx
        self.max_reconnect_attempts = max_reconnect_attempts
        self.reconnect_delay = reconnect_delay

        self.ws = None
        self.connected = False
        self.last_seen = None
        self.last_url = None

        self._lock = asyncio.Lock()
        self._reconnecting = False

    async def connect(self, url):
        async with self._lock:
            self.last_url = url
            if self.connected:
                return

            self.ws = await websockets.connect(url, ssl=self.ssl_ctx)
            self.connected = True
            self.last_seen = time.time()
            logger.info(f"WebSocket connected to {url}")

    async def _reconnect(self):
        """Internal reconnection logic - tries to reconnect to last known URL"""
        if self._reconnecting or not self.last_url:
            return False

        async with self._lock:
            if self._reconnecting:
                return False
            self._reconnecting = True

        try:
            for attempt in range(self.max_reconnect_attempts):
                try:
                    logger.info(f"Reconnection attempt {attempt + 1}/{self.max_reconnect_attempts}")
                    self.ws = await websockets.connect(self.last_url, ssl=self.ssl_ctx)
                    self.connected = True
                    self.last_seen = time.time()
                    logger.info("Reconnection successful")
                    return True
                except Exception as e:
                    logger.warning(f"Reconnection attempt {attempt + 1} failed: {e}")
                    if attempt < self.max_reconnect_attempts - 1:
                        await asyncio.sleep(self.reconnect_delay * (2 ** attempt))  # Exponential backoff
            
            logger.error("All reconnection attempts failed")
            return False
        finally:
            self._reconnecting = False

    async def ensure_connected(self):
        """Check connection and attempt reconnection if needed"""
        if self.connected:
            return True
        
        if not self.last_url:
            raise RuntimeError("No URL to reconnect to")
        
        return await self._reconnect()

    async def send(self, payload: dict | str):
        if not await self.ensure_connected():
            raise RuntimeError("WebSocket not connected and reconnection failed")

        data = payload
        if isinstance(payload, dict):
            data = json.dumps(payload)

        try:
            await self.ws.send(data)
            self.last_seen = time.time()
            await asyncio.sleep(0.10)
        except websockets.ConnectionClosed:
            self.connected = False
            # Try to reconnect once and retry send
            if await self._reconnect():
                await self.ws.send(data)
                self.last_seen = time.time()
            else:
                raise

    async def listen(self, timeout: float | None = None):
        """
        Wait for a message.
        Returns parsed JSON or raw text.
        Returns None on timeout.
        """
        if not await self.ensure_connected():
            raise RuntimeError("WebSocket not connected and reconnection failed")

        try:
            if timeout is not None:
                message = await asyncio.wait_for(self.ws.recv(), timeout)
            else:
                message = await self.ws.recv()

            self.last_seen = time.time()

            # Auto-parse JSON if possible
            try:
                return json.loads(message)
            except Exception:
                return message

        except asyncio.TimeoutError:
            return None

        except websockets.ConnectionClosed:
            self.connected = False
            self.ws = None
            raise

    async def close(self):
        """Explicitly close the connection"""
        async with self._lock:
            if self.ws:
                await self.ws.close()
            self.connected = False
            self.ws = None
            logger.info("WebSocket connection closed")