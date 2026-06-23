"""Redis 工具模块"""
import json
from functools import wraps
from flask_jwt_extended import get_jwt_identity, get_jwt


# 全局 Redis 客户端
_redis_client = None

# JWT Token 黑名单键前缀
JWT_BLACKLIST_PREFIX = "jwt:blacklist:"

# 缓存键前缀
CACHE_WEATHER_PREFIX = "weather:"
CACHE_RANKING_KEY = "share:ranking"


def init_redis(app, redis_client):
    """初始化 Redis 客户端"""
    global _redis_client
    _redis_client = redis_client
    return redis_client


def get_redis():
    """获取 Redis 客户端"""
    return _redis_client


class RedisCache:
    """Redis 缓存封装类"""

    def __init__(self, client=None):
        self.client = client or _redis_client

    def get(self, key):
        """获取缓存"""
        if not self.client:
            return None
        try:
            value = self.client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception:
            return None

    def set(self, key, value, expire=None):
        """设置缓存"""
        if not self.client:
            return False
        try:
            self.client.set(key, json.dumps(value), ex=expire)
            return True
        except Exception:
            return False

    def delete(self, key):
        """删除缓存"""
        if not self.client:
            return False
        try:
            self.client.delete(key)
            return True
        except Exception:
            return False

    def exists(self, key):
        """检查键是否存在"""
        if not self.client:
            return False
        try:
            return bool(self.client.exists(key))
        except Exception:
            return False


# 缓存实例
cache = RedisCache()


def add_to_blacklist(jti, expire=604800):
    """
    将 JWT Token JTI 加入黑名单

    Args:
        jti: JWT Token ID
        expire: 过期时间（秒），默认7天（与 JWT 过期时间一致）

    Returns:
        bool: 是否成功加入黑名单
    """
    if not _redis_client:
        return False
    try:
        key = f"{JWT_BLACKLIST_PREFIX}{jti}"
        _redis_client.setex(key, expire, "1")
        return True
    except Exception:
        return False


def is_token_blacklisted(jti):
    """
    检查 JWT Token 是否在黑名单中

    Args:
        jti: JWT Token ID

    Returns:
        bool: 是否在黑名单中
    """
    if not _redis_client:
        return False
    try:
        key = f"{JWT_BLACKLIST_PREFIX}{jti}"
        return bool(_redis_client.exists(key))
    except Exception:
        return False


def remove_from_blacklist(jti):
    """
    将 JWT Token 从黑名单移除（通常不需要，除非提前失效）

    Args:
        jti: JWT Token ID

    Returns:
        bool: 是否成功移除
    """
    if not _redis_client:
        return False
    try:
        key = f"{JWT_BLACKLIST_PREFIX}{jti}"
        _redis_client.delete(key)
        return True
    except Exception:
        return False


def cache_weather(user_id, weather_data, expire=3600):
    """
    缓存用户今日天气数据

    Args:
        user_id: 用户ID
        weather_data: 天气数据
        expire: 过期时间（秒），默认1小时

    Returns:
        bool: 是否成功缓存
    """
    if not _redis_client:
        return False
    try:
        key = f"{CACHE_WEATHER_PREFIX}{user_id}"
        _redis_client.setex(key, expire, json.dumps(weather_data))
        return True
    except Exception:
        return False


def get_cached_weather(user_id):
    """
    获取缓存的用户天气数据

    Args:
        user_id: 用户ID

    Returns:
        dict: 天气数据，如果不存在返回 None
    """
    if not _redis_client:
        return None
    try:
        key = f"{CACHE_WEATHER_PREFIX}{user_id}"
        value = _redis_client.get(key)
        if value:
            return json.loads(value)
        return None
    except Exception:
        return None


def invalidate_weather_cache(user_id):
    """
    使天气缓存失效

    Args:
        user_id: 用户ID

    Returns:
        bool: 是否成功失效
    """
    if not _redis_client:
        return False
    try:
        key = f"{CACHE_WEATHER_PREFIX}{user_id}"
        _redis_client.delete(key)
        return True
    except Exception:
        return False


def cache_ranking(ranking_data, expire=300):
    """
    缓存分享排行榜数据

    Args:
        ranking_data: 排行榜数据
        expire: 过期时间（秒），默认5分钟

    Returns:
        bool: 是否成功缓存
    """
    if not _redis_client:
        return False
    try:
        _redis_client.setex(CACHE_RANKING_KEY, expire, json.dumps(ranking_data))
        return True
    except Exception:
        return False


def get_cached_ranking():
    """
    获取缓存的排行榜数据

    Returns:
        dict: 排行榜数据，如果不存在返回 None
    """
    if not _redis_client:
        return None
    try:
        value = _redis_client.get(CACHE_RANKING_KEY)
        if value:
            return json.loads(value)
        return None
    except Exception:
        return None


def invalidate_ranking_cache():
    """
    使排行榜缓存失效

    Returns:
        bool: 是否成功失效
    """
    if not _redis_client:
        return False
    try:
        _redis_client.delete(CACHE_RANKING_KEY)
        return True
    except Exception:
        return False

