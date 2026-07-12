import json
import logging
from datetime import datetime


from app.services.telemetry_queue import put_telemetry


logger = logging.getLogger(__name__)

def parse_reported_at(timestamp: str | None) -> datetime:
    if not timestamp:
        return datetime.now()

    try:
        return datetime.fromisoformat(timestamp)
    except ValueError:
        logger.warning("MQTT timestamp 格式错误, 使用当前时间: %s", timestamp)
        return datetime.now()

def handle_telemetry_message(topic: str, payload: bytes) -> None:
    payload_text = payload.decode("utf-8", errors="ignore")

    try:
        data = json.loads(payload_text)
    except json.JSONDecodeError:
        logger.warning("MQTT payload 不是合法JSON, topic=%s, payload=%s", topic, payload_text)
        return

    device_code = data.get("deviceId")
    light_intensity = data.get("lightIntensity")
    lamp_status = data.get("lampStatus")
    voltage = data.get("voltage")
    timestamp = data.get("timestamp")

    if not device_code:
        logger.warning("MQTT payload 缺少 deviceId, topic=%s, payload=%s",topic, payload_text)
        return

    if light_intensity is None:
        logger.warning("MQTT payload 缺少 lightIntensity, topic=%s, payload=%s", topic, payload_text)
        return
    
    try:
        telemetry_data = {
            "device_code": device_code,
            "light_intensity": float(light_intensity),
            "lamp_status": lamp_status or "unknown",
            "voltage": float(voltage) if voltage is not None else None,
            "reported_at":parse_reported_at(timestamp),
        }

    except ValueError as exc:
        logger.warning(
            "MQTT payload 数值格式错误, topic=%s, payload=%s, error=%s",
            topic,
            payload_text,
            exc,
        )
        return

    put_telemetry(telemetry_data)

    logger.info(
        "MQTT telemetry 数据已放入队列, device_code=%s, light_intensity=%s",
        device_code,
        light_intensity,
    )#未完成
        
        