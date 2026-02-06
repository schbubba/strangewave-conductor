import time
from jsonpath_ng import parse

from backend.authentication.auth_context import AuthContext
from backend.authentication.step_executer.auth_step_handler import AuthStepHandler
from backend.authentication.providers.websocket_provider import WebSocketProvider
from backend.dto.device_config import AuthStep

class WebSocketAuthStepHandler(AuthStepHandler):
    def __init__(self, provider: WebSocketProvider):
        self.provider = provider

    async def execute(self, step: AuthStep, context: AuthContext):
        action = step.action

        if action == "connect":
            url = step.payload.format(**context.data)
            await self.provider.connect(url)

        elif action == "send":
            payload = step.payload.format(**context.data)
            await self.provider.send(payload)

        elif action == "listen":
            await self._listen_for_response(step, context)

    async def _listen_for_response(self, step: AuthStep, context: AuthContext):
        response = step.response_handling
        if not response:
            return

        timeout_ms = step.timeout or 5000
        end = time.monotonic() + timeout_ms / 1000

        while time.monotonic() < end:
            message = await self.provider.listen(timeout=1)
            if self._handle_response(message, response, context):
                return

        raise TimeoutError("WebSocket auth listen timed out")

    def _handle_response(self, message: dict, response, context: AuthContext) -> bool:
        identifier = response.event_identifier
        if identifier:
            if message.get(identifier.field) != identifier.value:
                return False

        extraction = response.data_extraction
        if extraction:
            expr = parse(extraction.path)
            value = expr.find(message)[0].value
            context.set(extraction.target, value)

        return True