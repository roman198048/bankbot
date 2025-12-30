"""Уведомления менеджеру."""
from datetime import datetime
from typing import Optional
from aiogram import Bot

from app.config import settings


async def notify_manager(
    bot: Bot,
    telegram_user_id: int,
    username: Optional[str],
    name: str,
    city: str,
    phone: str,
    source: str
):
    """Отправить уведомление менеджеру о новом лиде."""
    user_link = f"tg://user?id={telegram_user_id}"
    username_text = f"@{username}" if username else "Не указан"
    
    message_text = f"""<b>📥 Новая заявка</b>

<b>Имя:</b> {name}
<b>Город:</b> {city}
<b>Телефон:</b> {phone}
<b>Username:</b> {username_text}
<b>ID:</b> <a href="{user_link}">{telegram_user_id}</a>
<b>Источник:</b> {source}
<b>Время:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}"""
    
    try:
        await bot.send_message(
            chat_id=settings.admin_chat_id,
            text=message_text,
            parse_mode="HTML"
        )
    except Exception as e:
        # Логируем ошибку, но не прерываем процесс
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error sending notification: {e}")

