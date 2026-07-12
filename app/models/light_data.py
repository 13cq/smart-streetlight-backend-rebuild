from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base

class LightData(Base):
    __tablename__="light_data"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    device_id: Mapped[id] = mapped_column(
        Integer,
        ForeignKey("devices.id"),
        nullable=False,
        index=True
    )

    light_intensity: Mapped[float] = mapped_column(Float, nullable=False)
    lamp_status: Mapped[str] = mapped_column(String(20),nullable=False)
    voltage: Mapped[float|None] = mapped_column(Float,nullable=False)

    reported_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)