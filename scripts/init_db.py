"""Скрипт инициализации базы данных."""
import asyncio
import sys
from pathlib import Path

# Добавляем корневую директорию в путь
sys.path.insert(0, str(Path(__file__).parent.parent))

from db.base import init_db
from app.config import settings


async def main():
    """Инициализация БД."""
    if settings.storage.lower() != "postgres":
        print("Этот скрипт работает только с PostgreSQL.")
        print(f"Текущее хранилище: {settings.storage}")
        return
    
    if not settings.database_url:
        print("Ошибка: DATABASE_URL не установлен в .env")
        return
    
    print("Инициализация базы данных...")
    try:
        await init_db()
        print("✅ База данных успешно инициализирована!")
    except Exception as e:
        print(f"❌ Ошибка при инициализации: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

