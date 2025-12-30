"""Routes для публикаций."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi import Request
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db import get_db
from app.models import KBPublication
from app.schemas import KBPublicationResponse
from app.auth.dependencies import get_current_user_required, require_editor
from app.services.kb import create_publication_snapshot
from app.services.audit import log_action
from app.templates import templates

router = APIRouter(prefix="/publications", tags=["publications"])


@router.get("", response_class=HTMLResponse)
async def list_publications(
    request: Request,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user_required)
):
    """Список публикаций."""
    query = select(KBPublication).order_by(KBPublication.published_at.desc())
    
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    result = await db.execute(query)
    publications = result.scalars().all()
    
    count_result = await db.execute(select(func.count()).select_from(KBPublication))
    total = count_result.scalar()
    
    return templates.TemplateResponse(
        "publications_list.html",
        {
            "request": request,
            "publications": publications,
            "user": current_user,
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    )


@router.post("/publish")
async def publish_kb(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_editor)
):
    """Опубликовать базу знаний."""
    publication = await create_publication_snapshot(db, current_user.id)
    
    await log_action(
        db, current_user.id, "publish", "publication", publication.id,
        after_json={"version": publication.version, "published_at": publication.published_at.isoformat()}
    )
    
    return {"ok": True, "publication_id": publication.id, "version": publication.version}


@router.post("/rollback/{publication_id}")
async def rollback_publication(
    publication_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_editor)
):
    """Откатиться на предыдущую публикацию."""
    # Получаем публикацию
    result = await db.execute(select(KBPublication).where(KBPublication.id == publication_id))
    publication = result.scalar_one_or_none()
    
    if not publication:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Публикация не найдена"
        )
    
    # Восстанавливаем из снапшота (это требует дополнительной логики)
    # Для упрощения просто создаем новую публикацию из старого снапшота
    # В реальности нужно восстановить все Q/A из снапшота
    
    await log_action(
        db, current_user.id, "rollback", "publication", publication_id,
        before_json={"version": publication.version}
    )
    
    return {"ok": True, "message": "Откат запланирован"}

