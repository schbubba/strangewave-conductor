# websocket_provider.py
import base64
import ssl
import time
import asyncio
import copy
import logging
from typing import Any
from jsonpath_ng import parse

from backend.core.device_configs import replace_variables
from backend.authentication.providers.base_auth_provider import BaseAuthProvider
from backend.data.db_context import DbContext
from backend.dto.device_config import AuthStep, Interface, ResponseHandling
from backend.dto.device_description import Meta
from backend.core.websocket_client import WebSocketClient
from backend.core.websocket_client_manager import WebSocketClientManager

logger = logging.getLogger(__name__)

class WebSocketProvider(BaseAuthProvider):
    """Generic WebSocket provider with configurable authentication flow"""

    def __init__(self, context: DbContext, interface: Interface, meta: Meta):
        super().__init__(context, interface, meta)
        self.token: str = None
        self.ws_manager = WebSocketClientManager()
        self.ws: WebSocketClient = None
        self._connection_lock = asyncio.Lock()

    def _extract_from_path(self, data: dict, path: str) -> Any:
        keys = path.split(".")
        result = data
        for key in keys:
            if isinstance(result, dict):
                result = result.get(key)
            else:
                return None
        return result

    async def ensure_connection(self) -> bool:
        """Check if connected and reconnect if necessary"""
        if self.ws and self.ws.connected:
            return True
        
        logger.info("Connection lost, attempting to reconnect with full auth flow")
        return await self.connect()

    async def connect(self) -> bool:
        """Execute authentication flow from config"""
        async with self._connection_lock:
            data = self.meta.to_dict()

            name = self.interface.name
            if self.interface.encoding == "base64":
                name_bytes = name.encode("utf-8")
                base64_bytes = base64.b64encode(name_bytes)
                name = base64_bytes.decode("utf-8")

            self.token = await self.get_token()
            data["name"] = name
            data["token"] = self.token

            interface: Interface = copy.copy(self.interface)
            self.interface = replace_variables(data, interface)

            self.ws = self.ws_manager.get_client(
                interface_uuid=self.interface.uuid,
                ssl_ctx=self.insecure_ssl_context()
            )
            
            auth = self.interface.authentication

            if auth is None or auth.type in (None, "none"):
                if not self.ws.connected:
                    await self._connect(self.interface.url)
                return True
            
            if self.token:
                step = self.interface.authentication.steps[0]
                url = f"{self.interface.url}{step.payload}"
                await self._connect(url)
                return True

            for step in self.interface.authentication.steps:
                if step.action == "connect":
                    url = f"{self.interface.url}{step.payload}"
                    await self.ws.connect(url)
                elif step.action == "send":
                    await self.ws.send(step.payload)
                elif step.action == "wait":
                    await asyncio.sleep(step.timeout / 1000)
                elif step.action == "listen":
                    await self._listen_for_response(step)
            
            return True

    async def _connect(self, url):
        connect = self.interface.connect
        if not connect:
            await self.ws.connect(url)
            return

        for step in self.interface.connect.steps:
            if step.action == "connect":
                url = f"{self.interface.url}{step.payload}"
                await self.ws.connect(url)
            elif step.action == "wait":
                await asyncio.sleep(step.timeout / 1000)

    async def _listen_for_response(self, step: AuthStep):
        response = step.response_handling
        if not response:
            return

        timeout_ms = step.timeout or 5000
        end = time.monotonic() + timeout_ms / 1000

        while time.monotonic() < end:
            message = await self.ws.listen(timeout=10)
            print(message)
            if await self._handle_response(message, response):
                return

    async def _handle_response(self, message: dict, response: ResponseHandling) -> bool:
        identifier = response.event_identifier
        if identifier:
            if message.get(identifier.field) != identifier.value:
                return False

        extraction = response.data_extraction
        if extraction:
            expr = parse(extraction.path)
            value = expr.find(message)[0].value
            await self.save_token(value)
        return True

    async def send(self, payload: str | dict, retry_on_failure=True):
        """Send payload with automatic reconnection on failure"""
        try:
            await self.ensure_connection()
            await self.ws.send(payload)
        except Exception as e:
            if retry_on_failure:
                logger.warning(f"Send failed, attempting reconnection: {e}")
                if await self.connect():
                    await self.ws.send(payload)
                else:
                    raise RuntimeError("Failed to reconnect after send failure")
            else:
                raise

    async def listen(self, timeout: float | None = None) -> dict:
        """Listen for messages with automatic reconnection"""
        await self.ensure_connection()
        return await self.ws.listen(timeout)

    async def close(self):
        """Close the WebSocket connection"""
        if self.ws:
            await self.ws.close()

    def insecure_ssl_context(self) -> ssl.SSLContext:
        """
        SSL context that disables certificate validation.
        Required for Samsung WSS (self-signed certs).
        """
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx