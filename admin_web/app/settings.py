"""Настройки приложения."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Настройки."""
    
    database_url: str
    admin_base_url: str = "http://localhost:8000"
    session_secret: str
    admin_create_token: str = ""
    bot_api_token: str
    cors_origins: str = "http://localhost:8000"
    environment: str = "development"
    
    @property
    def cors_origins_list(self):
        """Получить список CORS origins."""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

