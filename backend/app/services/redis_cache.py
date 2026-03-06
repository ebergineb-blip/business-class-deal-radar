import json
from typing import Any, Optional

import redis

from app.core.config import get_settings


settings = get_settings()
redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)


def set_json(key: str, value: Any, ttl_seconds: int | None = None) -> None:
    data = json.dumps(value, default=str)
    if ttl_seconds:
        redis_client.setex(key, ttl_seconds, data)
    else:
        redis_client.set(key, data)


def get_json(key: str) -> Optional[Any]:
    data = redis_client.get(key)
    if not data:
        return None
    return json.loads(data)


def delete_key(key: str) -> None:
    redis_client.delete(key)

