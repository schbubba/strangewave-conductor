from aiohttp import web

from backend.api.api_context import ApiContext
from backend.client_headers import client_headers

async def setup_routes(module, context: ApiContext, app: web.Application):
    app.router.add_get(f"{context.base_path}/devices/image/{{image_id}}", module.handle_image)
    app.router.add_get(f"{context.base_path}/devices/media/{{media_id:.*}}", client_headers(module.handle_media))