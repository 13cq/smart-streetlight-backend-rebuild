
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.device import Device
from app.models.threshold_config import ThresholdConfig
from app.schemas.threshold_config import ThresholdConfigResponse, ThresholdConfigUpdate

router = APIRouter(prefix="/decices", tags=["阈值配置"])


@router.get("/{device_id}/threshold-config", response_model=ThresholdConfigResponse)
def get_threshold_config(device_id: int, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")

    config = (
        db.query(ThresholdConfig)
        .filter(ThresholdConfig.device_id == device_id)
        .first()
    )

    if config is None:
        config = ThresholdConfig(
            device_id = device_id,
            low_threshold=100,
            high_threshold=300,
            enabled=True,
        )

        db.add(config)
        db.commit()
        db.refresh(config)

    return config

@router.put("/{device_id}/threshold-config", response_model=ThresholdConfigResponse)
def update_threshold_config(
    device_id: int,
    config_update: ThresholdConfigUpdate,
    db: Session = Depends(get_db),
):
    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="设备不存在")

    config = (
        db.query(ThresholdConfig)
        .filter(ThresholdConfig.device_id == device_id)
        .first()
    )

    if config is None:
        config = ThresholdConfig(
            device_id = device_id,
            low_threshold = 100,
            high_threshold = 300,
            enabled = True,
        )
        db.add(config)

    new_low_threshold = (
        config_update.low_threshold
        if config_update.low_threshold is not None
        else config.low_threshold
    )

    new_high_threshole = (
        config_update.high_threshold
        if config_update.high_threshold is not None
        else config.high_threshold
    )

    new_enabled = (
        config_update.enabled
        if config_update.enabled is not None
        else config.enabled
    )

    if new_low_threshold >= new_high_threshole:
        raise HTTPException(
            status_code=400,
            detail="低阈值必须小于高阈值",
        )

    config.low_threshold = new_low_threshold
    config.high_threshold = new_high_threshole
    config.enabled = new_enabled

    db.commit()
    db.refresh(config)

    return config