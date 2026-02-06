# ---------------------------------------------------------
# AUTO-GENERATED FILE  DO NOT EDIT ANYTHING BUT SEED_DATA.
# DbContext generated from Entity classes via simple_orm.
# ---------------------------------------------------------

from backend.data.entities import *
from simple_orm import db_context

class DbContext(db_context):
    remote_devices: RemoteDevice = RemoteDevice
    remote_configs: RemoteConfig = RemoteConfig
    device_auths: DeviceAuth = DeviceAuth

    # UI clients
    clients: Client = Client
    
    # grouped devices
    devices: Device = Device
    icons: DeviceIcon = DeviceIcon
    services: DeviceService = DeviceService
    capability: DeviceCapability = DeviceCapability

    async def get_grouped_devices(ip_address: str, friendly_name: str) -> list[Device]:
        return await Device.query().filter(
            Device.ip_address == ip_address,
            Device.friendly_name == friendly_name
        ).all()

    async def seed_data(self):
        pass

