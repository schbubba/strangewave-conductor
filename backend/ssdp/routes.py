from aiohttp import web

from backend.api.api_context import ApiContext
from backend.client_headers import client_headers

async def setup_routes(module, context: ApiContext, app: web.Application):
        module.app.router.add_static('/device_cache',context.cache_dir, show_index=False)
        module.app.router.add_get(f'{context.base_path}/devices', client_headers(module.get_devices))