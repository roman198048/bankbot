"""Модели базы данных."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, BigInteger, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Lead(Base):
    """Модель лида."""
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_user_id = Column(BigInteger, nullable=False, index=True)
    username = Column(String(255), nullable=True)
    name = Column(String(255), nullable=False)
    city = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    source = Column(String(50), nullable=False)  # faq, scenario, menu, check
    created_at = Column(DateTime, default=datetime.utcnow)
    notified = Column(Integer, default=0)  # 0 - не уведомлен, 1 - уведомлен
    
    def to_dict(self):
        """Преобразование в словарь."""
        return {
            "id": self.id,
            "telegram_user_id": self.telegram_user_id,
            "username": self.username,
            "name": self.name,
            "city": self.city,
            "phone": self.phone,
            "source": self.source,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class LeadSubmission(Base):
    """Модель для отслеживания времени последней подачи заявки."""
    __tablename__ = "lead_submissions"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_user_id = Column(BigInteger, unique=True, nullable=False, index=True)
    last_submission_at = Column(DateTime, nullable=False)
    
    def to_dict(self):
        """Преобразование в словарь."""
        return {
            "id": self.id,
            "telegram_user_id": self.telegram_user_id,
            "last_submission_at": self.last_submission_at.isoformat() if self.last_submission_at else None,
        }

