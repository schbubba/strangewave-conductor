# services/base_service.py
from abc import ABC, abstractmethod
from typing import Any, Optional
from urllib.parse import urljoin


from backend.authentication.providers.base_auth_provider import BaseAuthProvider
from backend.data.db_context import DbContext
from backend.dto.device_config import Capability, Interface
from backend.dto.device_description import Meta

from backend.core.device_configs import replace_variables

class AuthBaseService(ABC):
    """Base class for all device services"""
    
    def __init__(self, context: DbContext, interface: Interface, meta: Meta, auth_provider: BaseAuthProvider):
        self.context = context
        self.connected = False
        self.interface = replace_variables(meta, interface)
        self.auth = auth_provider
        self.meta = meta
        self.protocol = self.interface.protocol
        self.transport = self.interface.transport
        self.url = self.interface.url
        self.content_type = self.interface.content_type
        self.ignore_invalid_certs = self.interface.ignore_invalid_certificates
        
    def _replace_variables(self, template: str) -> str:
        """Replace {variable} placeholders with actual values from meta"""
        if not template:
            return template
            
        # Replace common variables like {ip_address}, {location}, etc.
        for key, value in self.meta.to_dict().items():
            placeholder = f"{{{key}}}"
            if placeholder in template:
                template = template.replace(placeholder, str(value))
        return template
    
    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection to the device"""
        pass
    
    @abstractmethod
    async def disconnect(self) -> None:
        """Close connection to the device"""
        pass
    
    @abstractmethod
    async def execute_capability(self, capability_name: str, **params) -> Any:
        """Execute a device capability"""
        pass
    
    def get_capability(self, name: str) -> Optional[Capability]:
        """Get capability definition from config"""
        capabilities = self.interface.capabilities
        for cap in capabilities:
            if cap.name == name:
                return cap
        return None
    
    def _normalize_upnp_url(self, location, scpdurl):
        if not scpdurl:
            return None
        return urljoin(location, scpdurl)