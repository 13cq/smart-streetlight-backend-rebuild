from datetime import datetime

from pydantic import BaseModel, ConfigDict

class DeviceBase(BaseModel):
    device_code: str
    device_name: str
    location: str | None = None

class DeviceCreate(DeviceBase):
    pass

class DeviceUpdate(BaseModel):
    device_name: str | None = None
    location: str | None = None
    light_status: str | None = None
    online_status: str | None = None

class DeviceResponse(DeviceBase):
    id: int
    light_status: str
    online_status: str
    created_at: datetime
    updated_at: datetime
    last_heartbeat_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)