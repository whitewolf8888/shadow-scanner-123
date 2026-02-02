from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:shadow123@db:5432/shadowdb"
    REDIS_URL: str = "redis://redis:6379"
    JWT_SECRET: str = "change-this-secret-key"
    ENCRYPTION_KEY: str = "change-this-encryption-key"
    
    OPENAI_API_KEY: str = ""
    SHODAN_API_KEY: str = ""
    CENSYS_API_ID: str = ""
    CENSYS_API_SECRET: str = ""
    VIRUSTOTAL_API_KEY: str = ""
    
    STRIPE_SECRET_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""
    STRIPE_PRICE_PRO: str = ""
    STRIPE_PRICE_ENTERPRISE: str = ""
    
    FRONTEND_URL: str = "http://localhost:5173"
    DOMAIN: str = "localhost"
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()