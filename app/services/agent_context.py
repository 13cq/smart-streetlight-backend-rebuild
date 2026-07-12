from datetime import datetime

from sqlalchemy.orm import Session

from app.models.alarm_log import AlarmLog
from app.models.control_log import ControlLog
from app.models.device import Device
from app.models.light_data import LightData
from app.models.threshold_config import ThresholdConfig
from app.models.device_latest_status import DeviceLatestStatus


def format_time(value: datetime | None) -> str:
    if value is None:
        return "无记录"

    return value.strftime("%Y-%m-%d %H:%M:%S")


def build_agent_context(
    db: Session,
    device_code: str | None = None,
) -> dict:
    if device_code:
        return build_device_context(db=db, device_code=device_code)

    return build_system_context(db=db)


def build_device_context(
    db: Session,
    device_code: str,
) -> dict:
    device = (
        db.query(Device)
        .filter(Device.device_code == device_code)
        .first()
    )

    if device is None:
        return {
            "found": False,
            "context_summary": f"未找到设备编号为 {device_code} 的设备。",
        }

    latest_light = (
       db.quety(DeviceLatestStatus)
       .filter(DeviceLatestStatus.device_id == device_id)
       .first()
    )

    threshold = (
        db.query(ThresholdConfig)
        .filter(ThresholdConfig.device_id == device.id)
        .first()
    )

    latest_control_logs = (
        db.query(ControlLog)
        .filter(ControlLog.device_id == device.id)
        .order_by(ControlLog.created_at.desc())
        .limit(3)
        .all()
    )

    latest_alarm_logs = (
        db.query(AlarmLog)
        .filter(AlarmLog.device_id == device.id)
        .order_by(AlarmLog.created_at.desc())
        .limit(3)
        .all()
    )

    light_summary = "暂无光照数据"
    if latest_light is not None:
        light_summary = (
            f"最近光照强度 {latest_light.light_intensity}，"
            f"灯状态 {latest_light.lamp_status}，"
            f"上报时间 {format_time(latest_light.reported_at)}"
        )

    threshold_summary = "暂无阈值配置"
    if threshold is not None:
        threshold_summary = (
            f"低阈值 {threshold.low_threshold}，"
            f"高阈值 {threshold.high_threshold}，"
            f"启用状态 {threshold.enabled}"
        )

    control_summary = "暂无控制日志"
    if latest_control_logs:
        control_summary = "；".join(
            [
                f"{log.command}，操作人 {log.operator}，时间 {format_time(log.created_at)}"
                for log in latest_control_logs
            ]
        )

    alarm_summary = "暂无报警日志"
    if latest_alarm_logs:
        alarm_summary = "；".join(
            [
                f"{log.alarm_type}，等级 {log.alarm_level}，说明 {log.message}，时间 {format_time(log.created_at)}"
                for log in latest_alarm_logs
            ]
        )

    context_summary = (
        f"设备编号：{device.device_code}；"
        f"设备名称：{device.device_name}；"
        f"位置：{device.location}；"
        f"在线状态：{device.online_status}；"
        f"灯状态：{device.light_status}；"
        f"最后心跳时间：{format_time(device.last_heartbeat_at)}；"
        f"{light_summary}；"
        f"{threshold_summary}；"
        f"最近控制日志：{control_summary}；"
        f"最近报警日志：{alarm_summary}"
    )

    return {
        "found": True,
        "scope": "device",
        "device": device,
        "latest_light": latest_light,
        "threshold": threshold,
        "latest_control_logs": latest_control_logs,
        "latest_alarm_logs": latest_alarm_logs,
        "context_summary": context_summary,
    }


def build_system_context(db: Session) -> dict:
    devices = db.query(Device).all()

    total_count = len(devices)
    offline_devices = [
        device for device in devices
        if device.online_status == "offline"
    ]

    latest_alarm_logs = (
        db.query(AlarmLog)
        .order_by(AlarmLog.created_at.desc())
        .limit(5)
        .all()
    )

    offline_summary = "暂无离线设备"
    if offline_devices:
        offline_summary = "，".join(
            [
                f"{device.device_code}({device.device_name})"
                for device in offline_devices
            ]
        )

    alarm_summary = "暂无报警日志"
    if latest_alarm_logs:
        alarm_summary = "；".join(
            [
                f"{log.alarm_type}，设备ID {log.device_id}，时间 {format_time(log.created_at)}"
                for log in latest_alarm_logs
            ]
        )

    context_summary = (
        f"系统当前共有 {total_count} 台设备；"
        f"离线设备数量 {len(offline_devices)}；"
        f"离线设备：{offline_summary}；"
        f"最近报警：{alarm_summary}"
    )

    return {
        "found": True,
        "scope": "system",
        "devices": devices,
        "offline_devices": offline_devices,
        "context_summary": context_summary,
    }