import os
import json
from aiohttp import web
from backend.api.api_context import ApiContext

from backend.intent.intent_parsers import INTENT_PARSERS
from backend.api.response_status import Status

from backend.base_service import BaseService

from backend.frontend.routes import setup_routes

class ClientModule(BaseService):
    def __init__(self, context: ApiContext, app: web.Application):
        super().__init__(context)
        
        self.context = context
        self.app = app
        
    async def initialize(self):
        await setup_routes(self, self.context, self.app)
        return await super().initialize()
    
    async def shutdown(self):
        return await super().shutdown()
    

    async def serve_manifest(self, request):
        return web.FileResponse(os.path.join(self.context.ui_path, "manifest.json"))

    async def serve_favicon_png(self, request):
        return web.FileResponse(os.path.join(self.context.ui_path, "favicon.png"))
    
    # Also serve favicon if you have one
    async def serve_favicon(self, request):
        return web.FileResponse(os.path.join(self.context.ui_path, "favicon.ico"))

    # Handler to serve index.html for SPA routing
    async def serve_spa(self, request):
        return web.FileResponse(os.path.join(self.context.ui_path, "index.html"))        
    # --------------------------------------------------