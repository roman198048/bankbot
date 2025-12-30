"""Pydantic схемы."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr

from app.models import UserRole, QAStatus


# Auth
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: UserRole
    token: Optional[str] = None  # Для создания первого админа


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Category
class CategoryCreate(BaseModel):
    name: str
    sort_order: int = 0


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    sort_order: Optional[int] = None


class CategoryResponse(BaseModel):
    id: int
    name: str
    sort_order: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# QA Item
class QAItemCreate(BaseModel):
    category_id: int
    question: str
    answer: str
    source_url: Optional[str] = None
    status: QAStatus = QAStatus.DRAFT


class QAItemUpdate(BaseModel):
    category_id: Optional[int] = None
    question: Optional[str] = None
    answer: Optional[str] = None
    source_url: Optional[str] = None
    status: Optional[QAStatus] = None


class QAItemResponse(BaseModel):
    id: int
    category_id: int
    question: str
    answer: str
    source_url: Optional[str]
    status: QAStatus
    created_at: datetime
    updated_at: datetime
    category: Optional[CategoryResponse] = None
    
    class Config:
        from_attributes = True


# KB Publication
class KBPublicationResponse(BaseModel):
    id: int
    published_at: datetime
    published_by: int
    version: str
    
    class Config:
        from_attributes = True


# KB API Response
class KBQuestionResponse(BaseModel):
    id: int
    question: str
    answer: str


class KBCategoryResponse(BaseModel):
    id: int
    name: str
    order: int
    items: List[KBQuestionResponse]


class KBPublishedResponse(BaseModel):
    version: str
    published_at: datetime
    categories: List[KBCategoryResponse]


# Lead
class LeadCreate(BaseModel):
    name: str
    city: str
    phone: str
    tg_user_id: int
    username: Optional[str] = None
    source: str


class LeadResponse(BaseModel):
    id: int
    name: str
    city: str
    phone: str
    tg_user_id: int
    username: Optional[str]
    source: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# Audit
class AuditResponse(BaseModel):
    id: int
    user_id: int
    action: str
    entity: str
    entity_id: Optional[int]
    before_json: Optional[dict]
    after_json: Optional[dict]
    created_at: datetime
    user: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True

