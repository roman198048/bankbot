"""Основной файл бота."""
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from app.config import settings
from handlers import setup_handlers
from utils.loader import load_faq_questions
from db.base import init_db


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Главная функция запуска бота."""
    # Загружаем FAQ вопросы
    load_faq_questions()
    
    # Инициализируем БД если используется PostgreSQL
    if settings.storage.lower() == "postgres":
        await init_db()
        logger.info("База данных инициализирована")
    
    # Создаем бота и диспетчер
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()
    
    # Регистрируем handlers
    setup_handlers(dp)
    
    logger.info("Бот запущен")
    
    # Запускаем polling
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

