import os
import pathlib
from typing import Dict
import yaml
from backend.data.db_context import DbContext
from backend.core.device_configs import match_config
from backend.dto.device_config import Capability, Deviceconfig, Interface
from backend.dto.device_description import Meta
from backend.base_service import BaseService
from backend.authentication.service_factory import ServiceFactory
from backend.data.entities import Device
from fuzzywuzzy import fuzz

class DeviceManager:
    def __init__(self, db_context: DbContext, cache_dir: str, config_dir: str, uuid: str):
        self.uuid = uuid

        self.context = db_context
        self.cache_dir = cache_dir
        self.config_dir = config_dir

        self.configurations: list[Deviceconfig] = []

        self.devices: Dict[str, Device] = {}
        self.interfaces = []
        self.services: dict[str, BaseService] = {}
        self.interface_to_udn = {}

    async def initialize(self):
        await self._load_devices()
        await self._load_configurations()
        await self._get_interfaces()
        
    async def shutdown(self):
        pass

    async def _load_devices(self):
        devices: list[Device] = []
        device: Device = await Device.query().filter(Device.uuid == self.uuid).first()
        if device:
            devices: list[Device] = await Device.query().filter(
                Device.ip_address == device.ip_address,
                Device.friendly_name == device.friendly_name
            ).all()
        
        self.devices = dict((d.udn, d) for d in devices) if device else {}


    async def _load_configurations(self):
        self.configurations = []
        path = pathlib.Path(self.config_dir)
        files = [f for f in path.iterdir() if f.is_file() and f.name.lower().endswith(".yaml")]

        for f in files:
            with open(f, 'r', encoding="utf-8") as file:
                config_data = file.read()
            config = yaml.safe_load(config_data)

            self.configurations.append(Deviceconfig.load_config(config))


    async def _get_interfaces(self):
        self.interfaces = []
        for udn, device in self.devices.items():
            for config in self.configurations:
                matched_config = await match_config(config, device)
                
                if matched_config:
                    interface = matched_config.interface
                    self.interfaces.append(interface)
                    
                    # Map the interface to its device UDN
                    self.interface_to_udn[interface.uuid] = udn
                    
                    # Create a service for THIS specific interface
                    service = ServiceFactory.create_service(
                        self.context, 
                        interface, 
                        device.get_meta()
                    )
                    # Store service by interface ID, not UDN
                    self.services[interface.uuid] = service
        
        # Sort interfaces by priority (highest first)
        self.interfaces = sorted(
            self.interfaces, 
            key=lambda iface: iface.priority, 
            reverse=True
        )


    async def _get_services(self) -> dict[str, BaseService]:
        await self._get_services()
        for udn, device in self.devices.items():
            if device and device.uuid == self.uuid:
                print(f"Device Type: {device.device_type}")
                for interface in self.interfaces:
                    service = ServiceFactory.create_service(self.context, interface, device.get_meta())
                    self.services[interface.uuid] = service

    async def _get_service_by_capability(self, name) -> tuple[BaseService | None, Capability | None]:
        # Iterate in priority order (already sorted)
        for interface in self.interfaces:
            for capability in interface.capabilities:
                if capability.name == name:
                    # Get the service for THIS interface
                    service = self.services.get(interface.uuid)
                    if service:
                        return service, capability
        
        return None, None
        
    def get_apps(self):
        capabilities = list() 
        applications = list()

        for interface in self.interfaces:
            for capability in interface.capabilities:
                capabilities.append({"name": capability.name})
            if interface.applications:
                for application in interface.applications:
                    applications.append({"id": application.id, "name": application.name})
                    
        return applications

    def translate_capability(self, name):
        map = {
            "mute_off": {
                "name": "set_mute",
                "params": ["0"]
            },
            "mute_on": {
                "name": "set_mute",
                "params": ["1"]
            },
            "power_off": {
                "name": "send_key",
                "params": ["power"]
            },
            "power_on": {
                "name": "send_key",
                "params": ["power"]
            }
        }
        if name in map.keys():
            return map[name]
        
        return None

    async def execute_capability(self, name: str, params=None):
        """Execute a capability with given parameters"""
        map_result = self.translate_capability(name)
        if map_result:
            name = map_result.get("name")
            params = map_result.get("params", params)

        print(f"Device UUID: {self.uuid}")
        print(f"Looking for capability: {name}")
        print(f"Available services: {list(self.services.keys())}")
        print(f"Available interfaces: {len(self.interfaces)}")

        capability: Capability = None
        service, capability = await self._get_service_by_capability(name)
        
        apps = self.get_apps()
        if name in ["launch_app", "close_app"]:
            scores = {}
            request_name = params[0].replace("_", " ")
            print(f"Requested name: {request_name}")
            for app in apps:
                ratio = fuzz.ratio(app.get("name"), request_name)
                scores[app.get("id")] = ratio
            matched_id = max(scores, key=scores.get)
            params = [ matched_id ]

        if service and not service.connected:
            await service.connect()

        if name == "send_key":
            if isinstance(params, list):
                for param in params:
                    await self.send_key(service, key=param)
            else:
                return await self.send_key(service, key=params)
        else:
            if isinstance(params, list):
                for param in params:
                    args = {}
                    for p in capability.params:
                        args[p.name] = param if p.is_capability_param else p.default
                    return await service.execute_capability(name, **args)
            else:
                args = {}
                print(params)
                for k, v in params.items():
                    args[k] = v
                for p in capability.params:
                    if not p.name in args.keys():
                        params[p.name] = p.default     
                return await service.execute_capability(name, **args)


        
    def _get_line(self, obj):
        annotations = obj.to_dict()
        annotation_lines = []
        for k, v in annotations.items():
            annotation_lines.append(k)
            annotation_lines.append(v)

        annotation_line = ": ".join(annotation_lines)
        return f"  - {annotation_line}"

    async def send_key(self, service, **params):
        print(f"SERVICE: {service}")
        interface: Interface = service.interface
        key_mapping = interface.key_mappings

        key_name = params.get("key")
        key = next(
            (k for k in key_mapping if k.name == key_name),
            None
        )

        if not key:
            raise ValueError(f"Unknown key: {key_name}")

        if key:
            return await service.execute_capability("send_key", key=key.value)
        
        return None




