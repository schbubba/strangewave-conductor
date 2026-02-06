from backend.authentication.providers.base_auth_provider import BaseAuthProvider
from backend.data.db_context import DbContext
from backend.dto.device_config import Interface
from backend.dto.device_description import Meta


class NoAuthProvider(BaseAuthProvider):

    def __init__(self, context: DbContext, interface: Interface, meta: Meta):
        super().__init__(context, interface, meta)

    """Provider for services that don't require authentication"""
    
    async def connect(self, url: str):
        """No-op for services without authentication"""
        pass

    async def send(self, payload: str | dict):
        """No-op - services handle their own transport without auth"""
        raise NotImplementedError("NoAuthProvider doesn't handle message transport")

    async def listen(self) -> dict:
        """No-op - services handle their own transport without auth"""
        raise NotImplementedError("NoAuthProvider doesn't handle message transport")

    async def close(self):
        """No-op for services without authentication"""
        pass