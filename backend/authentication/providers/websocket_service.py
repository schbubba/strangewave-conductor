# services/websocket_service.py
import json
from typing import Any, Dict
from backend.authentication.providers.base_auth_provider import BaseAuthProvider
from backend.data.db_context import DbContext
from backend.dto.device_config import Interface
from backend.dto.device_description import Meta
from backend.authentication.auth_base_service import AuthBaseService


class WebSocketService(AuthBaseService):
    """Handles WebSocket business logic and capability execution"""
    
    def __init__(self, context: DbContext, interface: Interface, meta: Meta, auth_provider: BaseAuthProvider):
        super().__init__(context, interface, meta, auth_provider)
        
    async def connect(self) -> bool:
        """
        Establish WebSocket connection and authenticate if needed.
        
        The auth provider handles the entire flow:
        - If auth is configured: executes auth steps (connect, wait, listen, etc.)
        - If no auth: just connects to the WebSocket
        """
        try:
            authenticated = await self.auth.connect()
            
            if authenticated:
                print("WebSocket connected and authenticated")
            else:
                print("WebSocket connected but authentication failed")
            
            self.connected = True
            return authenticated
            
        except Exception as e:
            print(f"Connection/authentication failed: {e}")
            raise
    
    async def disconnect(self) -> None:
        """Close WebSocket connection"""
        await self.auth.close()
        self.connected = False

    async def execute_capability(self, capability_name: str, **params) -> Any:
        """Execute a WebSocket capability"""
        capability = self.get_capability(capability_name)
        if not capability:
            raise ValueError(f"Capability '{capability_name}' not found")
        
        command_template = capability.command_template
        
        # Handle special case for send_text (character-by-character sending)
        if capability_name == 'send_text' and 'text' in params:
            return await self._send_text(command_template, params['text'])
        
        # Standard capability execution
        command = self._replace_params(command_template, params)
        
        # Parse and send as JSON if it's a JSON string
        if command.strip().startswith('{') or command.strip().startswith('['):
            await self.auth.send(json.loads(command))
        else:
            await self.auth.send(command)
        
        return {'success': True}

    async def _send_text(self, command_template: str, text: str) -> Dict[str, Any]:
        """Handle sending text character by character"""
        for char in text:
            command = command_template.replace('{char}', char)
            
            # Parse as JSON if needed
            if command.strip().startswith('{'):
                await self.auth.send(json.loads(command))
            else:
                await self.auth.send(command)
        
        return {'success': True, 'chars_sent': len(text)}
    
    def _replace_params(self, template: str, params: Dict[str, Any]) -> str:
        """Replace {param} placeholders in command template"""
        result = template
        for key, value in params.items():
            placeholder = f"{{{key}}}"
            if placeholder in result:
                result = result.replace(placeholder, str(value))
        return result