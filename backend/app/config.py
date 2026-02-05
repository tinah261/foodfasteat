"""
Configuration de l'application
"""
from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import field_validator
from functools import lru_cache


class Settings(BaseSettings):
    """Configuration de l'application"""
    
    # Application
    APP_NAME: str = "Food Delivery API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api"
    
    # Database
    DATABASE_URL: str = "postgresql://fooduser:123@localhost:5432/foodfastdelivery"
    DATABASE_ECHO: bool = False
    
    # JWT & Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production-min-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8501",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8501",
        "*"
    ]
    
    # WebSocket
    WEBSOCKET_PORT: int = 8765
    WEBSOCKET_HOST: str = "0.0.0.0"
    
    # Delivery Settings
    MAX_DELIVERY_DISTANCE_KM: float = 20.0
    BASE_DELIVERY_FEE: float = 2.0
    DELIVERY_FEE_PER_KM: float = 0.5
    BASE_DELIVERY_TIME_MINUTES: int = 20
    TIME_PER_KM_MINUTES: float = 2.0
    
    # Tax
    TAX_RATE: float = 0.10
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    # Email (optionnel pour notifications)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: Optional[int] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    
    # Validators pour gérer les chaînes vides
    @field_validator('SMTP_PORT', mode='before')
    @classmethod
    def empty_str_to_none(cls, v):
        """Convertit les chaînes vides en None"""
        if v == '' or v is None:
            return None
        return v
    
    # File Upload
    MAX_UPLOAD_SIZE_MB: int = 5
    ALLOWED_IMAGE_EXTENSIONS: List[str] = ["jpg", "jpeg", "png", "webp"]
    
    # Redis (optionnel pour cache)
    REDIS_URL: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Retourne les paramètres de l'application (cached)
    """
    return Settings()


# Instance globale
settings = get_settings()