# Admin Web - Веб-админка для управления базой знаний

Веб-интерфейс для управления базой знаний телеграм-бота Федерального центра банкротств.

## Возможности

- ✅ CRUD категорий и Q/A
- ✅ Версионирование и публикация (draft/published)
- ✅ История публикаций с возможностью отката
- ✅ Управление лидами из телеграм-бота
- ✅ Аудит действий пользователей
- ✅ Роли: admin, editor, viewer
- ✅ API для телеграм-бота

## Быстрый старт

### 1. Установка зависимостей

```bash
cd admin_web
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# или venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. Настройка .env

```bash
cp .env.example .env
# Отредактируйте .env
```

Обязательные переменные:
- `DATABASE_URL` - URL базы данных PostgreSQL
- `SESSION_SECRET` - Секретный ключ для сессий (минимум 32 символа)
- `ADMIN_CREATE_TOKEN` - Токен для создания первого админа
- `BOT_API_TOKEN` - Токен для API бота

### 3. Инициализация БД

```bash
# Создайте базу данных
createdb bankbot_admin

# Примените миграции
alembic upgrade head
```

### 4. Создание первого администратора

Откройте в браузере:
```
http://localhost:8000/auth/create-first-admin?token=YOUR_ADMIN_CREATE_TOKEN
```

Заполните форму и создайте первого администратора.

### 5. Запуск

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Откройте http://localhost:8000

## Docker

```bash
docker-compose up -d
```

## Структура проекта

```
admin_web/
├── app/
│   ├── main.py              # Основной файл приложения
│   ├── settings.py          # Настройки
│   ├── db.py                # Настройка БД
│   ├── models.py            # SQLAlchemy модели
│   ├── schemas.py           # Pydantic схемы
│   ├── auth/                # Авторизация
│   ├── routes/              # API routes
│   ├── services/            # Бизнес-логика
│   ├── templates/           # Jinja2 шаблоны
│   └── utils/               # Утилиты
├── alembic/                 # Миграции
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## API для бота

### GET /api/kb/published

Получить опубликованную базу знаний.

**Заголовки:**
```
Authorization: Bearer <BOT_API_TOKEN>
```

**Ответ:**
```json
{
  "version": "20250101120000",
  "published_at": "2025-01-01T12:00:00",
  "categories": [
    {
      "id": 1,
      "name": "Категория",
      "order": 0,
      "items": [
        {
          "id": 1,
          "question": "Вопрос?",
          "answer": "Ответ."
        }
      ]
    }
  ]
}
```

### POST /api/leads

Создать лид.

**Заголовки:**
```
Authorization: Bearer <BOT_API_TOKEN>
```

**Тело:**
```json
{
  "name": "Имя",
  "city": "Город",
  "phone": "+79161234567",
  "tg_user_id": 123456789,
  "username": "username",
  "source": "menu"
}
```

## Роли

- **admin** - полный доступ (пользователи, публикации, удаление)
- **editor** - редактирование контента, публикация
- **viewer** - только просмотр

## Миграции

```bash
# Создать миграцию
alembic revision --autogenerate -m "Описание"

# Применить миграции
alembic upgrade head

# Откатить миграцию
alembic downgrade -1
```

## Systemd (без Docker)

Создайте `/etc/systemd/system/admin-web.service`:

```ini
[Unit]
Description=Bankbot Admin Web
After=network.target postgresql.service

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/admin_web
Environment="PATH=/path/to/admin_web/venv/bin"
ExecStart=/path/to/admin_web/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

Запуск:
```bash
sudo systemctl enable admin-web
sudo systemctl start admin-web
```

## Health Check

```bash
curl http://localhost:8000/health
```

## Безопасность

- Измените `SESSION_SECRET` и `BOT_API_TOKEN` в продакшене
- Используйте HTTPS в продакшене
- Отключите `ADMIN_CREATE_TOKEN` после создания первого админа
- Настройте правильные CORS origins

