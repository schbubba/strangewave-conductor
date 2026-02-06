from aiohttp import web

from backend.api.api_context import ApiContext
from backend.client_headers import client_headers

async def setup_routes(module, context: ApiContext, app: web.Application):
    app.router.add_post(f'{context.base_path}/devices/{{device_uuid}}/intent', client_headers(module.handle_intent))
    