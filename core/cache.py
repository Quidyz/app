import json
import redis
from core.config import settings

client = redis.from_url(settings.REDIS_URL, decode_responses=True)

# __________ Базовые операции __________

def cache_set(key: str, value: dict, expire: int = 360):
    """Сохранить данные в кэше c указанием срока действия."""
    client.setex(key, expire, json.dumps(value))

def cache_get(key: str):
    """Получить данные из кэша."""
    data = client.get(key)
    return json.loads(data) if data else None

def cache_delete(key: str) -> None:
    """Удалить данные из кэша."""
    client.delete(key)
    
def cache_delete_pattern(pattern: str) -> None:
    """Удалить все ключи, соответствующие шаблону."""
    for key in client.scan_iter(pattern):
        client.delete(key)
        
        
# __________ Rate limiting _________

def rate_limit_check(key: str, limit: int = 10, period: int = 3600) -> bool:
    """Проверить, не превышен ли лимит запросов."""
    current = client.get(key)
    
    if current is None:
        client.setex(key, period, 1)
        return True
    elif int(current) < limit:
        client.incr(key)
        return True
    else:
        return False