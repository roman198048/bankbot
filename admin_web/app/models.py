"""Модели базы данных."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum

from app.db import Base


class UserRole(str, enum.Enum):
    """Роли пользователей."""
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"


class QAStatus(str, enum.Enum):
    """Статус Q/A."""
    DRAFT = "draft"
    PUBLISHED = "published"


class User(Base):
    """Пользователь админки."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.VIEWER)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    audit_logs = relationship("AdminAudit", back_populates="user")


class Category(Base):
    """Категория вопросов."""
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    sort_order = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    qa_items = relationship("QAItem", back_populates="category", cascade="all, delete-orphan")


class QAItem(Base):
    """Вопрос-ответ."""
    __tablename__ = "qa_items"
    
    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    source_url = Column(String(500), nullable=True)
    status = Column(SQLEnum(QAStatus), nullable=False, default=QAStatus.DRAFT, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    category = relationship("Category", back_populates="qa_items")


class KBPublication(Base):
    """Публикация базы знаний."""
    __tablename__ = "kb_publications"
    
    id = Column(Integer, primary_key=True, index=True)
    published_at = Column(DateTime, nullable=False, index=True)
    published_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    snapshot_json = Column(JSON, nullable=False)  # Снапшот всей базы знаний
    version = Column(String(50), nullable=False)  # Версия (timestamp или номер)
    
    # Relationships
    publisher = relationship("User")


class AdminAudit(Base):
    """Аудит действий."""
    __tablename__ = "admin_audit"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    action = Column(String(100), nullable=False)  # create, update, delete, publish, etc.
    entity = Column(String(50), nullable=False)  # category, qa_item, publication, etc.
    entity_id = Column(Integer, nullable=True, index=True)
    before_json = Column(JSON, nullable=True)
    after_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")


class Lead(Base):
    """Лид из телеграм-бота."""
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    city = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False, index=True)  # Нормализованный +7XXXXXXXXXX
    tg_user_id = Column(Integer, nullable=False, index=True)
    username = Column(String(255), nullable=True)
    source = Column(String(50), nullable=False, index=True)  # faq, scenario, menu, check
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

