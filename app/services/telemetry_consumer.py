
import time

from threading import Event
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.device import Device
from app.models.light_data import LightData
from app.services.latest_status_service import upsert_device_latest_status
from app.services.telemetry_queue import get_telemetry_batch
from app.services.auto_control import judge_light_action

BATCH_SIZE = 100
SLEEP_SECONDS = 1

def process_telemetry_batch(db: Session, batch: list[dict]) -> None:
    for item in batch:
        device_code = item.get("device_code")

        device = (
            db.query(Device)
            .filter(Device.device_code == device_code)
            .first()
        )

        if device is None:
            print(f"未知设备上报, 已跳过: {device_code}")
            continue

        db_light_data = LightData(
            device_id = device.id,
            light_intensity = item["light_intensity"],
            lamp_status = item["lamp_status"],
            voltage = item.get("voltage"),
            reported_at = item["reported_at"],
        )

        db.add(db_light_data)

        upsert_device_latest_status(
            db=db,
            device_id=device.id,
            light_intensity=item["light_intensity"],
            lamp_status=item["lamp_status"],
            voltage=item.get("voltage"),
            reported_at=item["reported_at"],
        )

        action = judge_light_action(
            db=db,
            device_id=device.id,
            light_intensity=item["light_intensity"],
        )

        print(f"MQTT 自动判断结果: device_code={device_code}, light_intensity={item["light_intensity"]}, action={action}")


def start_telemetry_consumer(stop_event: Event) -> None:
    while not stop_event.is_set():
        batch = get_telemetry_batch(BATCH_SIZE)

        if not batch:
            stop_event.wait(SLEEP_SECONDS)
            continue

        db = SessionLocal()

        try:
            process_telemetry_batch(db, batch)
            db.commit()
            print(f"批量写入成功： {len(batch)} 条 telemetry 数据")

        except Exception as e:
            db.rollback()
            print(f"批量写入失败, 已回滚: {e}")

        finally:
            db.close()