from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LightDataBase(BaseModel):
    light_intensity: float
    lamp_status: str
    voltage: float | None = None


class LightDataCreate(LightDataBase):
    pass


class LightDataResponse(LightDataBase):
    id: int
    device_id: int
    reported_at: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class LightDataActionResponse(LightDataResponse):
    action:str