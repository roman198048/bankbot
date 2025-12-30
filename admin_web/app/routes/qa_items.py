"""Routes для Q/A."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi import Request
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, delete
from sqlalchemy.orm import selectinload

from app.db import get_db
from app.models import QAItem, Category, QAStatus
from app.schemas import QAItemCreate, QAItemUpdate, QAItemResponse
from app.auth.dependencies import get_current_user_required, require_editor
from app.services.audit import log_action
from app.templates import templates

router = APIRouter(prefix="/qa", tags=["qa"])


@router.get("", response_class=HTMLResponse)
async def list_qa_items(
    request: Request,
    category_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    status_filter: Optional[QAStatus] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user_required)
):
    """Список Q/A с фильтрами."""
    query = select(QAItem).options(selectinload(QAItem.category))
    
    if category_id:
        query = query.where(QAItem.category_id == category_id)
    
    if status_filter:
        query = query.where(QAItem.status == status_filter)
    
    if search:
        search_lower = search.lower()
        query = query.where(
            or_(
                QAItem.question.ilike(f"%{search_lower}%"),
                QAItem.answer.ilike(f"%{search_lower}%")
            )
        )
    
    # Пагинация
    offset = (page - 1) * page_size
    query = query.order_by(QAItem.category_id, QAItem.id).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    qa_items = result.scalars().all()
    
    # Получаем категории для фильтра
    categories_result = await db.execute(select(Category).order_by(Category.sort_order))
    categories = categories_result.scalars().all()
    
    # Подсчет всего
    count_query = select(QAItem)
    if category_id:
        count_query = count_query.where(QAItem.category_id == category_id)
    if status_filter:
        count_query = count_query.where(QAItem.status == status_filter)
    if search:
        search_lower = search.lower()
        count_query = count_query.where(
            or_(
                QAItem.question.ilike(f"%{search_lower}%"),
                QAItem.answer.ilike(f"%{search_lower}%")
            )
        )
    count_result = await db.execute(select(func.count()).select_from(count_query))
    total = count_result.scalar()
    
    return templates.TemplateResponse(
        "qa_list.html",
        {
            "request": request,
            "qa_items": qa_items,
            "categories": categories,
            "user": current_user,
            "category_id": category_id,
            "search": search,
            "status_filter": status_filter,
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    )


@router.get("/{qa_id}", response_model=QAItemResponse)
async def get_qa_item(
    qa_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user_required)
):
    """Получить Q/A."""
    result = await db.execute(
        select(QAItem).options(selectinload(QAItem.category)).where(QAItem.id == qa_id)
    )
    qa_item = result.scalar_one_or_none()
    
    if not qa_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Q/A не найден"
        )
    
    return qa_item


@router.post("", response_model=QAItemResponse)
async def create_qa_item(
    qa_item: QAItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_editor)
):
    """Создать Q/A."""
    # Проверяем существование категории
    result = await db.execute(select(Category).where(Category.id == qa_item.category_id))
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Категория не найдена"
        )
    
    new_qa_item = QAItem(**qa_item.model_dump())
    db.add(new_qa_item)
    await db.commit()
    await db.refresh(new_qa_item)
    
    await log_action(
        db, current_user.id, "create", "qa_item", new_qa_item.id,
        after_json={
            "question": new_qa_item.question,
            "category_id": new_qa_item.category_id,
            "status": new_qa_item.status.value
        }
    )
    
    return new_qa_item


@router.put("/{qa_id}", response_model=QAItemResponse)
async def update_qa_item(
    qa_id: int,
    qa_item: QAItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_editor)
):
    """Обновить Q/A."""
    result = await db.execute(select(QAItem).where(QAItem.id == qa_id))
    db_qa_item = result.scalar_one_or_none()
    
    if not db_qa_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Q/A не найден"
        )
    
    before_json = {
        "question": db_qa_item.question,
        "answer": db_qa_item.answer,
        "category_id": db_qa_item.category_id,
        "status": db_qa_item.status.value
    }
    
    update_data = qa_item.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_qa_item, field, value)
    
    await db.commit()
    await db.refresh(db_qa_item)
    
    after_json = {
        "question": db_qa_item.question,
        "answer": db_qa_item.answer,
        "category_id": db_qa_item.category_id,
        "status": db_qa_item.status.value
    }
    
    await log_action(
        db, current_user.id, "update", "qa_item", qa_id,
        before_json=before_json, after_json=after_json
    )
    
    return db_qa_item


@router.delete("/{qa_id}")
async def delete_qa_item(
    qa_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_editor)
):
    """Удалить Q/A."""
    result = await db.execute(select(QAItem).where(QAItem.id == qa_id))
    db_qa_item = result.scalar_one_or_none()
    
    if not db_qa_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Q/A не найден"
        )
    
    before_json = {
        "question": db_qa_item.question,
        "category_id": db_qa_item.category_id
    }
    
    await db.execute(delete(QAItem).where(QAItem.id == qa_id))
    await db.commit()
    
    await log_action(
        db, current_user.id, "delete", "qa_item", qa_id,
        before_json=before_json
    )
    
    return {"ok": True}

