from datetime import datetime
from simple_orm import *
from typing import TYPE_CHECKING


@table(name="device_auth")
class DeviceAuth(Entity):
    id = Field(int, primary_key=True)
    interface_uuid = Field(str, False)
    token = Field(str, nullable=False)

    created_at = Field(datetime, False)


    @classmethod
    async def get_by_interface_uuid(cls, uuid) -> "DeviceAuth":
        return await cls._context.device_auths.query().filter(
            DeviceAuth.interface_uuid == uuid
        ).first()