from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME: str = "Система управления коворкинг-пространством"
    APP_VERSION: str = "1.0.0"
    
    DATABASE_URL: str
    REDIS_URL: str
    RABBITMQ_URL: str
    
    JWT_SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    
    QR_OUTPUT_DIR: str = "./qr_codes"
    
    class Config:
        env_file = ".env"
        
@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()