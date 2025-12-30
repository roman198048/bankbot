"""Сервис аудита."""
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.models import AdminAudit, User
from app.schemas import AuditResponse


async def log_action(
    db: AsyncSession,
    user_id: int,
    action: str,
    entity: str,
    entity_id: Optional[int] = None,
    before_json: Optional[Dict[str, Any]] = None,
    after_json: Optional[Dict[str, Any]] = None
):
    """Логировать действие."""
    audit = AdminAudit(
        user_id=user_id,
        action=action,
        entity=entity,
        entity_id=entity_id,
        before_json=before_json,
        after_json=after_json
    )
    db.add(audit)
    await db.commit()


async def get_audit_logs(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    entity: Optional[str] = None,
    user_id: Optional[int] = None
) -> list[AuditResponse]:
    """Получить логи аудита."""
    query = select(AdminAudit).order_by(AdminAudit.created_at.desc())
    
    if entity:
        query = query.where(AdminAudit.entity == entity)
    if user_id:
        query = query.where(AdminAudit.user_id == user_id)
    
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    logs = result.scalars().all()
    
    return [AuditResponse.model_validate(log) for log in logs]

