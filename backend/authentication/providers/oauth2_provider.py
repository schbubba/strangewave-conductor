from backend.authentication.providers.base_auth_provider import BaseAuthProvider
from backend.data.db_context import DbContext
from backend.dto.device_config import Interface
from backend.dto.device_description import Meta


class OAuth2Provider(BaseAuthProvider):
    """Provider for OAuth2 authentication"""


    def __init__(self, context: DbContext, interface: Interface, meta: Meta):
        super().__init__(context, interface, meta)
        
        self.access_token = None
        self.refresh_token = None
        self.token_expiry = None

    
    async def connect(self, url: str):
        """Perform OAuth2 authentication flow"""
        # TODO: Implement OAuth2 flow
        # This would typically involve:
        # 1. Getting authorization code
        # 2. Exchanging code for access token
        # 3. Storing tokens
        pass
    
    async def send(self, payload: str | dict):
        """Send request with OAuth2 bearer token"""
        # TODO: Add Authorization header with bearer token
        raise NotImplementedError("OAuth2Provider send not yet implemented")
    
    async def listen(self) -> dict:
        """Receive response"""
        # TODO: Handle response
        raise NotImplementedError("OAuth2Provider listen not yet implemented")
    
    async def close(self):
        """Clean up OAuth2 session"""
        # TODO: Revoke tokens if needed
        pass
    
    async def refresh_access_token(self):
        """Refresh the access token using refresh token"""
        # TODO: Implement token refresh
        pass