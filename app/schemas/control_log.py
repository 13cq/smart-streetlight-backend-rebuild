from datetime import datetime

from pydantic import BaseModel, ConfigDict

class ControlLogBase(BaseModel):
    command: str
    operator: str = "admin"
    remark: str | None = None

class ControlLogCreate(ControlLogBase):
    pass

class ControlLogResponse(ControlLogBase):
    id: int
    device_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)