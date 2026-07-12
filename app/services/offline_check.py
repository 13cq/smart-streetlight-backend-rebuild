from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.device import Device
from app.models.alarm_log import AlarmLog


def check_offline_devices(
    db: Session,
    timeout_minutes: int = 5,
) -> int:
    offline_deadline = datetime.now() - timedelta(minutes=timeout_minutes)

    offline_devices = (
        db.query(Device)
        .filter(Device.online_status == "online")
        .filter(Device.last_heartbeat_at.is_not(None))
        .filter(Device.last_heartbeat_at < offline_deadline)
        .all()
    )

    for device in offline_devices:
        device.online_status = "offline"


        alarm_log = AlarmLog(
            device_id=device.id,
            alarm_type="DEVICE_OFFLINE",
            alarm_level="warning",
            message=f"设备超过 {timeout_minutes} 分钟未上传心跳, 判定为离线",
        )

        db.add(alarm_log)

    db.commit()

    return len(offline_devices)