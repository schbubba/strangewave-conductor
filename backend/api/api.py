from datetime import datetime
import json
import logging

from backend.core.log_exceptions import log_exceptions
from backend.data.entities import *
from backend.core.asyncio_windows_fix import suppress_asyncio_connection_errors

from backend.api.base_api import BaseApi
from backend.api.api_context import ApiContext
from backend.api.api_request import ApiRequest
from backend.api.response_status import Status
from backend.client_headers import client_headers

from backend.frontend.module import ClientModule
from backend.intent.module import IntentModule
from backend.media.module import MediaModule
from backend.ssdp.module import SSDPModule
from backend.sse.module import SSEModule

@log_exceptions
class Api(BaseApi):
    def __init__(self, context: ApiContext):
        if context.suppress_connection_errors:
            suppress_asyncio_connection_errors()

        super().__init__(context)

    async def setup_routes(self):
        """Setup all API routes"""
        self.app.router.add_get(f"{self.context.base_path}/ping", self.ping)
        self.app.router.add_post(f"{self.context.base_path}/handshake", client_headers(self.handshake))
        
        self.app.router.add_post(f'{self.context.base_path}/error', self.handle_error)
        self.app.router.add_post(f'{self.context.base_path}/debug', self.handle_debug)        

        self.app.router.add_get(f'{self.context.base_path}/state', client_headers(self.get_state))
        self.app.router.add_post(f'{self.context.base_path}/state', client_headers(self.save_state))

    async def handshake(self, request: ApiRequest):
        data = { "client_id": request.client_id }

        client: Client = request.client
        client, insert = (client, False) if client else (Client(), True)

        if insert:
            client.client_uuid = request.client_id
            client.app_state = request.app_state
            client.created_at = datetime.now()
            await client.insert()

        return self._get_response(Status.SUCCESS, data)

    async def ping(self, request: ApiRequest):
        return self._get_response(Status.SUCCESS)

    async def handle_debug(self, request):
        data = await request.json()

        print(json.dumps(data, indent=2))

        return self._get_response(Status.SUCCESS)

    async def handle_error(self, request):
        data = await request.json()

        print(data)
        return self._get_response(Status.SUCCESS)

    async def get_state(self, request: ApiRequest):
        try:
            data = {"app_state": json.loads(request.app_state)}
            return self._get_response(Status.SUCCESS, data)

        except Exception as e:
            print(e)
            pass

        return self._get_response(Status.NOT_FOUND)        

    async def save_state(self, request: ApiRequest):
        client = request.client        
        if client:
            client.app_state = request.app_state
            await client.update()
            return self._get_response(Status.SUCCESS)

        return self._get_response(Status.BAD_REQUEST)

    async def initialize(self):
        self.service_types = [
            SSDPModule,
            ClientModule,
            IntentModule,
            MediaModule,
            SSEModule
        ]

        return await super().initialize()