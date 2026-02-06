from abc import abstractmethod
from datetime import datetime, timezone

from backend.data.db_context import DbContext
from backend.data.entities.device_auth import DeviceAuth
from backend.dto.device_config import Interface
from backend.dto.device_description import Meta

class BaseAuthProvider:

    def __init__(self, context: DbContext, interface: Interface, meta: Meta):
        self.context = context
        self.interface = interface
        self.meta = meta

    @abstractmethod
    async def connect(self, url: str):
        pass

    @abstractmethod
    async def send(self, payload: str | dict):
        pass

    @abstractmethod
    async def listen(self) -> dict:
        pass

    @abstractmethod
    async def close(self):
        pass

    async def save_token(self, token):
        device_auth = await self._get_auth()

        if not device_auth:
            device_auth = DeviceAuth()
            device_auth.interface_uuid = self.interface.uuid
            device_auth.created_at = datetime.now(timezone.utc).isoformat()
            
        device_auth.token = token
        await device_auth.save()

    async def get_token(self) -> str | None:
        device_auth = await self._get_auth()
        return device_auth.token if device_auth else None

    
    async def _get_auth(self) -> DeviceAuth | None:
        return await self.context.device_auths.get_by_interface_uuid(self.interface.uuid)