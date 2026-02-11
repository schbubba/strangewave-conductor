import hashlib
import json
from aiohttp import web
from multidict import CIMultiDictProxy
from backend.data.entities import Client
from typing import Optional

class ApiRequest:
    def __init__(self, request: web.Request):
        self.request = request
        self._client: Client = None
        self._app_state: Optional[str] = None
        self._intent: Optional[str] = None

    async def initialize(self):
        self._client = await Client.query().filter(Client.client_uuid == self.client_id).first()
        self._json_data = None
        if self.headers.get('Content-Type', None) == 'application/json':
            try:
                self._json_data = await self.request.json()
                if self._json_data and "app_state" in self._json_data.keys():
                    self._app_state = json.dumps(self._json_data.get("app_state"))
                else:
                    self._app_state = self.client.app_state if self.client and self.client.app_state else self._get_new_app_state()
                if self.json_data and "intent" in self._json_data.keys():
                    self._intent = self._json_data.get("intent", None)
            except Exception:
                self._app_state = self.client.app_state if self.client and self.client.app_state else self._get_new_app_state()
    
    @property
    def version(self):
        return self.request.version
    
    @property
    def keep_alive(self):
        return self.request.keep_alive

    @property
    def _prepare_hook(self):
        return self.request._prepare_hook

    @property
    def _payload_writer(self):
        return self.request._payload_writer

    @property
    def method(self):
        return self.request.method

    @property
    def query(self):
        return self.request.query

    @property
    def json_data(self):
        """Access the parsed JSON data"""
        return self._json_data
    

    @property
    def headers(self) -> CIMultiDictProxy[str]:
        return self.request.headers
    
    @property
    def user_agent(self) -> Optional[str]:
        key = "User-Agent"
        return self.headers.get(key, None)

    @property
    def remote(self) -> Optional[str]:
        return self.request.remote

    @property
    def client_id(self) -> Optional[str]:
        return self._get_client_id()

    @property
    def device_uuid(self) -> Optional[str]:
        key = "device_uuid"
        return self.request.match_info.get(key, None)
    
    @property
    def item_id(self):
        key = "item_id"
        return self.request.match_info.get(key, None) 

    @property
    def client(self) -> Optional[Client]:
        return self._client

    @property
    def app_state(self) -> Optional[str]:
        return self._app_state
        
    @property
    def intent(self) -> Optional[str]:
        return self._intent

    @property
    def has_range(self) -> bool:
        return "Range" in self.headers.keys()
    
    @property
    def media_id(self) -> Optional[str]:
        return self.request.match_info.get('media_id', None)
    
    @property
    def range(self) -> Optional['range']:
        range_string = self.headers.get('Range')
        bytes_parts = range_string.split('=')
        range_parts = bytes_parts[1].split('-')
        start_string = range_parts[0]
        stop_string = range_parts[1]
        start = int(start_string, 0)
        stop = int(stop_string, 0)
        return range(start, stop)

    def _get_client_id(self) -> Optional[str]:
        data = f"{self.remote}_{self.user_agent}"
        return hashlib.sha256(data.encode()).hexdigest()[:32]
    
    def _get_new_app_state(self):
        return json.dumps({
            "clientUUID": self.client_id, 
            "remoteTabIndex": 2, 
            "videoTimes": [], 
            "devices": []
        })
