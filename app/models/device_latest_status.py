from datetime import datetime

from sqlalchemy import DateTime, String, Float, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base



class DeviceLatestStatus(Base):
    __tablename__ = "device_latest_status"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    device_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("devices.id"),
        unique=True,
        index=True,
        nullable=False,
    )

    light_intensity: Mapped[float] = mapped_column(Float, nullable=False)
    lamp_status: Mapped[str] = mapped_column(String(20), nullable=False)
    voltage: Mapped[float | None] = mapped_column(Float, nullable=True)

    reported_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default = datetime.now,
        onupdate = datetime.now,
        nullable = False,
    )