from enum import Enum
from typing import Any, Literal
from aiohttp import web
import asyncio
import json


class EventData:
    type: Literal['intent', 'notification', 'question']
    action: Literal['resume', 'play', 'pause', 'close']
    data: Any

class SSEService:
    def __init__(self):
        self.clients = set()
    
    async def register(self, queue):
        self.clients.add(queue)
    
    async def unregister(self, queue):
        self.clients.discard(queue)
    
    async def broadcast(self, event_data: EventData):
        for queue in self.clients:
            await queue.put(event_data)

sse_manager = SSEService()

async def handle_sse(request):
    response = web.StreamResponse()
    response.headers['Content-Type'] = 'text/event-stream'
    response.headers['Cache-Control'] = 'no-cache'
    response.headers['Connection'] = 'keep-alive'
    
    await response.prepare(request)
    
    queue = asyncio.Queue()
    await sse_manager.register(queue)
    
    try:
        while True:
            data = await queue.get()
            await response.write(f'data: {json.dumps(data)}\n\n'.encode('utf-8'))
    except asyncio.CancelledError:
        pass
    finally:
        await sse_manager.unregister(queue)
        await response.write_eof()
    
    return response

# Trigger events from anywhere in your code:
# await sse_manager.broadcast({'type': 'media_update', 'id': 123})