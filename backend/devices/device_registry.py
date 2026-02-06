from backend.devices.device_manager import DeviceManager
from singleton_decorator import singleton

@singleton
class DeviceRegistry:
    def __init__(self, db_context, cache_dir, config_dir):
        self._db = db_context
        self._cache_dir = cache_dir
        self._config_dir = config_dir
        self._devices: dict[str, DeviceManager] = {}

    async def get(self, uuid: str) -> DeviceManager:
        if uuid not in self._devices:
            self._devices[uuid] = DeviceManager(
                db_context=self._db,
                cache_dir=self._cache_dir,
                config_dir=self._config_dir,
                uuid=uuid
            )
            await self._devices[uuid].initialize()
        return self._devices[uuid]

    async def initialize(self):
        for device in self._devices.values():
            if hasattr(device, "initialize"):
                await device.initialize()

    async def shutdown(self):
        for device in self._devices.values():
            if hasattr(device, "shutdown"):
                await device.shutdown()
