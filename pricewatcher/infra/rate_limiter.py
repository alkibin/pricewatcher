import time
from pricewatcher.infra.redis_client import redis_client


def check_rate_limit(key_prefix: str, limit: int, window_seconds: int = 60) -> bool:
    window = int(time.time() // window_seconds)
    key = f"rate_limit:{key_prefix}:{window}"
    current = redis_client.incr(key)
    if current == 1:
        redis_client.expire(key, window_seconds)
    return current <= limit