import redis

from app.core.config import settings


def create_redis_client() -> redis.Redis:
    return redis.Redis(
        host = settings.redis_host,
        port = settings.redis_port,
        db = settings.redis_db,
        password = settings.redis_password or None,
        decode_responses = True,
    )

redis_client = create_redis_client()