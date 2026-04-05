import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from celery import Celery
from celery.schedules import crontab
from core.config import settings

# импортируем все модели чтобы SQLAlchemy знал о таблицах
from models.users import User  # noqa: F401
from models.workspaces import Workspace  # noqa: F401
from models.meeting_rooms import MeetingRoom  # noqa: F401
from models.bookings import Booking  # noqa: F401
from models.blocked_slots import BlockedSlots  # noqa: F401
from models.notifications import Notifications  # noqa: F401
from models.operating_hours import OperatingHours  # noqa: F401


app = Celery(
    "coworking",
    broker=settings.RABBITMQ_URL,
    backend=settings.REDIS_URL,
    include=[
        "tasks.qr_tasks",
        "tasks.notification_tasks",
        "tasks.cleanup_tasks",
        "tasks.report_tasks"
        ]
)


app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Europe/Moscow",
    enable_utc=True,
    task_routes={
        "tasks.qr_tasks.*":           {"queue": "qr"},
        "tasks.notification_tasks.*": {"queue": "notifications"},
        "tasks.cleanup_tasks.*":      {"queue": "cleanup"},
        "tasks.report_tasks.*":       {"queue": "analytics"},
    },
    beat_schedule={
        "cancel-unpaid-bookings": {
            "task": "tasks.cleanup_tasks.cancel_unpaid_bookings",
            "schedule": 900.0,  # каждые 15 минут
        },
        "daily-report": {
            "task": "tasks.report_tasks.daily_report",
            "schedule": crontab(hour=23, minute=0),
        },
    }
)