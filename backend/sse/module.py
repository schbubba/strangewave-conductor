import json
import asyncio
import aiohttp
from aiohttp import web, ClientSession, ClientTimeout
from backend.api.api_context import ApiContext
from backend.api.response_status import Status
from backend.api.api_request import ApiRequest
from backend.base_service import BaseService
from backend.sse.routes import setup_routes
from backend.sse.sse_service import SSEService


class SSEModule(BaseService):
    def __init__(self, context: ApiContext, app: web.Application):
        super().__init__(context)
        self.context = context
        self.app = app

        self.sse_service = None

    async def initialize(self):
        await setup_routes(self, self.context, self.app)

        if self.context.enable_sse:
            self.sse_service = SSEService()
            self.services.append(self.sse_service)

        return await super().initialize()
    
    async def shutdown(self):
        return await super().shutdown()
    
    async def handle_sse(self, request):
        if not self.context.enable_sse or not self.sse_service:
            return self._get_response(Status.SERVICE_UNAVAILABLE)
        try:
            response = web.StreamResponse()
            response.headers['Content-Type'] = 'text/event-stream'
            response.headers['Cache-Control'] = 'no-cache'
            response.headers['Connection'] = 'keep-alive'
            
            await response.prepare(request)
            
            queue = asyncio.Queue()
            await self.sse_service.register(queue)
            
            while True:
                data = await queue.get()
                await response.write(f'data: {json.dumps(data)}\n\n'.encode('utf-8'))
        except asyncio.CancelledError:
            print("Client disconnected")
        except Exception as e:
            print(f"SSE Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            await self.sse_service.unregister(queue)
            await response.write_eof()
        
        return response
