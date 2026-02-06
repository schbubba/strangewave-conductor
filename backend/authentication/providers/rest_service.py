# services/rest_service.py
import aiohttp
from typing import Any, Dict, Optional
from backend.authentication.providers.base_auth_provider import BaseAuthProvider
from backend.data.db_context import DbContext
from backend.dto.device_config import Capability, Interface
from backend.dto.device_description import Meta
from backend.authentication.auth_base_service import AuthBaseService

class RestService(AuthBaseService):
    """Handles REST API communication (local and cloud)"""
    
    def __init__(self, context: DbContext, interface: Interface, meta: Meta, auth_provider: BaseAuthProvider):
        super().__init__(context, interface, meta, auth_provider)
        self.session: Optional[aiohttp.ClientSession] = None
        self.auth_token: Optional[str] = None
        
    async def connect(self) -> bool:
        """Create HTTP session"""
        ssl_verify = not self.ignore_invalid_certs
        connector = aiohttp.TCPConnector(ssl=ssl_verify)
        self.session = aiohttp.ClientSession(connector=connector)
        
        # TODO: Handle authentication if needed
        if self.interface.authentication:
            auth_type = self.interface.authentication.type
            if auth_type == 'oauth2':
                # Will be handled by AuthenticationService later
                pass
            
        self.connected = True
        return True
    
    async def disconnect(self) -> None:
        """Close HTTP session"""
        if self.session:
            await self.session.close()
            self.session = None
        self.connected = False
    
    async def execute_capability(self, capability_name: str, **params) -> Any:
        """Execute a REST capability"""
        capability: Capability = self.get_capability(capability_name)
        if not capability:
            raise ValueError(f"Capability '{capability_name}' not found")
        
        # Build the request
        command_template = capability.command_template
        method = capability.method
        
        command_template = self._replace_params(command_template, params)
        url = f"{self.url}{command_template}"
        
        # Prepare headers
        headers = {'Content-Type': self.content_type}
        
        # Add authorization if configured
        auth_config = self.interface.authorization
        if auth_config.scheme == 'Bearer' and self.auth_token:
            auth_header = auth_config.header
            headers[auth_header] = f"Bearer {self.auth_token}"
        
        # Execute request
        async with self.session.request(method, url, headers=headers, json=params if method in ['POST', 'PUT'] else None) as response:
            if response.status >= 400:
                raise Exception(f"Request failed: {response.status} - {await response.text()}")
            
            if method == 'DELETE':
                return {'success': True}
            
            return await response.json() if response.content_type == 'application/json' else await response.text()
    
    def _replace_params(self, template: str, params: Dict[str, Any]) -> str:
        """Replace {param} placeholders in command template"""
        for key, value in params.items():
            placeholder = f"{{{key}}}"
            if placeholder in template:
                template = template.replace(placeholder, str(value))
        return template