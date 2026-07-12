from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.database import get_db
from app.models.device import Device
from app.models.light_data import LightData
from app.models.device_latest_status import DeviceLatestStatus
from app.schemas.device_latest_status import DeviceLatestStatusResponse
from app.schemas.light_data import LightDataActionResponse, LightDataCreate, LightDataResponse
from app.services.auto_control import judge_light_action
from app.services.latest_status_service import upsert_device_latest_status
from app.services.latest_status_cache import (
    get_latest_status_cache,
    set_latest_status_cache,
)

router = APIRouter(prefix="/devices", tags=["光照数据"])

@router.post("/{device_id}/light-data", response_model=LightDataActionResponse)
def create_light_data(
    device_id: int,
    light_data: LightDataCreate,
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(Device.id==device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")

    reported_at = datetime.now()

    db_light_data = LightData(
        device_id=device_id,
        **light_data.model_dump(),
        reported_at = reported_at,
    )

    reported_at = datetime.now()

    db_light_data = LightData(
        device_id=device_id,
        **light_data.model_dump(),
        reported_at = reported_at,
    )

    db.add(db_light_data)

    upsert_device_latest_status(
        db=db,
        device_id=device_id,
        light_intensity=light_data.light_intensity,
        lamp_status=light_data.lamp_status,
        voltage=light_data.voltage,
        reported_at=reported_at,
    )

    
    db.commit()
    db.refresh(db_light_data)


    action = judge_light_action(
        db=db,
        device_id=device_id,
        light_intensity=db_light_data.light_intensity
    )

    return {
        "id": db_light_data.id,
        "device_id": db_light_data.device_id,
        "light_intensity": db_light_data.light_intensity,
        "lamp_status":db_light_data.lamp_status,
        "voltage": db_light_data.voltage,
        "reported_at": db_light_data.reported_at,
        "created_at": db_light_data.created_at,
        "action": action,
    }

@router.get("/{device_id}/latest-light", response_model=LightDataResponse)
def get_latest_data(device_id: int, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")

    latest_data = (
        db.query(LightData)
        .filter(LightData.device_id == device_id)
        .order_by(LightData.reported_at.desc())
        .first()
    )

    if latest_data is None:
        raise HTTPException(status_code=404, detail="暂无光照数据")

    return latest_data

@router.get("/{device_id}/light-history", response_model=list[LightDataResponse])
def get_light_history(
    device_id: int,
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")

    history_data = (
        db.query(LightData)
        .filter(LightData.device_id == device_id)
        .order_by(LightData.reported_at.desc())
        .limit(limit)
        .all()
    )

    return history_data

@router.get("/{device_id}/latest_status", response_model=DeviceLatestStatusResponse)
def get_device_latest_status(device_id: int, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")

    cached_status = get_latest_status_cache(device.device_code)

    if cached_status is not None:
        print("命中 redis 缓存")
        return cached_status

    print("Redis 未命中, 查询 MySQL")
    

    latest_status = (
        db.query(DeviceLatestStatus)
        .filter(DeviceLatestStatus.device_id == device_id)
        .first()
    )

    if latest_status is None:
        raise HTTPException(status_code=404, detail="该设备暂无最新状态数据")

    set_latest_status_cache(
        device_code=device.device_code,
        latest_status=latest_status,
    )

    return latest_status