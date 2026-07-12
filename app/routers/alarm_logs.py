from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.alarm_log import AlarmLog
from app.models.device import Device
from app.schemas.alarm_log import AlarmLogResponse

router = APIRouter(prefix="/devices", tags=["报警日志"])


@router.post("/{device_id}/alarm_logs", response_model=list[AlarmLogResponse])
def get_device_alarm_logs(
    device_id: int,
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")

    alarm_logs = (
        db.query(AlarmLog)
        .filter(AlarmLog.device_id == device_id)
        .order_by(AlarmLog.created_at.desc())
        .limit(limit)
        .all()
    )

    return alarm_logs