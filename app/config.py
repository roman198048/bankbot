"""Конфигурация бота."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Настройки приложения."""
    
    bot_token: str
    admin_chat_id: int
    storage: str = "postgres"  # postgres или sheets
    
    # PostgreSQL
    database_url: str = ""
    
    # Google Sheets
    google_sheets_credentials_json: str = ""
    google_sheet_id: str = ""
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

