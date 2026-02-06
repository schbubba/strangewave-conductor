# services/service_factory.py
from backend.data.db_context import DbContext
from backend.dto.device_config import Interface
from backend.dto.device_description import Meta
from backend.authentication.providers.rest_service import RestService
from backend.authentication.providers.websocket_service import WebSocketService
from backend.authentication.providers.soap_service import SoapService
from backend.authentication.auth_base_service import AuthBaseService
from backend.authentication.auth_provider_factory import AuthProviderFactory


class ServiceFactory:
    """Factory for creating appropriate service instances with authentication"""
    
    @staticmethod
    def create_service(context: DbContext, interface: Interface, meta: Meta) -> AuthBaseService:
        protocol = interface.protocol
        
        # Create appropriate authentication provider for this interface
        auth_provider = AuthProviderFactory.create_provider(context, interface, meta)
        
        # Create service with auth provider
        if protocol == 'rest':
            return RestService(context, interface, meta, auth_provider)
        elif protocol == 'websocket':
            return WebSocketService(context, interface, meta, auth_provider)
        elif protocol == 'soap':
            return SoapService(context, interface, meta, auth_provider)
        elif protocol == "cloud":
            return AuthBaseService(context, interface, meta, auth_provider)
        else:
            print(interface.uuid)
            raise ValueError(f"Unsupported protocol: {protocol}")