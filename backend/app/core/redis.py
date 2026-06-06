"""
Redis配置
"""
import redis.asyncio as redis
from app.core.config import settings

# Redis连接池
redis_pool = None


async def init_redis():
    """初始化Redis连接"""
    global redis_pool
    redis_pool = redis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True
    )


async def get_redis() -> redis.Redis:
    """获取Redis连接"""
    return redis_pool


async def close_redis():
    """关闭Redis连接"""
    if redis_pool:
        await redis_pool.close()
