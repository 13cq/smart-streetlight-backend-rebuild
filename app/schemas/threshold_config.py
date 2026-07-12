from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ThresholdConfigBase(BaseModel):
    low_threshold: float
    high_threshold: float
    enabled: bool = True

class ThresholdConfigUpdate(BaseModel):
    low_threshold: float | None = None
    high_threshold: float | None = None
    enabled: bool | None = None

class ThresholdConfigResponse(ThresholdConfigBase):
    id: int
    device_id: int
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


