# ./data_layer/entities/remote_device.py
from datetime import datetime
from simple_orm import *
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from .remote_config import RemoteConfig
    from .device_service import DeviceService

@table(name="remote_devices")
class RemoteDevice(Entity):
    id = Field(int, primary_key=True)
    config_id = ForeignKey("RemoteConfig", back_populates="devices")
    
    # Universal identifiers
    device_identifier = Field(str, nullable=False)  # USN for SSDP, user_id for cloud, device_id for Hue
    friendly_name = Field(str, nullable=True)
    
    # Network device fields
    ip_address = Field(str, nullable=True)
    model_name = Field(str, nullable=True)
    model_number = Field(str, nullable=True)
    last_seen = Field(datetime, nullable=True)
    
    # UPnP specific
    location_url = Field(str, nullable=True)  # Device description XML URL
    
    # Cloud service fields
    user_email = Field(str, nullable=True)
    account_id = Field(str, nullable=True)
    
    # Authentication data
    auth_token = Field(str, nullable=True)  # For simple token auth
    refresh_token = Field(str, nullable=True)  # For OAuth2
    access_token = Field(str, nullable=True)  # For OAuth2
    token_expires_at = Field(datetime, nullable=True)  # For OAuth2
    api_key = Field(str, nullable=True)  # For API key auth
    
    # Cloud API credentials (for SmartThings, etc.)
    cloud_device_id = Field(str, nullable=True)  # Device ID in cloud service
    cloud_access_token = Field(str, nullable=True)  # Separate token for cloud API
    
    # Status
    is_paired = Field(bool, default=False)
    is_active = Field(bool, default=True)
    
    # Metadata
    paired_at = Field(datetime, nullable=True)
    created_at = Field(datetime, nullable=False)
    updated_at = Field(datetime, nullable=False)
    
    config: 'RemoteConfig' = None
    services: List['DeviceService'] = None