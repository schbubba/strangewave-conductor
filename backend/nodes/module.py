import json
import asyncio
import aiohttp
from aiohttp import web, ClientSession, ClientTimeout
from backend.api.api_context import ApiContext
from backend.api.response_status import Status
from backend.api.api_request import ApiRequest
from backend.base_service import BaseService
from backend.nodes.routes import setup_routes



class SSEModule(BaseService):
    def __init__(self, context: ApiContext, app: web.Application):
        super().__init__(context)
        self.context = context
        self.app = app


    async def initialize(self):
        await setup_routes(self, self.context, self.app)
        return await super().initialize()
    
    async def shutdown(self):
        return await super().shutdown()
    

    async def handle_register_node(self, request: web.Request):
        data = await request.json()
        node_id = data.get('node_id')
        if not node_id:
            return web.json_response({'status': Status.ERROR, 'message': 'node_id is required'}, status=400)
        
        # For simplicity, we just store the node_id in memory. In a real application, you'd want to persist this.
        # self.context.nodes[node_id] = {'devices': []}
        # return web.json_response({'status': Status.SUCCESS, 'message': f'Node {node_id} registered successfully'})
        return web.json_response({'status': Status.SUCCESS, 'message': f'Node {node_id} registered successfully'})
    
    async def handle_get_node_devices(self, request: web.Request):
        node_id = request.match_info.get('node_id')
        # node = self.context.nodes.get(node_id)
        # if not node:
        #     return web.json_response({'status': Status.ERROR, 'message': 'Node not found'}, status=404)
        
        # return web.json_response({'status': Status.SUCCESS, 'devices': node['devices']})
        return web.json_response({'status': Status.SUCCESS, 'devices': []})