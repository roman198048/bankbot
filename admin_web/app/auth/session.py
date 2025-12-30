"""Управление сессиями."""
import hashlib
import hmac
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import User
from app.settings import settings

# Простое хранилище сессий в памяти (в продакшене лучше Redis)
_sessions: dict[str, dict] = {}


def create_session(user_id: int) -> str:
    """Создать сессию."""
    session_id = hmac.new(
        settings.session_secret.encode(),
        f"{user_id}{datetime.utcnow().isoformat()}".encode(),
        hashlib.sha256
    ).hexdigest()
    
    _sessions[session_id] = {
        "user_id": user_id,
        "created_at": datetime.utcnow(),
        "expires_at": datetime.utcnow() + timedelta(hours=24)
    }
    
    return session_id


def delete_session(session_id: str):
    """Удалить сессию."""
    _sessions.pop(session_id, None)


async def get_current_user(session_id: str, db: AsyncSession) -> Optional[User]:
    """Получить пользователя по сессии."""
    session_data = _sessions.get(session_id)
    if not session_data:
        return None
    
    # Проверка истечения
    if datetime.utcnow() > session_data["expires_at"]:
        delete_session(session_id)
        return None
    
    # Продление сессии
    session_data["expires_at"] = datetime.utcnow() + timedelta(hours=24)
    
    # Получение пользователя
    result = await db.execute(select(User).where(User.id == session_data["user_id"]))
    user = result.scalar_one_or_none()
    
    if not user or not user.is_active:
        delete_session(session_id)
        return None
    
    return user

