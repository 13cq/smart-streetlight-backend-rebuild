from datetime import datetime

from sqlalchemy.orm import Session

from app.models.device_latest_status import DeviceLatestStatus


def upsert_device_latest_status(
    db: Session,
    device_id: int,
    light_intensity: float,
    lamp_status: str,
    voltage: float | None,
    reported_at: datetime,
) -> DeviceLatestStatus:
    latest_status = (
        db.query(DeviceLatestStatus)
        .filter(DeviceLatestStatus.device_id == device_id)
        .first()
    )

    if latest_status is None:
        latest_status = DeviceLatestStatus(
            device_id = device_id,
            light_intensity = light_intensity,
            lamp_status = lamp_status,
            voltage = voltage,
            reported_at = reported_at,
        )
        db.add(latest_status)

    else:
        latest_status.light_intensity = light_intensity
        latest_status.lamp_status = lamp_status
        latest_status.voltage = voltage
        latest_status.reported_at = reported_at

    return latest_status