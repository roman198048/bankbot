"""Основной файл приложения."""
from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.settings import settings
from app.db import engine, Base
from app.auth.dependencies import get_current_user_optional
from app.routes import auth, categories, qa_items, publications, leads, api
from app.templates import templates

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan события."""
    # Startup
    logger.info("Starting admin web application...")
    async with engine.begin() as conn:
        # Создаем таблицы если их нет (в продакшене лучше использовать миграции)
        # await conn.run_sync(Base.metadata.create_all)
        pass
    yield
    # Shutdown
    logger.info("Shutting down admin web application...")


app = FastAPI(
    title="Bankbot Admin Web",
    description="Веб-админка для управления базой знаний телеграм-бота",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files (если нужно)
# app.mount("/static", StaticFiles(directory="static"), name="static")

# Routes
app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(qa_items.router)
app.include_router(publications.router)
app.include_router(leads.router)
app.include_router(api.router)


@app.get("/", response_class=HTMLResponse)
async def root(request: Request, current_user = Depends(get_current_user_optional)):
    """Главная страница."""
    if not current_user:
        return RedirectResponse(url="/auth/login", status_code=303)
    
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "user": current_user}
    )


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}

