"""Зависимости для авторизации."""
from typing import Optional
from fastapi import Depends, HTTPException, status, Cookie
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db import get_db
from app.models import User, UserRole
from app.auth.session import get_current_user

security = HTTPBearer()


async def get_current_user_optional(
    session_id: Optional[str] = Cookie(None),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """Получить текущего пользователя (опционально)."""
    if not session_id:
        return None
    return await get_current_user(session_id, db)


async def get_current_user_required(
    current_user: Optional[User] = Depends(get_current_user_optional)
) -> User:
    """Получить текущего пользователя (обязательно)."""
    if not current_user or not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Необходима авторизация"
        )
    return current_user


async def require_role(role: UserRole):
    """Декоратор для проверки роли."""
    async def role_checker(user: User = Depends(get_current_user_required)) -> User:
        role_hierarchy = {
            UserRole.VIEWER: [UserRole.VIEWER, UserRole.EDITOR, UserRole.ADMIN],
            UserRole.EDITOR: [UserRole.EDITOR, UserRole.ADMIN],
            UserRole.ADMIN: [UserRole.ADMIN]
        }
        if user.role not in role_hierarchy.get(role, []):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Требуется роль: {role.value}"
            )
        return user
    return role_checker


async def require_admin(user: User = Depends(get_current_user_required)) -> User:
    """Требовать роль администратора."""
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Требуется роль администратора"
        )
    return user


async def require_editor(user: User = Depends(get_current_user_required)) -> User:
    """Требовать роль редактора или выше."""
    if user.role not in [UserRole.EDITOR, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Требуется роль редактора"
        )
    return user


async def get_bot_api_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """Проверить токен API для бота."""
    from app.settings import settings
    if credentials.credentials != settings.bot_api_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный API токен"
        )
    return credentials.credentials

