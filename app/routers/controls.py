

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.control_log import ControlLog
from app.models.device import Device
from app.schemas.control_log import ControlLogCreate, ControlLogResponse

router = APIRouter(prefix="/devices", tags=["手动控制"])

ALLOWED_COMMANDS = {"TURN_ON", "TURN_OFF"}


@router.post("/{device_id}/control", response_model=ControlLogResponse)
def control_device(
    device_id: int,
    control_data: ControlLogCreate,
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    if control_data.command not in ALLOWED_COMMANDS:
        raise HTTPException(status_code=400, detail="控制指令不合法, 只支持 TURN_ON 或 TURN_OFF")

    if control_data.command == "TURN_ON":
        device.light_status = "on"

    if control_data.command == "TURN_OFF":
        device.light_status = "off"

    control_log = ControlLog(
        device_id = device_id,
        **control_data.model_dump(),
    )

    db.add(control_log)
    db.commit()
    db.refresh(control_log)

    return control_log

@router.get("/{device_id}/control-logs", response_model=list[ControlLogResponse])
def get_control_logs(
    device_id: int,
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")

    logs = (
        db.query(ControlLog)
        .filter(ControlLog.device_id == device_id)
        .order_by(ControlLog.created_at.desc())
        .limit(limit)
        .all()
    )

    return logs
