import json
import asyncio
import aiohttp
from aiohttp import web, ClientSession, ClientTimeout
from backend.api.api_context import ApiContext
from backend.api.response_status import Status
from backend.api.api_request import ApiRequest
from backend.base_service import BaseService
from backend.media.routes import setup_routes
from backend.media.media_registry import MediaRegistry
from backend.media.media_service import MediaService

class MediaModule(BaseService):
    def __init__(self, context: ApiContext, app: web.Application):
        super().__init__(context)
        self.context = context
        self.app = app

        self.media_registry = None
        self.media_service = None

    async def initialize(self):
        await setup_routes(self, self.context, self.app)
        if self.context.enable_media:
            self.media_registry = MediaRegistry(self.context.cache_dir)
            
            # Initialize transcoding service
            from backend.media.transcode_service import TranscodingService
            transcode_service = TranscodingService(self.context)
            
            # Initialize media service with transcoding support
            self.media_service = MediaService(
                self.context.cache_dir, 
                self.media_registry,
                transcode_service
            )

            self.services.append(self.media_registry)
            self.services.append(transcode_service)
            self.services.append(self.media_service)

        return await super().initialize()
    
    async def shutdown(self):
        return await super().shutdown()

    async def handle_image(self, request):
        if not self.context.enable_media or not self.media_registry or not self.media_service:
            return self._get_response(Status.SERVICE_UNAVAILABLE)
        
        image_id = request.match_info.get("image_id")

        if not image_id:
            return self._get_response(Status.NOT_FOUND)

        url = self.media_registry.get_image_url(image_id)
        if not url:
            return self._get_response(Status.NOT_FOUND)
            
        async with ClientSession(timeout=ClientTimeout(total=5)) as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    raise web.HTTPNotFound()
                content_type = resp.headers.get("Content-Type", "").split(";")[0]
                if not content_type.startswith("image/"):
                    raise web.HTTPUnsupportedMediaType()

                response = web.StreamResponse(
                    status=200,
                    reason="OK",
                    headers={
                        "Content-Type": content_type,
                        "Cache-Control": "public, max-age=86400"
                    }
                )

                await response.prepare(request)

                async for chunk in resp.content.iter_chunked(1024):
                    await response.write(chunk)
                
        await response.write_eof()
        return response

    async def handle_media(self, request):
        """Main handler for media requests - delegates to MediaService
        
        The MediaService handles:
        - Progressive downloading (matches Swift DownloadManager)
        - Threshold-based readiness (3% + 3 second delay)
        - Streaming from file being downloaded
        - Proper HTTP status codes (206 for Range requests)
        """
        if not self.context.enable_media or not self.media_registry or not self.media_service:
            return self._get_response(Status.SERVICE_UNAVAILABLE)
        
        # Delegate everything to MediaService which implements Swift's logic
        # return await self.media_service.serve_media(request)
        return await self.media_service.serve_media(request)