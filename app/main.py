from contextlib import asynccontextmanager

from threading import Thread, Event


from fastapi import FastAPI

from app.mqtt.client import mqtt_client
from app.services.telemetry_consumer import start_telemetry_consumer
from app.tasks.offline_task import start_offline_check_scheduler, stop_offline_check_scheduler
from app.routers.health import router as health_router
from app.routers.devices import router as device_router
from app.routers.light_data import router as light_data_router
from app.routers.threshold import router as threshold_router
from app.routers.controls import router as control_router
from app.routers.alarm_logs import router as alarm_logs_router
from app.routers.agent import router as agent_router

stop_telemetry_consumer_event = Event()
telemetry_consumer_thread: Thread | None = None

@asynccontextmanager
async def lifespan(app:FastAPI):
    mqtt_client.start()
    start_offline_check_scheduler()
    global telemetry_consumer_thread

    stop_telemetry_consumer_event.clear()

    telemetry_consumer_thread = Thread(
        target=start_telemetry_consumer,
        args=(stop_telemetry_consumer_event,),
        daemon=True,
    )
    telemetry_consumer_thread.start()
    print("telemetry consumer 已启动")

    yield

    stop_telemetry_consumer_event.set()
    stop_offline_check_scheduler()
    mqtt_client.stop()

app = FastAPI(
    title="Smart Streetlight Backend",
    version="0.1.0",
    description="智慧路灯节能系统后端服务",
    lifespan=lifespan,
)

app.include_router(health_router, prefix="/api")
app.include_router(device_router, prefix="/api")
app.include_router(light_data_router, prefix="/api")
app.include_router(threshold_router, prefix="/api")
app.include_router(control_router, prefix="/api")
app.include_router(alarm_logs_router, prefix="/api")
app.include_router(agent_router, prefix="/api")

@app.get("/")
def read_root()-> dict[str, str]:
    return {"message": "Smart Streetlight Backend is running"}

