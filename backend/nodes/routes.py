from aiohttp import web

from backend.api.api_context import ApiContext
from backend.client_headers import client_headers

async def setup_routes(module, context: ApiContext, app: web.Application):
    app.router.add_post(f'{module.context.base_path}/nodes/register', module.handle_register_node)
    app.router.add_get(f'{module.context.base_path}/nodes/{{node_id}}/devices', module.handle_get_node_devices)