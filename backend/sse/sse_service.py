from enum import Enum
from typing import Any, Literal
from aiohttp import web
import asyncio
import json
from singleton_decorator import singleton
from backend.api.api_request import ApiRequest


class EventData:
    type: Literal['intent', 'notification', 'question']
    action: Literal['resume', 'play', 'pause', 'close', 'download_complete']
    data: Any
    
    def to_dict(self):
        """Convert EventData to dictionary for JSON serialization"""
        return {
            'type': self.type,
            'action': self.action,
            'data': self.data
        }

@singleton
class SSEService:
    def __init__(self):
        self.clients = {}  # Changed to dict to track client_id -> queue mappings
    
    async def register(self, client_id: str, queue):
        """Register a client with their queue"""
        if client_id not in self.clients:
            self.clients[client_id] = []
        self.clients[client_id].append(queue)
        print(f"SSE: Client {client_id} registered. Total clients: {sum(len(q) for q in self.clients.values())}")
    
    async def unregister(self, client_id: str, queue):
        """Unregister a client's queue"""
        if client_id in self.clients:
            self.clients[client_id].remove(queue)
            if not self.clients[client_id]:
                del self.clients[client_id]
        print(f"SSE: Client {client_id} unregistered. Total clients: {sum(len(q) for q in self.clients.values())}")
    
    async def broadcast(self, event_data: EventData, client_id: str = None):
        """
        Broadcast event to specific client or all clients
        
        Args:
            event_data: The event to send
            client_id: If provided, send only to this client. If None, broadcast to all.
        """
        if client_id:
            # Send to specific client
            queues = self.clients.get(client_id, [])
            event_data.data["clientUUID"] = client_id
            print(f"SSE: Broadcasting to client {client_id}, {len(queues)} connections")
        else:
            # Broadcast to all clients
            queues = [q for client_queues in self.clients.values() for q in client_queues]
            print(f"SSE: Broadcasting to all clients, {len(queues)} total connections")
        
        for queue in queues:
            try:
                await queue.put(event_data)
            except Exception as e:
                print(f"SSE: Failed to queue event: {e}")

    async def handle_sse(self, request: ApiRequest):
        """Handle SSE connection from a client"""
        # Get client_id from query params or use client_id from request
        client_id = request.query.get('clientId') or getattr(request, 'client_id', 'default')
        
        print(f"SSE: New connection from client {client_id}")
        
        response = web.StreamResponse()
        response.headers['Content-Type'] = 'text/event-stream'
        response.headers['Cache-Control'] = 'no-cache'
        response.headers['Connection'] = 'keep-alive'
        response.headers['X-Accel-Buffering'] = 'no'  # Disable nginx buffering
        
        await response.prepare(request)
        
        # Send initial connection confirmation
        try:
            initial_data = {
                'type': 'connected',
                'action': 'connection_established',
                'data': {'clientId': client_id}
            }
            await response.write(f'data: {json.dumps(initial_data)}\n\n'.encode('utf-8'))
        except Exception as e:
            print(f"SSE: Failed to send initial message: {e}")
        
        queue = asyncio.Queue()
        await self.register(client_id, queue)  # FIX: Use self instead of sse_manager
        
        try:
            # Keep connection alive and process events
            while True:
                try:
                    # Wait for event with timeout for heartbeat
                    data = await asyncio.wait_for(queue.get(), timeout=30.0)
                    
                    # FIX: Convert EventData to dict before JSON serialization
                    if isinstance(data, EventData):
                        message = data.to_dict()
                    else:
                        message = data
                    
                    json_data = json.dumps(message)
                    await response.write(f'data: {json_data}\n\n'.encode('utf-8'))
                    print(f"SSE: Sent event to {client_id}: {data.type if isinstance(data, EventData) else 'unknown'}")
                    
                except asyncio.TimeoutError:
                    # Send heartbeat to keep connection alive
                    await response.write(': heartbeat\n\n'.encode('utf-8'))
                    
        except asyncio.CancelledError:
            print(f"SSE: Connection cancelled for {client_id}")
        except Exception as e:
            print(f"SSE: Error in connection for {client_id}: {e}")
        finally:
            await self.unregister(client_id, queue)  # FIX: Use self instead of sse_manager
            try:
                await response.write_eof()
            except:
                pass
        
        return response

# Global instance for easy access from other modules
sse_manager = SSEService()


# Usage examples:
# 
# Send to specific client:
# await sse_manager.broadcast(event_data, client_id="64d3fd470f72a9d6445b6b4472118f12")
#
# Broadcast to all clients:
# await sse_manager.broadcast(event_data)