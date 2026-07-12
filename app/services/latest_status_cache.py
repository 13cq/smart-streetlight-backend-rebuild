import json

from app.core.redis_client import redis_client
from app.models.device_latest_status import DeviceLatestStatus


LATEST_STATUS_TTL_SECONDS = 60


def build_latest_status_key(device_code: str) -> str:
    return f"device:{device_code}:latest"


def set_latest_status_cache(
    device_code: str,
    latest_status: DeviceLatestStatus,
) -> None:
    key = build_latest_status_key(device_code)

    value = {
        "id": latest_status.id,
        "device_id": latest_status.device_id,
        "device_code": device_code,
        "light_intensity": latest_status.light_intensity,
        "lamp_status": latest_status.lamp_status,
        "voltage": latest_status.voltage,
        "reported_at": latest_status.reported_at.isoformat(),
        "updated_at": latest_status.updated_at.isoformat(),
    }

    redis_client.set(
        key,
        json.dumps(value, ensure_ascii=False),
        ex=LATEST_STATUS_TTL_SECONDS,
    )


def get_latest_status_cache(device_code: str) -> dict | None:
    key = build_latest_status_key(device_code)

    value = redis_client.get(key)

    if value is None:
        return None

    return json.loads(value)



def delete_latest_status_cache(device_code: str) -> None:
    key = build_latest_status_key(device_code)
    redis_client.delete(key)