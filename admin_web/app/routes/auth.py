"""Routes для авторизации."""
from fastapi import APIRouter, Depends, HTTPException, status, Response, Form, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db import get_db
from app.models import User, UserRole
from app.auth.password import hash_password, verify_password
from app.auth.session import create_session
from app.auth.dependencies import get_current_user_optional, get_current_user_required
from app.settings import settings
from app.services.audit import log_action
from app.templates import templates

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, current_user = Depends(get_current_user_optional)):
    """Страница логина."""
    if current_user:
        return RedirectResponse(url="/", status_code=303)
    return templates.TemplateResponse("login.html", {"request": request})


@router.post("/login")
async def login(
    request: Request,
    response: Response,
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    """Авторизация."""
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Неверный email или пароль"}
        )
    
    if not user.is_active:
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Пользователь деактивирован"}
        )
    
    session_id = create_session(user.id)
    response.set_cookie(key="session_id", value=session_id, httponly=True, samesite="lax")
    
    await log_action(db, user.id, "login", "user", user.id)
    
    return RedirectResponse(url="/", status_code=303)


@router.post("/logout")
async def logout(
    response: Response,
    current_user = Depends(get_current_user_required)
):
    """Выход."""
    # В реальности нужен session_id из cookie, но для упрощения
    response.delete_cookie(key="session_id")
    return RedirectResponse(url="/auth/login", status_code=303)


@router.get("/create-first-admin", response_class=HTMLResponse)
async def create_first_admin_page(
    request: Request,
    token: str,
    db: AsyncSession = Depends(get_db)
):
    """Страница создания первого админа."""
    if not settings.admin_create_token or token != settings.admin_create_token:
        raise HTTPException(status_code=403, detail="Неверный токен")
    
    # Проверяем, есть ли уже админы
    result = await db.execute(select(User).where(User.role == UserRole.ADMIN))
    if result.scalar_one_or_none():
        return templates.TemplateResponse(
            "error.html",
            {"request": request, "error": "Администраторы уже существуют"}
        )
    
    return templates.TemplateResponse("create_admin.html", {"request": request, "token": token})


@router.post("/create-first-admin")
async def create_first_admin(
    request: Request,
    response: Response,
    email: str = Form(...),
    password: str = Form(...),
    token: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    """Создание первого админа."""
    if not settings.admin_create_token or token != settings.admin_create_token:
        raise HTTPException(status_code=403, detail="Неверный токен")
    
    # Проверяем, есть ли уже админы
    result = await db.execute(select(User).where(User.role == UserRole.ADMIN))
    if result.scalar_one_or_none():
        return templates.TemplateResponse(
            "error.html",
            {"request": request, "error": "Администраторы уже существуют"}
        )
    
    # Проверяем, нет ли пользователя с таким email
    result = await db.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none():
        return templates.TemplateResponse(
            "create_admin.html",
            {"request": request, "token": token, "error": "Пользователь с таким email уже существует"}
        )
    
    # Создаем админа
    user = User(
        email=email,
        password_hash=hash_password(password),
        role=UserRole.ADMIN,
        is_active=True
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    # Авторизуем
    session_id = create_session(user.id)
    response.set_cookie(key="session_id", value=session_id, httponly=True, samesite="lax")
    
    await log_action(db, user.id, "create", "user", user.id)
    
    return RedirectResponse(url="/", status_code=303)

