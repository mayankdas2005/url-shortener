import redis
from app.config import settings

# Initialize Redis client with decode_responses=True to handle strings directly
redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
