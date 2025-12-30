"""Routes для категорий."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete

from app.db import get_db
from app.models import Category
from app.schemas import CategoryCreate, CategoryUpdate, CategoryResponse
from app.auth.dependencies import get_current_user_required, require_editor
from app.services.audit import log_action
from app.templates import templates

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_class=HTMLResponse)
async def list_categories(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user_required)
):
    """Список категорий."""
    result = await db.execute(
        select(Category).order_by(Category.sort_order, Category.id)
    )
    categories = result.scalars().all()
    
    return templates.TemplateResponse(
        "categories_list.html",
        {"request": request, "categories": categories, "user": current_user}
    )


@router.post("", response_model=CategoryResponse)
async def create_category(
    name: str,
    sort_order: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_editor)
):
    """Создать категорию."""
    # Проверяем уникальность имени
    result = await db.execute(select(Category).where(Category.name == category.name))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Категория с таким именем уже существует"
        )
    
    new_category = Category(name=name, sort_order=sort_order)
    db.add(new_category)
    await db.commit()
    await db.refresh(new_category)
    
    await log_action(
        db, current_user.id, "create", "category", new_category.id,
        after_json={"name": new_category.name, "sort_order": new_category.sort_order}
    )
    
    return RedirectResponse(url="/categories", status_code=303)


@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int,
    category: CategoryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_editor)
):
    """Обновить категорию."""
    result = await db.execute(select(Category).where(Category.id == category_id))
    db_category = result.scalar_one_or_none()
    
    if not db_category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена"
        )
    
    before_json = {"name": db_category.name, "sort_order": db_category.sort_order}
    
    update_data = category.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_category, field, value)
    
    await db.commit()
    await db.refresh(db_category)
    
    after_json = {"name": db_category.name, "sort_order": db_category.sort_order}
    
    await log_action(
        db, current_user.id, "update", "category", category_id,
        before_json=before_json, after_json=after_json
    )
    
    return db_category


@router.delete("/{category_id}")
async def delete_category(
    category_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_editor)
):
    """Удалить категорию."""
    result = await db.execute(select(Category).where(Category.id == category_id))
    db_category = result.scalar_one_or_none()
    
    if not db_category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена"
        )
    
    before_json = {"name": db_category.name, "sort_order": db_category.sort_order}
    
    await db.execute(delete(Category).where(Category.id == category_id))
    await db.commit()
    
    await log_action(
        db, current_user.id, "delete", "category", category_id,
        before_json=before_json
    )
    
    return {"ok": True}

