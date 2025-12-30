"""API для телеграм-бота."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.db import get_db
from app.auth.dependencies import get_bot_api_token
from app.models import Lead
from app.schemas import LeadCreate, KBPublishedResponse
from app.services.kb import get_published_kb, search_kb
from app.utils.validators import validate_phone

router = APIRouter(prefix="/api", tags=["api"])


@router.get("/kb/published", response_model=KBPublishedResponse)
async def get_published_knowledge_base(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_bot_api_token)
):
    """Получить опубликованную базу знаний."""
    return await get_published_kb(db)


@router.get("/kb/search")
async def search_knowledge_base(
    q: str,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_bot_api_token)
):
    """Поиск по базе знаний."""
    if len(q) < 2:
        return {"results": []}
    
    results = await search_kb(db, q, limit=10)
    return {"results": results}


@router.post("/leads")
async def create_lead(
    lead: LeadCreate,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_bot_api_token)
):
    """Создать лид."""
    # Валидация и нормализация телефона
    is_valid, normalized_phone = validate_phone(lead.phone)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Неверный формат телефона"
        )
    
    # Создаем лид
    lead_obj = Lead(
        name=lead.name,
        city=lead.city,
        phone=normalized_phone,
        tg_user_id=lead.tg_user_id,
        username=lead.username,
        source=lead.source
    )
    db.add(lead_obj)
    await db.commit()
    await db.refresh(lead_obj)
    
    return {"ok": True, "id": lead_obj.id}


@router.post("/kb/reload-cache")
async def reload_cache(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_bot_api_token)
):
    """Принудительно перезагрузить кеш (для бота)."""
    # В реальности здесь может быть логика инвалидации кеша
    # Для простоты просто возвращаем успех
    return {"ok": True, "message": "Cache reload requested"}

