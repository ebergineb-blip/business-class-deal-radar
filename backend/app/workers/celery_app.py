from celery import Celery

from app.core.config import get_settings


settings = get_settings()

celery_app = Celery(
    "deal_radar_worker",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.timezone = "UTC"

celery_app.conf.beat_schedule = {
    "generate-routes-daily": {
        "task": "app.workers.tasks.generate_routes",
        "schedule": 24 * 60 * 60,
    },
    "scan-prices-every-4h": {
        "task": "app.workers.tasks.scan_prices",
        "schedule": 4 * 60 * 60,
    },
    "rank-deals-every-4h": {
        "task": "app.workers.tasks.build_deal_cache",
        "schedule": 4 * 60 * 60,
    },
}

