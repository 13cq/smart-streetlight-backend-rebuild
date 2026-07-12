import re


DEVICE_CODE_PATTERN = r"\bSL-\d+\b"

def extract_device_code_from_question(question: str) -> str| None:
    match = re.search(DEVICE_CODE_PATTERN, question.upper())

    if match is None:
        return None

    return match.group(0)

def detect_question_intent(question: str) -> str:
    question_lower = question.lower()

    offline_keywords = ["离线", "掉线", "不在线", "心跳", "断开"]
    alarm_keywords = ["报警", "异常", "告警", "故障"]
    light_keywords = ["光照", "亮度", "灯光", "光强"]
    control_keywords = ["控制", "开灯", "关灯", "打开", "关闭", "操作记录"]

    if any(keyword in question_lower for keyword in offline_keywords):
        return "offline"

    if any(keyword in question_lower for keyword in alarm_keywords):
        return "alarm"

    if any(keyword in question_lower for keyword in light_keywords):
        return "light"

    if any(keyword in question_lower for keyword in control_keywords):
        return "control"

    return "general"