"""Routes для лидов."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from fastapi import Request
from fastapi.responses import HTMLResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from datetime import datetime, timedelta
import csv
from io import StringIO

from app.db import get_db
from app.models import Lead
from app.auth.dependencies import get_current_user_required
from app.templates import templates

router = APIRouter(prefix="/leads", tags=["leads"])


@router.get("", response_class=HTMLResponse)
async def list_leads(
    request: Request,
    city: Optional[str] = Query(None),
    source: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user_required)
):
    """Список лидов."""
    query = select(Lead)
    conditions = []
    
    if city:
        conditions.append(Lead.city.ilike(f"%{city}%"))
    if source:
        conditions.append(Lead.source == source)
    if date_from:
        try:
            date_from_dt = datetime.fromisoformat(date_from)
            conditions.append(Lead.created_at >= date_from_dt)
        except:
            pass
    if date_to:
        try:
            date_to_dt = datetime.fromisoformat(date_to)
            conditions.append(Lead.created_at <= date_to_dt)
        except:
            pass
    
    if conditions:
        query = query.where(and_(*conditions))
    
    # Пагинация
    offset = (page - 1) * page_size
    query = query.order_by(Lead.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    leads = result.scalars().all()
    
    count_query = select(func.count()).select_from(Lead)
    if conditions:
        count_query = count_query.where(and_(*conditions))
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    return templates.TemplateResponse(
        "leads_list.html",
        {
            "request": request,
            "leads": leads,
            "user": current_user,
            "city": city,
            "source": source,
            "date_from": date_from,
            "date_to": date_to,
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    )


@router.get("/export")
async def export_leads_csv(
    city: Optional[str] = Query(None),
    source: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user_required)
):
    """Экспорт лидов в CSV."""
    query = select(Lead)
    conditions = []
    
    if city:
        conditions.append(Lead.city.ilike(f"%{city}%"))
    if source:
        conditions.append(Lead.source == source)
    if date_from:
        try:
            date_from_dt = datetime.fromisoformat(date_from)
            conditions.append(Lead.created_at >= date_from_dt)
        except:
            pass
    if date_to:
        try:
            date_to_dt = datetime.fromisoformat(date_to)
            conditions.append(Lead.created_at <= date_to_dt)
        except:
            pass
    
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.order_by(Lead.created_at.desc())
    
    result = await db.execute(query)
    leads = result.scalars().all()
    
    # Создаем CSV
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Имя", "Город", "Телефон", "Telegram ID", "Username", "Источник", "Дата создания"])
    
    for lead in leads:
        writer.writerow([
            lead.id,
            lead.name,
            lead.city,
            lead.phone,
            lead.tg_user_id,
            lead.username or "",
            lead.source,
            lead.created_at.isoformat()
        ])
    
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=leads.csv"}
    )

