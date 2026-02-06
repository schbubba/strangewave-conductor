import asyncio

from backend.authentication.step_executer.auth_step_handler import AuthStepHandler
from backend.dto.device_config import AuthStep

class WaitStepHandler(AuthStepHandler):
    async def execute(self, step: AuthStep, context):
        await asyncio.sleep(step.timeout)
        