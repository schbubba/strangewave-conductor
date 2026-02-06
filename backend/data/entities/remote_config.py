# ./data_layer/entities/remote_config.py
from datetime import datetime
from simple_orm import *
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from .remote_key import RemoteKey
    from .remote_key_mapping import RemoteKeyMapping
    from .auth_step import AuthStep
    from .remote_device import RemoteDevice

@table(name="remote_configs")
class RemoteConfig(Entity):
    id = Field(int, primary_key=True)  # UUID from config
    uuid = Field(str, nullable=False)
    config_name = Field(str, nullable=False)
    config_version = Field(str, nullable=False)
    device_type = Field(str, nullable=False)  # "tv_remote", "cloud_service", "smart_light", etc.
    integration_type = Field(str, nullable=False)  # "Remote", "Cloud", "API"
    manufacturer = Field(str, nullable=False)  # "samsung", "google", "philips", "microsoft"
    
    # Connection details (nullable for cloud services that don't use these)
    protocol = Field(str, nullable=True)  # "wss", "https", etc.
    port = Field(int, nullable=True)
    url_template = Field(str, nullable=True)
    
    # Remote-specific fields (nullable for non-remote devices)
    name = Field(str, nullable=True)
    service = Field(str, nullable=True)
    server = Field(str, nullable=True)
    st = Field(str, nullable=True)  # SSDP Service Type
    key_down = Field(str, nullable=True)
    key_up = Field(str, nullable=True)
    key_press = Field(str, nullable=True)
    command_method = Field(str, nullable=True)
    command_payload_format = Field(str, nullable=True)
    command_template = Field(str, nullable=True)
    
    # API/Cloud specific fields (nullable for non-API devices)
    api_base_url = Field(str, nullable=True)
    oauth_authorize_url = Field(str, nullable=True)
    oauth_token_url = Field(str, nullable=True)
    scopes = Field(str, nullable=True)  # JSON array as string
    
    # Common fields
    ignore_invalid_certificates = Field(bool, default=False)
    authorization = Field(str, nullable=False)  # "token", "oauth2", "api_key", etc.
    created_at = Field(datetime, nullable=False)
    updated_at = Field(datetime, nullable=False)

    keys: List['RemoteKey'] = None
    mappings: List['RemoteKeyMapping'] = None
    auth_steps: List['AuthStep'] = None
    devices: List['RemoteDevice'] = None