import json
import logging
from typing import AsyncIterator, Callable

import redis.asyncio as aioredis

from app.config import settings

logger = logging.getLogger(__name__)

# Module-level Redis connection pool (shared across app)
_redis: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis


async def close_redis():
    global _redis
    if _redis:
        await _redis.aclose()
        _redis = None


async def publish(channel: str, message: dict) -> None:
    """Publish a JSON message to a Redis channel."""
    r = await get_redis()
    await r.publish(channel, json.dumps(message))


async def subscribe_and_process(channel: str, callback: Callable[[dict], None]) -> None:
    """Subscribe to a Redis channel and call callback for each message.
    
    Runs indefinitely — caller is responsible for cancellation.
    """
    r = await get_redis()
    pubsub = r.pubsub()
    await pubsub.subscribe(channel)
    logger.info(f"Subscribed to Redis channel: {channel}")
    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                try:
                    data = json.loads(message["data"])
                    await callback(data)
                except Exception as exc:
                    logger.error(f"Error processing message on {channel}: {exc}")
    finally:
        await pubsub.unsubscribe(channel)
        await pubsub.aclose()
