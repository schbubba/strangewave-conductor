import os
from aiohttp import web

from backend.api.api_context import ApiContext
from backend.client_headers import client_headers

async def setup_routes(module, context: ApiContext, app: web.Application):
    app.router.add_static("/assets",  path=os.path.join(module.context.ui_path, "assets"), name="assets")
    app.router.add_get("/manifest.json", module.serve_manifest)
    app.router.add_get("/favicon.ico", module.serve_favicon)
    app.router.add_get("/favicon.png", module.serve_favicon_png)

    app.router.add_get("/", module.serve_spa)
    app.router.add_get('/{path:.*}', module.serve_spa)

