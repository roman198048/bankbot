"""Адаптер хранилища для лидов (PostgreSQL или Google Sheets)."""
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import os
import asyncio

from app.config import settings


class StorageAdapter(ABC):
    """Базовый класс адаптера хранилища."""
    
    @abstractmethod
    async def save_lead(
        self,
        telegram_user_id: int,
        username: Optional[str],
        name: str,
        city: str,
        phone: str,
        source: str
    ) -> Dict:
        """Сохранить лид."""
        pass
    
    @abstractmethod
    async def can_submit_lead(self, telegram_user_id: int) -> tuple[bool, Optional[datetime]]:
        """Проверить, может ли пользователь подать заявку (защита от спама)."""
        pass
    
    @abstractmethod
    async def get_lead_stats(self) -> Dict:
        """Получить статистику по лидам."""
        pass


class PostgreSQLStorage(StorageAdapter):
    """Хранилище на PostgreSQL."""
    
    def __init__(self):
        from db.base import AsyncSessionLocal
        self.session_factory = AsyncSessionLocal
    
    async def save_lead(
        self,
        telegram_user_id: int,
        username: Optional[str],
        name: str,
        city: str,
        phone: str,
        source: str
    ) -> Dict:
        """Сохранить лид в PostgreSQL."""
        from db.models import Lead, LeadSubmission
        from sqlalchemy import select
        
        async with self.session_factory() as session:
            # Сохраняем лид
            lead = Lead(
                telegram_user_id=telegram_user_id,
                username=username,
                name=name,
                city=city,
                phone=phone,
                source=source
            )
            session.add(lead)
            
            # Обновляем или создаем запись о последней подаче
            result = await session.execute(
                select(LeadSubmission).where(
                    LeadSubmission.telegram_user_id == telegram_user_id
                )
            )
            submission = result.scalar_one_or_none()
            
            if submission:
                submission.last_submission_at = datetime.utcnow()
            else:
                submission = LeadSubmission(
                    telegram_user_id=telegram_user_id,
                    last_submission_at=datetime.utcnow()
                )
                session.add(submission)
            
            await session.commit()
            await session.refresh(lead)
            
            return lead.to_dict()
    
    async def can_submit_lead(self, telegram_user_id: int) -> tuple[bool, Optional[datetime]]:
        """Проверить, может ли пользователь подать заявку."""
        from db.models import LeadSubmission
        from sqlalchemy import select
        
        async with self.session_factory() as session:
            result = await session.execute(
                select(LeadSubmission).where(
                    LeadSubmission.telegram_user_id == telegram_user_id
                )
            )
            submission = result.scalar_one_or_none()
            
            if not submission:
                return True, None
            
            time_diff = datetime.utcnow() - submission.last_submission_at
            if time_diff < timedelta(hours=24):
                return False, submission.last_submission_at
            
            return True, submission.last_submission_at
    
    async def get_lead_stats(self) -> Dict:
        """Получить статистику по лидам."""
        from db.models import Lead
        from sqlalchemy import func, select
        
        async with self.session_factory() as session:
            result = await session.execute(select(func.count(Lead.id)))
            total = result.scalar() or 0
            
            return {"total": total}


class GoogleSheetsStorage(StorageAdapter):
    """Хранилище на Google Sheets."""
    
    def __init__(self):
        import gspread
        from google.oauth2.service_account import Credentials
        
        if not settings.google_sheets_credentials_json or not os.path.exists(settings.google_sheets_credentials_json):
            raise ValueError("Google Sheets credentials file not found")
        
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]
        
        creds = Credentials.from_service_account_file(
            settings.google_sheets_credentials_json,
            scopes=scopes
        )
        
        self.client = gspread.authorize(creds)
        self.sheet = self.client.open_by_key(settings.google_sheet_id)
        self._init_sheets()
    
    def _init_sheets(self):
        """Инициализация листов."""
        try:
            self.leads_sheet = self.sheet.worksheet("Leads")
        except:
            self.leads_sheet = self.sheet.add_worksheet(title="Leads", rows=1000, cols=10)
            self.leads_sheet.append_row([
                "ID", "Telegram User ID", "Username", "Name", "City", 
                "Phone", "Source", "Created At", "Notified"
            ])
        
        try:
            self.submissions_sheet = self.sheet.worksheet("Submissions")
        except:
            self.submissions_sheet = self.sheet.add_worksheet(title="Submissions", rows=1000, cols=3)
            self.submissions_sheet.append_row(["Telegram User ID", "Last Submission At"])
    
    async def save_lead(
        self,
        telegram_user_id: int,
        username: Optional[str],
        name: str,
        city: str,
        phone: str,
        source: str
    ) -> Dict:
        """Сохранить лид в Google Sheets."""
        def _save():
            now = datetime.utcnow().isoformat()
            leads_values = self.leads_sheet.get_all_values()
            lead_id = len(leads_values)  # Простой счетчик
            
            self.leads_sheet.append_row([
                lead_id,
                telegram_user_id,
                username or "",
                name,
                city,
                phone,
                source,
                now,
                0
            ])
            
            # Обновляем время последней подачи
            submissions = self.submissions_sheet.get_all_values()
            user_row = None
            for i, row in enumerate(submissions[1:], start=2):
                if row and str(row[0]) == str(telegram_user_id):
                    user_row = i
                    break
            
            if user_row:
                self.submissions_sheet.update(f"B{user_row}", now)
            else:
                self.submissions_sheet.append_row([telegram_user_id, now])
            
            return {
                "id": lead_id,
                "telegram_user_id": telegram_user_id,
                "username": username,
                "name": name,
                "city": city,
                "phone": phone,
                "source": source,
                "created_at": now,
            }
        
        # Выполняем синхронный код в отдельном потоке
        return await asyncio.to_thread(_save)
    
    async def can_submit_lead(self, telegram_user_id: int) -> tuple[bool, Optional[datetime]]:
        """Проверить, может ли пользователь подать заявку."""
        def _check():
            submissions = self.submissions_sheet.get_all_values()
            
            for row in submissions[1:]:
                if row and str(row[0]) == str(telegram_user_id):
                    try:
                        last_submission = datetime.fromisoformat(row[1])
                        time_diff = datetime.utcnow() - last_submission
                        if time_diff < timedelta(hours=24):
                            return False, last_submission
                        return True, last_submission
                    except:
                        return True, None
            
            return True, None
        
        return await asyncio.to_thread(_check)
    
    async def get_lead_stats(self) -> Dict:
        """Получить статистику по лидам."""
        def _get_stats():
            leads = self.leads_sheet.get_all_values()
            total = len(leads) - 1  # Минус заголовок
            return {"total": max(0, total)}
        
        return await asyncio.to_thread(_get_stats)


def get_storage() -> StorageAdapter:
    """Получить адаптер хранилища в зависимости от настроек."""
    if settings.storage.lower() == "postgres":
        if not settings.database_url:
            raise ValueError("DATABASE_URL not set for PostgreSQL storage")
        return PostgreSQLStorage()
    elif settings.storage.lower() == "sheets":
        if not settings.google_sheets_credentials_json or not settings.google_sheet_id:
            raise ValueError("Google Sheets credentials not configured")
        return GoogleSheetsStorage()
    else:
        raise ValueError(f"Unknown storage type: {settings.storage}")

