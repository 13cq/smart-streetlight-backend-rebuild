from sqlalchemy.orm import Session

from app.models.threshold_config import ThresholdConfig


ACTION_TURN_ON = "TURN_ON"
ACTION_TURN_OFF = "TURN_OFF"
ACTION_KEEP = "KEEP"
ACTION_DISABLED = "DISABLED"

def judge_light_action(
    db: Session,
    device_id: int,
    light_intensity: float,
) -> str:
    config = (
        db.query(ThresholdConfig)
        .filter(ThresholdConfig.device_id == device_id)
        .first()
    )

    if config is None:
        config = ThresholdConfig(
            device_id=device_id,
            low_threshold=100,
            high_threshold=300,
            enabled=True,
        )
        
        db.add(config)
        

    if not config.enabled:
        return ACTION_DISABLED

    if light_intensity < config.low_threshold:
        return ACTION_TURN_ON
    
    if light_intensity > config.high_threshold:
        return ACTION_TURN_OFF

    return ACTION_KEEP
    