import logging
from datetime import datetime, timedelta, timezone

from celery import Celery
from celery.schedules import crontab

from app.settings import settings
from app.db import SessionLocal
from app.db.models import Projects


celery_app = Celery(
    "app.celery_app",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)
celery_app.conf.task_ignore_result = True

logger = logging.getLogger("app")


@celery_app.task()
def unlock_projects_task():
    logger.info("Start unlocking projects...")
    with SessionLocal() as session:
        two_hours_ago = datetime.now(timezone.utc) - timedelta(hours=2)
        projects_to_unlock = (
            session.query(Projects)
            .filter(Projects.locked == True, Projects.updated_at <= two_hours_ago)
            .all()
        )

        for project in projects_to_unlock:
            project.locked = False
            project.updated_at = datetime.now(timezone.utc)

        session.commit()

    logger.info(f"Unlocked {len(projects_to_unlock)} projects. Finished.")


@celery_app.task()
def healthcheck_link_shortener_task():
    logger.info("Start healthcheck link shortener...")
    result = LinkShortenerClient(project_id=-1).healthcheck()
    logger.info(f"Result healthcheck {result}")


celery_app.conf.beat_schedule = {
    "unlock_projects_task": {
        "task": "app.celery_app.unlock_projects_task",
        "schedule": crontab(minute=0),  # every hour
    },
    "healthcheck_link_shortener_task": {
        "task": "app.celery_app.healthcheck_link_shortener_task",
        "schedule": crontab(minute=0),  # every hour
    }
}
