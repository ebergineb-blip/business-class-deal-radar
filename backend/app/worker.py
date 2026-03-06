from app.workers.celery_app import celery_app

# Import tasks so Celery discovers them (scan_prices, build_deal_cache, generate_routes)
from app.workers import tasks  # noqa: F401

__all__ = ["celery_app"]

