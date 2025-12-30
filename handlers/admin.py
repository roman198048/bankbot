"""Админ-команды."""
from aiogram import Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message

from app.config import settings
from utils.loader import reload_faq_questions
import logging

logger = logging.getLogger(__name__)


async def cmd_reload_faq(message: Message):
    """Перезагрузить FAQ вопросы (только для админа)."""
    if message.from_user.id != settings.admin_chat_id:
        await message.answer("❌ Эта команда доступна только администратору.")
        return
    
    try:
        faq_data = reload_faq_questions()
        categories = faq_data.get("categories", [])
        total_questions = sum(len(cat.get("questions", [])) for cat in categories)
        await message.answer(
            f"✅ FAQ обновлен!\n\n"
            f"Загружено категорий: {len(categories)}\n"
            f"Всего вопросов: {total_questions}"
        )
        logger.info(f"FAQ reloaded by admin {message.from_user.id}")
    except Exception as e:
        error_msg = f"❌ Ошибка при обновлении FAQ: {str(e)}"
        await message.answer(error_msg)
        logger.error(f"Error reloading FAQ: {e}")


def register_handlers(dp: Dispatcher):
    """Регистрация админ-команд."""
    dp.message.register(cmd_reload_faq, Command("reload_faq"))

