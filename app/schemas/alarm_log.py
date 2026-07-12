from datetime import datetime


from pydantic import BaseModel, ConfigDict

class AlarmLogBase(BaseModel):
    alarm_type: str
    alarm_level: str = "warning"
    message: str

class AlarmLogCreate(AlarmLogBase):
    pass

class AlarmLogResponse(AlarmLogBase):
    id: int
    device_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)