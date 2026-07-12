from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.device import Device
from app.schemas.device import DeviceCreate, DeviceResponse, DeviceUpdate
from app.services.offline_check import check_offline_devices

router = APIRouter(prefix="/devices", tags=["设备管理"])

@router.get("",response_model=list[DeviceResponse])
def list_devices(db: Session = Depends(get_db)):
    devices = db.query(Device).all()
    return devices

@router.post("",response_model=DeviceResponse)
def create_device(device: DeviceCreate, db: Session = Depends(get_db)):
    db_device = Device(**device.model_dump())
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    return db_device

@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(device_id: int, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    return device

@router.put("/{device_id}", response_model=DeviceResponse)
def update_device(device_id: int, device_update: DeviceUpdate, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    update_data = device_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(device, field, value)

    db.commit()
    db.refresh(device)

    return device

@router.delete("/{device_id}")
def delete_device(device_id:int, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")

    db.delete(device)
    db.commit()

    return {"message": "设备删除成功"}

@router.post("/{device_id}/heartbeat", response_model=DeviceResponse)
def update_device_heartbeat(
    device_id: int,
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")

    device.online_status = "online"
    device.last_heartbeat_at = datetime.now()

    db.commit()
    db.refresh(device)

    return device

@router.post("/offline-check")
def run_offline_check(
    timeout_minutes: int = 5,
    db: Session = Depends(get_db)
):
    offline_count = check_offline_devices(
        db=db,
        timeout_minutes=timeout_minutes,
    )

    return {
        "offline_count": offline_count,
        "timeout_minutes": timeout_minutes,
    }