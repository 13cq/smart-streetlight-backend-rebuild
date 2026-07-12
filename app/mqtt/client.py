import logging

import paho.mqtt.client as mqtt

from app.core.config import settings
from app.mqtt.handlers import handle_telemetry_message

logger = logging.getLogger(__name__)

MQTT_TELEMETRY_TOPIC = "streetlight-rebuild/+/telemetry"

class MQTTClient:
    def __init__(self):
        self.client = mqtt.Client(client_id = settings.mqtt_client_id)

        if settings.mqtt_username:
            self.client.user_name_pw_set(
                username = settings.mqtt_username,
                password = settings.mqtt_password,
            )

        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logger.info("MQTT Broker 连接成功")
            client.subscribe(MQTT_TELEMETRY_TOPIC)
            logger.info("已订阅 MQTT 主题：%s", MQTT_TELEMETRY_TOPIC)
        else:
            logger.error("MQTT Broker 连接失败, rc=%s", rc)

    def on_message(self, client, userdata, msg):
        handle_telemetry_message(topic=msg.topic, payload=msg.payload)
    
    def start(self):
        if not settings.mqtt_enabled:
            logger.info("MQTT_ENABLED=false, 跳过MQTT连接")
            return
        
        try:
            self.client.connect(settings.mqtt_host, settings.mqtt_port, keepalive=60)
            self.client.loop_start()
            logger.info("MQTT 客户端已启动")
        except Exception as exc:
            logger.error("MQTT 客户端启动失败：%s", exc)

    def stop(self):
        if not settings.mqtt_enabled:
            return

        self.client.loop_stop()
        self.client.disconnect()
        logger.info("MQTT 客户端已停止")

mqtt_client = MQTTClient()
