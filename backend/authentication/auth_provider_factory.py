from backend.authentication.providers.base_auth_provider import BaseAuthProvider
from backend.authentication.providers.no_auth_provider import NoAuthProvider
from backend.authentication.providers.oauth2_provider import OAuth2Provider
from backend.authentication.providers.websocket_provider import WebSocketProvider
from backend.data.db_context import DbContext
from backend.dto.device_config import Interface
from backend.dto.device_description import Meta


class AuthProviderFactory:
    @staticmethod
    def create_provider(context: DbContext, interface: Interface, meta: Meta) -> BaseAuthProvider:
        authentication_type = interface.authentication.type if interface.authentication else "none"

        if authentication_type == "token":
            # Pass the entire interface and meta so provider can access auth steps
            return WebSocketProvider(context, interface, meta)
        elif authentication_type == "oauth2":
            return OAuth2Provider(context, interface, meta)
        elif authentication_type == "none":
            return NoAuthProvider(context, interface, meta)
        else:
            raise ValueError(f"Unsupported authentication type: {authentication_type}")