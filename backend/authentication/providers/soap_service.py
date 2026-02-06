# services/soap_service.py
import aiohttp
from typing import Any, Dict, Optional
from backend.authentication.providers.base_auth_provider import BaseAuthProvider
from backend.data.db_context import DbContext
from backend.dto.device_config import Capability, Interface, Param
from backend.dto.device_description import Meta
from backend.authentication.auth_base_service import AuthBaseService
from backend.core.soap_request import Action, SoapRequest, Element

class SoapService(AuthBaseService):
    """Handles SOAP/UPnP communication"""
    
    def __init__(self, context: DbContext, interface: Interface, device: Meta, auth_provider: BaseAuthProvider):
        super().__init__(context, interface, device, auth_provider)
        self.session: Optional[aiohttp.ClientSession] = None
        self.service_type = interface.service
        
    async def connect(self) -> bool:
        """Create HTTP session for SOAP"""
        ssl_verify = not self.ignore_invalid_certs
        connector = aiohttp.TCPConnector(ssl=ssl_verify)
        self.session = aiohttp.ClientSession(connector=connector)
        self.connected = True
        return True
    
    async def disconnect(self) -> None:
        """Close HTTP session"""
        if self.session:
            await self.session.close()
            self.session = None
        self.connected = False
    
    async def execute_capability(self, capability_name: str, **params) -> Any:
        """Execute a SOAP capability"""
        capability = self.get_capability(capability_name)
        if not capability:
            raise ValueError(f"Capability '{capability_name}' not found")
        
        action_name = capability.command_template
        method = capability.method
        
        # Build SOAP request using your classes
        request = self._build_soap_request(action_name, params, capability)
        headers = request.envelope.body.action.headers
        
        # Convert request to XML string
        soap_body = str(request)  # Assuming SoapRequest has __str__ method
        
        print(self.url)
        ssl = not self.interface.ignore_invalid_certificates
        async with self.session.request(method, self.url, headers=headers, data=soap_body, ssl=ssl, timeout=5) as response:
            if response.status >= 400:
                raise Exception(f"SOAP request failed: {response.status}")
            
            # Parse SOAP response
            response_text = await response.text()
            return self._parse_soap_response(response_text, capability)
    

    def _build_soap_request(self, action_name: str, params: Dict[str, Any], capability: Capability) -> SoapRequest:
        """Build SOAP request using your SoapRequest classes"""
        request = SoapRequest()
        action = Action(action=action_name, service=self.service_type)
        
        # Add parameters as Elements
        param_def: Param
        for param_def in capability.params:
            param_info = param_def
            param_name = param_info.name
            param_value = params.get(param_name, param_info.default)
            
            if param_value is not None:
                element = Element(param_name, param_value)
                action.children.append(element)
        request.envelope.body.action = action
        
        return request
    
    def _parse_soap_response(self, response_text: str, capability: Capability) -> Dict[str, Any]:
        """Parse SOAP XML response"""
        returns = capability.returns
        result = {'success': True, "protocol": "soap", "xml": response_text}
        if not returns:
            return result
        
        # Simple XML parsing for return values
        result = {}
        for return_field in returns:
            # Extract value between tags
            start_tag = f'<{return_field}>'
            end_tag = f'</{return_field}>'
            if start_tag in response_text and end_tag in response_text:
                start_idx = response_text.index(start_tag) + len(start_tag)
                end_idx = response_text.index(end_tag)
                value = response_text[start_idx:end_idx]
                
                # Try to convert to appropriate type
                result[return_field] = self._convert_value(value)
        
        return result
    
    def _convert_value(self, value: str) -> Any:
        """Convert string value to appropriate Python type"""
        # Try int
        try:
            return int(value)
        except ValueError:
            pass
        
        # Try bool
        if value.lower() in ('true', '1'):
            return True
        elif value.lower() in ('false', '0'):
            return False
        
        # Return as string
        return value