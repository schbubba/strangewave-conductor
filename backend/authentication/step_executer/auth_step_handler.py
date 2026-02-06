from abc import ABC, abstractmethod

from backend.authentication.auth_context import AuthContext
from backend.dto.device_config import AuthStep

class AuthStepHandler(ABC):
    @abstractmethod
    async def execute(self, steps: list[AuthStep], context: AuthContext):
        pass