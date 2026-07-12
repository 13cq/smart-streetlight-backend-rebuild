import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.core.database import SessionLocal
from app.services.offline_check import check_offline_devices

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()

def run_offline_check_task() -> None:
    db = SessionLocal()

    try:
        offline_cout = check_offline_devices(
            db=db,
            timeout_minutes=5,
        )

        if offline_cout > 0:
            logger.warning("离线检测完成, 发现 %s 台设备离线", offline_cout)

    except Exception as exc:
        db.rollback()
        logger.error("离线检测定时任务执行失败: %s", exc)

    finally:
        db.close()


def start_offline_check_scheduler() -> None:
    if scheduler.running:
        return
    

    scheduler.add_job(
        run_offline_check_task,
        "interval",
        seconds=60,
        id="offline_check_task",
        replace_existing=True,
    )

    scheduler.start()
    logger.info("离线检测定时任务已启动")

def stop_offline_check_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown()
        logger.info("离线检测定时任务已停止")