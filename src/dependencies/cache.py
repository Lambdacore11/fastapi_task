from typing import Annotated

from fastapi import Depends
from redis.asyncio import Redis

from ..config.settings import settings


async def get_async_redis() -> Redis:
    return Redis.from_url(
        settings.redis.cache_url,
        encoding="utf-8",
        decode_responses=True,
    )


CacheDep = Annotated[Redis, Depends(get_async_redis)]
