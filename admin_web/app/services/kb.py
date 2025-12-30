"""Сервис базы знаний."""
from datetime import datetime
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import json

from app.models import Category, QAItem, KBPublication, QAStatus
from app.schemas import KBPublishedResponse, KBCategoryResponse, KBQuestionResponse


async def get_published_kb(db: AsyncSession) -> KBPublishedResponse:
    """Получить опубликованную базу знаний."""
    # Получаем последнюю публикацию
    result = await db.execute(
        select(KBPublication).order_by(KBPublication.published_at.desc()).limit(1)
    )
    publication = result.scalar_one_or_none()
    
    if publication:
        # Используем снапшот
        snapshot = publication.snapshot_json
        return KBPublishedResponse(
            version=publication.version,
            published_at=publication.published_at,
            categories=[
                KBCategoryResponse(
                    id=cat["id"],
                    name=cat["name"],
                    order=cat["order"],
                    items=[
                        KBQuestionResponse(
                            id=item["id"],
                            question=item["question"],
                            answer=item["answer"]
                        )
                        for item in cat["items"]
                    ]
                )
                for cat in snapshot["categories"]
            ]
        )
    
    # Если публикаций нет, возвращаем пустую базу
    return KBPublishedResponse(
        version="0",
        published_at=datetime.utcnow(),
        categories=[]
    )


async def create_publication_snapshot(db: AsyncSession, published_by: int) -> KBPublication:
    """Создать снапшот опубликованной базы знаний."""
    # Получаем все опубликованные категории и вопросы
    categories_result = await db.execute(
        select(Category).order_by(Category.sort_order, Category.id)
    )
    categories = categories_result.scalars().all()
    
    snapshot_categories = []
    for category in categories:
        qa_result = await db.execute(
            select(QAItem).where(
                QAItem.category_id == category.id,
                QAItem.status == QAStatus.PUBLISHED
            ).order_by(QAItem.id)
        )
        qa_items = qa_result.scalars().all()
        
        snapshot_categories.append({
            "id": category.id,
            "name": category.name,
            "order": category.sort_order,
            "items": [
                {
                    "id": item.id,
                    "question": item.question,
                    "answer": item.answer
                }
                for item in qa_items
            ]
        })
    
    snapshot = {
        "categories": snapshot_categories
    }
    
    version = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    
    publication = KBPublication(
        published_at=datetime.utcnow(),
        published_by=published_by,
        snapshot_json=snapshot,
        version=version
    )
    
    db.add(publication)
    await db.commit()
    await db.refresh(publication)
    
    return publication


async def search_kb(db: AsyncSession, query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Поиск по опубликованной базе знаний."""
    query_lower = query.lower()
    
    # Получаем опубликованные вопросы
    result = await db.execute(
        select(QAItem, Category).join(Category).where(
            QAItem.status == QAStatus.PUBLISHED
        )
    )
    items = result.all()
    
    results = []
    for qa_item, category in items:
        question_lower = qa_item.question.lower()
        answer_lower = qa_item.answer.lower()
        
        # Простой поиск по вхождению
        if query_lower in question_lower or query_lower in answer_lower:
            results.append({
                "id": qa_item.id,
                "question": qa_item.question,
                "answer": qa_item.answer[:200] + "..." if len(qa_item.answer) > 200 else qa_item.answer,
                "category": category.name
            })
    
    return results[:limit]

