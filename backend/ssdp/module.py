import json
import asyncio
import aiohttp
from aiohttp import web, ClientSession, ClientTimeout
from backend.core.log_exceptions import log_exceptions
from backend.core.cache_control_manager import CacheControlManager
from backend.api.response_status import Status
from backend.dto.device_config import Interface
from backend.dto.device_description import Device
from backend.api.api_context import ApiContext
from backend.api.api_request import ApiRequest
from backend.base_service import BaseService
from backend.ssdp.ssdp_service import SSDPService
from backend.ssdp.routes import setup_routes

@log_exceptions
class SSDPModule(BaseService):
    def __init__(self, context: ApiContext, app: web.Application):
        super().__init__(context)
        self.app = app

        self.config_manager = None
        self.ssdp_service = None

    async def initialize(self):
        if self.context.enable_ssdp:
            self.cache_manager = CacheControlManager(self.context, self.context.devices, self.context.cache_dir)
            self.ssdp_service = SSDPService(self.context, self.app, self.cache_manager)
        
            self.services.append(self.cache_manager)
            self.services.append(self.ssdp_service)

        await setup_routes(self, self.context, self.app)
        
        return await super().initialize()
    
    async def shutdown(self):
        return await super().shutdown()
    

    async def get_devices(self, request: ApiRequest):
        grouped_devices: dict[str, Device] = {}
        grouped_interfaces: dict[str, list[Interface]] = {}
        devices = []
        db_devices: list[Device] = await self.context.db.devices.query().all()

        for device in db_devices:
            key = f"{device.ip_address}_{device.friendly_name}"
            grouped_devices[key] = device

            manager = await self.context.devices.get(device.uuid)
            
            if key not in grouped_interfaces:
                grouped_interfaces[key] = []
            
            if manager and manager.interfaces:
                grouped_interfaces[key].extend(manager.interfaces)

        for key, grouped_device in grouped_devices.items():
            interface_type = grouped_interfaces[key][0].type if grouped_interfaces[key] else "remote"
            device = {}
            device["type"] = interface_type
            device["ip_address"] = grouped_device.ip_address
            device["uuid"] = grouped_device.uuid
            device["friendly_name"] = grouped_device.friendly_name
            device["applications"] = []
            
            # Use a set to track unique app IDs
            seen_app_ids = set()
            
            for interface in grouped_interfaces.get(key, []):
                if interface.applications:
                    for app in interface.applications:
                        # Only add if we haven't seen this app ID before
                        if app.id not in seen_app_ids:
                            seen_app_ids.add(app.id)
                            device["applications"].append(app.to_dict())
            
            devices.append(device)

        return self._get_response(Status.SUCCESS, devices)
