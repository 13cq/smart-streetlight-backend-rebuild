from datetime import datetime

from pydantic import BaseModel, ConfigDict

class DeviceLatestStatusResponse(BaseModel):
    id: int
    device_id: int
    light_intensity: float
    lamp_status: str
    voltage: float | None = None
    reported_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)#允许pydantic在orm对象属性里读取数据