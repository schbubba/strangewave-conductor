from api_dto import api_dto, BaseDTO
from typing import List
from datetime import datetime
import aiofiles
import os

@api_dto
class Icon(BaseDTO):
    mimetype: str
    width: int
    height: int
    depth: int
    url: str

@api_dto
class IconList(BaseDTO):
    icon: list[Icon]

@api_dto
class Capability(BaseDTO):
    name: str
    port: int
    location: str

@api_dto
class Capabilities(BaseDTO):
    capability: List[Capability]

@api_dto
class Service(BaseDTO):
    service_type: str
    service_id: str
    control_url: str
    event_sub_url: str
    scpdurl: str

@api_dto
class ServiceList(BaseDTO):
    service: List[Service]

@api_dto
class Device(BaseDTO):
    device_type: str
    friendly_name: str
    manufacturer: str
    manufacturer_url: str
    model_description: str
    model_name: str
    model_number: str
    model_url: str
    serial_number: str
    udn: str
    device_id: str
    product_cap: str
    magic_packet_wake_supported: bool
    icon_list: IconList
    service_list: ServiceList
    capabilities: Capabilities

    @property
    def uuid(self):
        return self._get_uuid_from_udn(self.udn)

    def _get_uuid_from_udn(self, udn) -> str | None:
        parts = udn.split(":")
        if parts and len(parts) > 1:
            return parts[1]
        return None


@api_dto
class SpecVersion(BaseDTO):
    major: int
    minor: int

@api_dto
class DeviceDescription(BaseDTO):
    spec_version: SpecVersion
    device: Device

@api_dto
class Meta(BaseDTO):
    ip_address: str
    name: str
    port: int
    location: str
    cache_control: int
    server: str
    config_uuid: str
    uuid: str
    api_location: str 
    api_description: str
    last_seen: datetime

    