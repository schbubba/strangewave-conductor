from datetime import datetime
from simple_orm import *
from typing import List, TYPE_CHECKING
from typing import List
from datetime import datetime

from backend.dto.device_config import Interface
import backend.dto.device_description as dd

@table(name='device_icons')
class DeviceIcon(Entity):
    id = Field(int, primary_key=True)
    device_id = ForeignKey('Device', back_populates='icons')
    mimetype = Field(str)
    width = Field(int)
    height = Field(int)
    depth = Field(int)
    url = Field(str)

    device: 'Device' = None

@table(name='device_capabilities')
class DeviceCapability(Entity):
    id = Field(int, primary_key=True)
    device_id = ForeignKey('Device', back_populates='capabilities')
    name = Field(str)
    port = Field(int)
    location = Field(str)

    device: 'Device' = None

@table(name='device_services')
class DeviceService(Entity):
    id = Field(int, primary_key=True)
    device_id = ForeignKey('Device', back_populates='services')
    service_type = Field(str)
    service_id = Field(str)
    control_url = Field(str)
    event_sub_url = Field(str)
    scpdurl = Field(str)

    device: 'Device' = None

@table(name='devices')
class Device(Entity):
    id = Field(int, primary_key=True)
    grouped_device_id = ForeignKey('Device', back_populates="devices")
    device_type = Field(str)
    friendly_name = Field(str)
    manufacturer = Field(str)
    manufacturer_url = Field(str)
    model_description = Field(str)
    model_name = Field(str)
    model_number = Field(str)
    model_url = Field(str)
    serial_number = Field(str)
    udn = Field(str)
    device_id = Field(str)
    product_cap = Field(str)
    magic_packet_wake_supported: bool

    # meta
    uuid = Field(str)
    type = Field(str)
    ip_address = Field(str)
    port = Field(int)
    location = Field(str)
    cache_control = Field(int)
    server = Field(str)
    config_uuid = Field(str)
    last_seen = Field(datetime)

    # injected
    interfaces: List[Interface] = []

    icons: List[DeviceIcon] = []
    services: List[DeviceService] = []
    capabilities: List[DeviceCapability] = []

    def apply_meta(self, meta: dd.Meta):
        self.uuid = meta.uuid
        self.ip_address = meta.ip_address
        self.port = meta.port
        self.location = meta.location
        self.cache_control = meta.cache_control
        self.server = meta.server
        self.last_seen = datetime.now()

    def get_meta(self) -> dd.Meta:
        meta = dd.Meta()
        meta.uuid = self.uuid
        meta.ip_address = self.ip_address
        meta.port = self.port
        meta.location = self.location
        meta.cache_control = self.cache_control
        meta.server = self.server
        meta.last_seen = self.last_seen
        return meta

    def _get_uuid_from_udn(self, udn) -> str | None:
        parts = udn.split(":")
        if parts and len(parts) > 1:
            return parts[1]
        return None

    @classmethod
    async def get_device_from_udn(cls, udn) -> 'Device':
        if not udn:
            return None
        return await Device.query().filter(
            Device.udn == udn
        ).first()
    

    @classmethod
    async def from_xml(cls, xml, udn) -> 'Device | None':
        try:
            device_description: dd.DeviceDescription = dd.DeviceDescription.from_xml(xml)

            icon_list = device_description.device.icon_list
            service_list = device_description.device.service_list

            icons = icon_list.icon if icon_list else []
            services = service_list.service if service_list else []

            device: Device = await Device.get_device_from_udn(udn)

            if device:
                # Delete old related objects
                for icon in await device.icons.all():
                    await icon.delete()
                for service in await device.services.all():
                    await service.delete()

                # Update existing device
                for key, value in device_description.device.to_dict().items():
                    setattr(device, key, value)
            else:
                device = Device(**device_description.device.to_dict())

            device.udn = udn

            device.icons = [
                DeviceIcon(**i.to_dict())
                for i in icons
            ]

            device.services = [
                DeviceService(**s.to_dict())
                for s in services
            ]

            return device

        except Exception as e:
            # Important: do NOT partially persist anything
            print(f"Device.from_xml failed for {udn}: {e}")
            return None


    async def save(self):
        await super().save()
        icons = self.icons if isinstance(self.icons, list) else await self.icons.all()
        services = self.services if isinstance(self.services, list) else await self.services.all()
        for icon in icons:
            icon.device_id = self.id
            await icon.save()
        for service in services:
            service.device_id = self.id
            await service.save()