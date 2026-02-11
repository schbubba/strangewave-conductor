import json
from backend.env import load_env
from backend.core.system_info import SystemInfo
from backend.devices.device_registry import DeviceRegistry
from backend.data.db_context import DbContext
from backend.core.fuzzy_match_service import FuzzyMatchService
from backend.base_service import BaseService

VALID_NODE_ROLES = {"standalone", "server", "client"}

class ApiContext(BaseService):
    _instance = None
    _initialized = False
    
    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            instance = super().__new__(cls)
            cls._instance = instance
        return cls._instance
       
    def __init__(self):

        if ApiContext._initialized:
            return

        super().__init__(self)

        self.env = load_env()
        self.sys_info = SystemInfo()

        self.suppress_connection_errors = self.env.SUPPRESS_ASYNCIO_CONNECTION_ERRORS

        self.node_role = self.env.NODE_ROLE
        self.server_address = self.env.SERVER_ADDRESS

        self.cache_dir = self.env.CACHE_DIRECTORY
        self.config_dir = self.env.CONFIG_DIRECTORY
        self.ffmpeg_path = self.env.FFMPEG_PATH
        
        self.enable_debug = self.env.ENABLE_DEBUG
        self.enable_ssdp = self.env.ENABLE_SSDP
        self.enable_ssl = self.env.ENABLE_SSL
        self.enable_intent = self.env.ENABLE_INTENT
        self.enable_media = self.env.ENABLE_MEDIA
        self.enable_sse = self.env.ENABLE_SSE
        self.enable_gpu = self.env.ENABLE_GPU

        self.model_name1 = self.env.MODEL_NAME1
        self.model_merged_path1 = self.env.MODEL_MERGED_PATH1
        self.model_path1 = self.env.MODEL_PATH1
        
        self.model_name2 = self.env.MODEL_NAME2
        self.model_merged_path2 = self.env.MODEL_MERGED_PATH2
        self.model_path2 = self.env.MODEL_PATH2

        self.api_port = self.env.API_PORT

        self.log_dir = self.env.API_LOG_DIRECTORY
        self.base_path = self.env.API_PATH
        self.cert_path = self.env.API_CERT_PATH
        self.key_path = self.env.API_KEY_PATH

        self.ui_path = self.env.UI_PATH
        self.media_open_external = self.env.MEDIA_OPEN_EXTERNAL

        self.db_path = self.env.DB_PATH
        self.sync_schema = self.env.SYNC_SCHEMA

        if self.node_role not in VALID_NODE_ROLES:
            raise ValueError(f"Invalid NODE_ROLE: {self.node_role}. Must be one of {VALID_NODE_ROLES}")

        self.db = DbContext(self.db_path, sync_schema=self.sync_schema)
        self.semantic_router = FuzzyMatchService()
        self.devices = DeviceRegistry(self.db, self.cache_dir, self.config_dir) 

        self.services = [
            self.db,
            self.semantic_router
        ]


    async def initialize(self):
        return await super().initialize()
    
    async def shutdown(self):
        return await super().shutdown()


    @property
    def is_server(self):
        return self.node_role == 'server'

    @property
    def is_client(self):
        return self.node_role == 'client'
    
    @property
    def is_standalone(self):
        return self.node_role == 'standalone'