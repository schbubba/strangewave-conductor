import json
import asyncio
import aiohttp
from aiohttp import web, ClientSession, ClientTimeout
from backend.api.api_context import ApiContext
from backend.api.response_status import Status
from backend.api.api_request import ApiRequest
from backend.base_service import BaseService
from backend.sse.routes import setup_routes
from backend.sse.sse_service import SSEService, EventData, sse_manager


class SSEModule(BaseService):
    def __init__(self, context: ApiContext, app: web.Application):
        super().__init__(context)
        self.context = context
        self.app = app

        self.sse_service = None

    async def initialize(self):
        await setup_routes(self, self.context, self.app)

        if self.context.enable_sse:
            # Use the global sse_manager instance
            self.sse_service = sse_manager
            self.services.append(self.sse_service)

        return await super().initialize()
    
    async def shutdown(self):
        return await super().shutdown()
    

    async def test(self, request: ApiRequest):
        for progress in range(0, 101):
            data = EventData()
            data.type = 'intent'
            data.action = 'download_progress'
            data.data = {
                "itemId": "test",
                "message": f"Download progress: {progress}%",
                "progress": str(progress),
            }

            await self.sse_service.broadcast(
                data,
                client_id=request.client_id
            )

            # control speed here
            await asyncio.sleep(0.05)  # 50ms = ~5 seconds total

        return self._get_response(Status.SUCCESS)


    async def handle_sse(self, request):
        """Handle SSE connection requests"""
        if not self.context.enable_sse or not self.sse_service:
            return self._get_response(Status.SERVICE_UNAVAILABLE)

        return await self.sse_service.handle_sse(request)