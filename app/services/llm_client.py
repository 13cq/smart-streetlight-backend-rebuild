import logging

from openai import OpenAI

from app.core.config import settings

logger = logging.getLogger(__name__)

def generate_agent_answer(
    question: str,
    context: dict,
    intent: str = "general",
) -> dict:
    if not settings.llm_enabled:
        return generate_mock_answer(
            question=question,
            context=context,
            intent=intent,
        )

    try:
        return generate_llm_answer(
            question=question,
            context=context,
            intent=intent,
        )

    except Exception as exc:
        logger.error("LLM调用失败，回退到 mock 回答：%s", exc)

        fallback_result = generate_mock_answer(
            question=question,
            context=context,
            intent=intent,
        )

        return {
            "answer": fallback_result["answer"],
            "source": "fallback",
        }

def generate_mock_answer(
    question: str,
    context: dict,
    intent: str = "general",
) -> dict:
    context_summary = context.get("context_summary", "")

    if not context.get("found", True):
        return {
            "answer": context_summary,
            "source": "mock",
        }

    if context.get("scope") == "device":
        if intent == "offline":
            device = context.get("device")
            latest_alarm_logs = context.get("latest_alarm_logs", [])

            if device is None:
                answer = "当前没有查询到设备信息, 无法分析离线原因"

            else:
                offline_alarm_logs = [
                    log for log in latest_alarm_logs
                    if log.alarm_type == "DEVICE_OFFLINE"
                ]

                if offline_alarm_logs:
                    alarm_text = "; ".join(
                        [
                            f"时间 {log.created_at}, 说明: {log.message}"
                            for log in offline_alarm_logs
                        ]
                    )

                    answer = (
                        f"这台设备当前的在线状态为 {device.online_status},"
                        f"最后心跳时间为 {device.last_heartbeat_at},"
                        f"最近存在 DEVICE_OFFLINE 报警: {alarm_text}。"
                        "初步判断该设备离线可能与心跳超时有关,"
                        "建议优先检查设备供电、网络连接、MQTT/HTTP 上报程序以及心跳定时发送程序。"
                    )
                else:
                    answer = (
                        f"这台设备当前在线状态为 {device.online_status}，"
                        f"最后心跳时间为 {device.last_heartbeat_at}。"
                        "当前没有查询到最近的 DEVICE_OFFLINE 报警记录，"
                        "建议继续检查设备心跳上报是否正常，并确认离线检测任务是否已启动。"
                    )

        elif intent == "alarm":
            latest_alarm_logs = context.get("latest_alarm_logs", [])

            if not latest_alarm_logs:
                answer = (
                    "当前没有查询到这台设备的报警记录。"
                    "说明系统暂时没有记录到该设备的离线、异常或故障报警。"
                )

            else:
                alarm_text = "; ".join(
                    [
                        f"{log.alarm_type}, 等级 {log.alarm_level}, 时间 {log.created_at}, 说明: {log.message}"
                        for log in latest_alarm_logs
                    ]
                )

                answer = (
                    f"这台设备最近有报警记录：{alarm_text}。"
                    "建议重点查看报警类型、报警发生时间以及是否存在连续重复报警"
                )

        elif intent == "light":
           latest_light = context.get("latest_light")
           threshold = context.get("threshold")

           if latest_light is None:
            answer = (
                "当前没有查询到这台设备的光照上报数据。"
                "建议先检查设备是否正常上报 light-data 或 MQTT telemetry 数据。"
            )

           else:
            threshold_text = "当前暂无阈值配置。"

            if threshold is not None:
                threshold_text = (
                    f"当前低阈值为 {threshold.low_threshold}，"
                    f"高阈值为 {threshold.high_threshold}，"
                    f"启用状态为 {threshold.enabled}。"
                )
            
            answer = (
                f"这台设备最近一次光照强度为 {latest_light.light_intensity}，"
                f"灯状态为 {latest_light.lamp_status}，"
                f"上报时间为 {latest_light.reported_at}。"
                f"{threshold_text}"
                "建议结合光照强度和阈值配置判断当前灯光控制是否符合节能策略。"
            )



        elif intent == "control":
            latest_control_logs = context.get("latest_control_logs", [])

            if not latest_control_logs:
                answer = (
                    "当前没有查询到这台设备的控制记录。"
                    "说明最近没有人工或系统下发开灯、关灯等控制指令。"
                )
            else:
                control_text = "; ".join(
                    [
                        f"{log.command}, 操作人 {log.operator}, 时间 {log.created_at}"
                        for log in latest_control_logs
                    ]
                )

                answer = (
                    f"这台设备最近有控制记录: {control_text}。"
                    "建议核对控制指令、操作人和操作时间, 确认是否符合预期"
                )

        else:
            answer = (
                "这台设备的运行上下文已经整理完成。"
                "建议综合查看在线状态、最后心跳时间、最近光照数据、控制日志和报警日志。"
            )

        return {
            "answer": answer,
            "source": "mock",
        }

    if context.get("scope") == "system":
        offline_devices = context.get("offline_devices", [])

        if offline_devices:
            offline_names = "、".join(
                [
                    f"{device.device_code}({device.device_name})"
                    for device in offline_devices
                ]
            )

            answer = (
                f"当前系统需要重点关注 {offline_names}。"
                "这些设备处于离线状态，建议优先检查设备供电、网络连接和心跳上报是否正常，"
                "同时查看最近的 DEVICE_OFFLINE 报警记录。"
            )
        else:
            answer = (
                "当前系统没有发现离线设备。"
                "建议继续关注设备心跳、光照数据上报和报警日志变化。"
            )

        return {
            "answer": answer,
            "source": "mock",
        }

    return {
        "answer": "当前无法生成智能体回答，请检查上下文数据。",
        "source": "fallback",
    }

def generate_llm_answer(
    question: str,
    context: dict,
    intent: str = "general",
) -> dict:
    context_summary = context.get("context_summary", "")

    if not settings.llm_api_key:
        raise ValueError("LLM_API_KEY 未配置")

    client_kwargs = {
        "api_key": settings.llm_api_key,
        "timeout": float(settings.llm_timeout_seconds),
    }

    if settings.llm_base_url:
        client_kwargs["base_url"] = settings.llm_base_url

    client = OpenAI(**client_kwargs)

    system_prompt = (
        "你是智慧路灯节能系统的运维智能体。"
        "你只能基于后端提供的系统上下文回答问题。"
        "如果上下文中没有相关数据，要明确说明无法从当前数据判断，不能编造。"
        "回答要简洁、具体，并给出必要的排查建议。"
    )

    user_input = (
        f"用户问题：{question}\n"
        f"问题意图：{intent}\n"
        f"系统上下文：{context_summary}\n"
        "请基于以上上下文回答用户问题。"
    )

    response = client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input},
        ],
    )

    answer = response.choices[0].message.content

    return {
        "answer": answer,
        "source": "llm",
    }