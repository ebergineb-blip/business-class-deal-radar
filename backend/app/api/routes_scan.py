from datetime import datetime, timezone

from fastapi import APIRouter

from app.services.redis_cache import redis_client
from app.workers.tasks import build_deal_cache, scan_prices


router = APIRouter(prefix="/api", tags=["scan"])

LAST_SCAN_KEY = "scan:last_triggered"


@router.post("/scan")
def trigger_scan():
    scan_prices.delay()
    build_deal_cache.delay()
    try:
        redis_client.set(LAST_SCAN_KEY, datetime.now(timezone.utc).isoformat())
    except Exception:
        pass
    return {"status": "queued"}


@router.get("/scan/status")
def scan_status():
    try:
        t = redis_client.get(LAST_SCAN_KEY)
    except Exception:
        t = None
    return {"last_triggered": t}

