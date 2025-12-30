# Пошаговая инструкция по развертыванию на сервере

> **📌 Для быстрого развертывания MVP на конкретном сервере см. [DEPLOYMENT_MVP.md](DEPLOYMENT_MVP.md)**

## Подготовка

### Требования
- Ubuntu 20.04+ или Debian 11+
- Доступ root/sudo
- Домен (опционально, для веб-админки)
- Telegram Bot Token от @BotFather
- Минимум 1GB RAM, 10GB диск

---

## Шаг 1: Подготовка сервера

### 1.1. Обновление системы

```bash
sudo apt update
sudo apt upgrade -y
```

### 1.2. Установка базовых пакетов

```bash
sudo apt install -y \
    python3.11 \
    python3.11-venv \
    python3-pip \
    postgresql \
    postgresql-contrib \
    git \
    nginx \
    supervisor \
    certbot \
    python3-certbot-nginx \
    build-essential \
    libpq-dev
```

### 1.3. Настройка PostgreSQL

```bash
# Переключиться на пользователя postgres
sudo -u postgres psql

# В psql выполнить:
CREATE DATABASE bankbot_db;
CREATE USER bankbot_user WITH PASSWORD 'ваш_безопасный_пароль';
GRANT ALL PRIVILEGES ON DATABASE bankbot_db TO bankbot_user;
\q

# Настройка PostgreSQL для подключений
sudo nano /etc/postgresql/*/main/postgresql.conf
# Найти и изменить:
# listen_addresses = 'localhost'

sudo nano /etc/postgresql/*/main/pg_hba.conf
# Добавить в конец:
# host    bankbot_db    bankbot_user    127.0.0.1/32    md5

# Перезапустить PostgreSQL
sudo systemctl restart postgresql
```

---

## Шаг 2: Установка проекта

### 2.1. Создание пользователя для приложения

```bash
sudo useradd -m -s /bin/bash bankbot
sudo su - bankbot
```

### 2.2. Клонирование/загрузка проекта

```bash
# Вариант A: Если проект в Git
git clone <ваш_repo_url> /home/bankbot/Bankbot
cd /home/bankbot/Bankbot

# Вариант B: Если загружаете архивом
# Загрузите архив на сервер, затем:
# unzip Bankbot.zip -d /home/bankbot/
# cd /home/bankbot/Bankbot
```

### 2.3. Настройка окружения для бота

```bash
cd /home/bankbot/Bankbot

# Создание виртуального окружения
python3.11 -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install --upgrade pip
pip install -r requirements.txt
```

### 2.4. Настройка .env для бота

```bash
cp env.example .env
nano .env
```

**Содержимое .env:**
```env
# Telegram Bot
BOT_TOKEN=ваш_токен_от_BotFather
ADMIN_CHAT_ID=ваш_telegram_id

# Storage configuration
STORAGE=postgres

# PostgreSQL
DATABASE_URL=postgresql+asyncpg://bankbot_user:ваш_безопасный_пароль@localhost:5432/bankbot_db

# Google Sheets (если не используете)
# GOOGLE_SHEETS_CREDENTIALS_JSON=
# GOOGLE_SHEET_ID=
```

**Как узнать ADMIN_CHAT_ID:**
1. Напишите боту @userinfobot в Telegram
2. Скопируйте ваш ID

### 2.5. Инициализация БД для бота

```bash
# Создание таблиц
python scripts/init_db.py

# Или вручную (если используется миграции)
# alembic upgrade head
```

---

## Шаг 3: Установка веб-админки

### 3.1. Настройка окружения для админки

```bash
cd /home/bankbot/Bankbot/admin_web

# Создание виртуального окружения (или используем общее)
python3.11 -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install --upgrade pip
pip install -r requirements.txt
```

### 3.2. Настройка .env для админки

```bash
cp .env.example .env
nano .env
```

**Содержимое .env:**
```env
# Database
DATABASE_URL=postgresql+asyncpg://bankbot_user:ваш_безопасный_пароль@localhost:5432/bankbot_admin

# Admin Web
ADMIN_BASE_URL=https://admin.ваш-домен.ru
SESSION_SECRET=сгенерируйте_случайную_строку_минимум_32_символа
ADMIN_CREATE_TOKEN=сгенерируйте_случайный_токен

# Bot API
BOT_API_TOKEN=сгенерируйте_случайный_токен_для_API

# CORS
CORS_ORIGINS=https://admin.ваш-домен.ru

# Environment
ENVIRONMENT=production
```

**Генерация секретов:**
```bash
# SESSION_SECRET
openssl rand -hex 32

# ADMIN_CREATE_TOKEN
openssl rand -hex 16

# BOT_API_TOKEN
openssl rand -hex 24
```

### 3.3. Создание БД для админки

```bash
sudo -u postgres psql

# В psql:
CREATE DATABASE bankbot_admin;
GRANT ALL PRIVILEGES ON DATABASE bankbot_admin TO bankbot_user;
\q
```

### 3.4. Применение миграций админки

```bash
cd /home/bankbot/Bankbot/admin_web
source venv/bin/activate

# Создание начальной миграции (если нужно)
alembic revision --autogenerate -m "Initial migration"

# Применение миграций
alembic upgrade head
```

### 3.5. Создание первого администратора

```bash
# Запустите админку временно
uvicorn app.main:app --host 0.0.0.0 --port 8000

# В другом терминале или на локальной машине:
# Откройте: http://ваш_IP:8000/auth/create-first-admin?token=ВАШ_ADMIN_CREATE_TOKEN
# Заполните форму и создайте первого админа
# После создания остановите временный сервер (Ctrl+C)
```

---

## Шаг 4: Настройка systemd для автозапуска

### 4.1. Создание сервиса для бота

```bash
sudo nano /etc/systemd/system/bankbot.service
```

**Содержимое:**
```ini
[Unit]
Description=Bankbot Telegram Bot
After=network.target postgresql.service
Requires=postgresql.service

[Service]
Type=simple
User=bankbot
Group=bankbot
WorkingDirectory=/home/bankbot/Bankbot
Environment="PATH=/home/bankbot/Bankbot/venv/bin"
ExecStart=/home/bankbot/Bankbot/venv/bin/python -m app.bot
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=bankbot

# Ограничения безопасности
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```

### 4.2. Создание сервиса для веб-админки

```bash
sudo nano /etc/systemd/system/admin-web.service
```

**Содержимое:**
```ini
[Unit]
Description=Bankbot Admin Web
After=network.target postgresql.service
Requires=postgresql.service

[Service]
Type=simple
User=bankbot
Group=bankbot
WorkingDirectory=/home/bankbot/Bankbot/admin_web
Environment="PATH=/home/bankbot/Bankbot/admin_web/venv/bin"
ExecStart=/home/bankbot/Bankbot/admin_web/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=admin-web

# Ограничения безопасности
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```

### 4.3. Запуск сервисов

```bash
# Перезагрузка systemd
sudo systemctl daemon-reload

# Включение автозапуска
sudo systemctl enable bankbot
sudo systemctl enable admin-web

# Запуск сервисов
sudo systemctl start bankbot
sudo systemctl start admin-web

# Проверка статуса
sudo systemctl status bankbot
sudo systemctl status admin-web
```

### 4.4. Просмотр логов

```bash
# Логи бота
sudo journalctl -u bankbot -f

# Логи админки
sudo journalctl -u admin-web -f

# Все логи
sudo journalctl -u bankbot -u admin-web -f
```

---

## Шаг 5: Настройка Nginx (для веб-админки)

### 5.1. Создание конфигурации Nginx

```bash
sudo nano /etc/nginx/sites-available/admin-web
```

**Содержимое:**
```nginx
server {
    listen 80;
    server_name admin.ваш-домен.ru;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Для WebSocket (если используется)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### 5.2. Активация конфигурации

```bash
# Создание символической ссылки
sudo ln -s /etc/nginx/sites-available/admin-web /etc/nginx/sites-enabled/

# Проверка конфигурации
sudo nginx -t

# Перезапуск Nginx
sudo systemctl restart nginx
```

### 5.3. Настройка SSL (HTTPS)

```bash
# Получение сертификата Let's Encrypt
sudo certbot --nginx -d admin.ваш-домен.ru

# Автоматическое обновление (уже настроено в cron)
sudo certbot renew --dry-run
```

---

## Шаг 6: Настройка брандмауэра

```bash
# Проверка статуса UFW
sudo ufw status

# Разрешить SSH (ОБЯЗАТЕЛЬНО ПЕРЕД ВКЛЮЧЕНИЕМ!)
sudo ufw allow 22/tcp

# Разрешить HTTP и HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Включить брандмауэр
sudo ufw enable

# Проверка статуса
sudo ufw status
```

---

## Шаг 7: Интеграция бота с веб-админкой

### 7.1. Обновление .env бота

```bash
cd /home/bankbot/Bankbot
nano .env
```

**Добавьте:**
```env
# Источник базы знаний (api или local)
KB_SOURCE=api

# API админки
KB_API_URL=http://localhost:8000
KB_API_TOKEN=ваш_BOT_API_TOKEN_из_админки
```

### 7.2. Обновление кода бота для работы с API

Создайте файл `/home/bankbot/Bankbot/utils/api_loader.py`:

```python
"""Загрузка FAQ из API админки."""
import aiohttp
import logging
from typing import Optional
from pathlib import Path

logger = logging.getLogger(__name__)

_api_cache = None
_cache_timestamp = None
_cache_ttl = 1800  # 30 минут


async def load_faq_from_api(api_url: str, api_token: str) -> Optional[dict]:
    """Загрузить FAQ из API."""
    global _api_cache, _cache_timestamp
    
    import time
    current_time = time.time()
    
    # Проверка кеша
    if _api_cache and _cache_timestamp:
        if current_time - _cache_timestamp < _cache_ttl:
            return _api_cache
    
    try:
        headers = {"Authorization": f"Bearer {api_token}"}
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{api_url}/api/kb/published", headers=headers) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    _api_cache = data
                    _cache_timestamp = current_time
                    logger.info(f"FAQ loaded from API: {len(data.get('categories', []))} categories")
                    return data
                else:
                    logger.error(f"Failed to load FAQ from API: {resp.status}")
                    return _api_cache  # Возвращаем кеш если есть
    except Exception as e:
        logger.error(f"Error loading FAQ from API: {e}")
        return _api_cache  # Возвращаем кеш если есть
    
    return None
```

**Обновите `/home/bankbot/Bankbot/utils/loader.py`:**

```python
"""Загрузка FAQ вопросов."""
import json
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

# Глобальная переменная для хранения FAQ
_faq_data = None


def load_faq_questions():
    """Загрузить FAQ вопросы из JSON файла или API."""
    global _faq_data
    
    kb_source = os.getenv("KB_SOURCE", "local")
    
    if kb_source == "api":
        # Загрузка из API (асинхронная, вызывается из бота)
        logger.info("KB_SOURCE=api, FAQ will be loaded from API")
        return None
    
    # Локальная загрузка
    faq_path = Path(__file__).parent.parent / "kb" / "faq_questions_ru.json"
    
    if not faq_path.exists():
        raise FileNotFoundError(f"FAQ file not found: {faq_path}")
    
    try:
        with open(faq_path, "r", encoding="utf-8") as f:
            _faq_data = json.load(f)
        logger.info(f"FAQ loaded from file: {len(_faq_data.get('categories', []))} categories")
        return _faq_data
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing FAQ JSON: {e}")
        raise
    except Exception as e:
        logger.error(f"Error loading FAQ: {e}")
        raise


async def load_faq_async():
    """Асинхронная загрузка FAQ (для API)."""
    from utils.api_loader import load_faq_from_api
    import os
    
    kb_source = os.getenv("KB_SOURCE", "local")
    if kb_source == "api":
        api_url = os.getenv("KB_API_URL", "http://localhost:8000")
        api_token = os.getenv("KB_API_TOKEN", "")
        return await load_faq_from_api(api_url, api_token)
    
    return load_faq_questions()


def get_faq_questions():
    """Получить загруженные FAQ вопросы."""
    if _faq_data is None:
        load_faq_questions()
    return _faq_data
```

### 7.3. Обновление bot.py для работы с API

```python
# В app/bot.py добавьте после импортов:
if settings.get("KB_SOURCE") == "api":
    from utils.loader import load_faq_async
    # Загрузка FAQ из API при старте
    import asyncio
    asyncio.create_task(load_faq_async())
```

---

## Шаг 8: Настройка отправки лидов в админку

Обновите `/home/bankbot/Bankbot/services/storage.py`:

```python
# В метод save_lead добавьте отправку в API:

async def save_lead_to_api(lead_data: dict, api_url: str, api_token: str):
    """Отправить лид в API админки."""
    try:
        headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{api_url}/api/leads",
                json=lead_data,
                headers=headers
            ) as resp:
                if resp.status == 200:
                    logger.info(f"Lead sent to API: {lead_data.get('name')}")
                else:
                    logger.error(f"Failed to send lead to API: {resp.status}")
    except Exception as e:
        logger.error(f"Error sending lead to API: {e}")
```

---

## Шаг 9: Проверка работы

### 9.1. Проверка бота

```bash
# Проверка логов
sudo journalctl -u bankbot -n 50

# Отправьте боту /start в Telegram
# Проверьте, что бот отвечает
```

### 9.2. Проверка веб-админки

```bash
# Проверка логов
sudo journalctl -u admin-web -n 50

# Откройте в браузере:
# https://admin.ваш-домен.ru
# Проверьте вход и основные функции
```

### 9.3. Проверка API

```bash
# Проверка health endpoint
curl http://localhost:8000/health

# Проверка API с токеном
curl -H "Authorization: Bearer ваш_BOT_API_TOKEN" \
     http://localhost:8000/api/kb/published
```

---

## Шаг 10: Резервное копирование

### 10.1. Скрипт резервного копирования БД

```bash
sudo nano /home/bankbot/backup_db.sh
```

**Содержимое:**
```bash
#!/bin/bash
BACKUP_DIR="/home/bankbot/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

# Бэкап БД бота
pg_dump -U bankbot_user bankbot_db > $BACKUP_DIR/bankbot_db_$DATE.sql

# Бэкап БД админки
pg_dump -U bankbot_user bankbot_admin > $BACKUP_DIR/bankbot_admin_$DATE.sql

# Удаление старых бэкапов (старше 30 дней)
find $BACKUP_DIR -name "*.sql" -mtime +30 -delete

echo "Backup completed: $DATE"
```

```bash
chmod +x /home/bankbot/backup_db.sh
```

### 10.2. Настройка cron для автоматического бэкапа

```bash
sudo crontab -e -u bankbot
```

**Добавьте:**
```
0 3 * * * /home/bankbot/backup_db.sh >> /home/bankbot/backup.log 2>&1
```

---

## Мониторинг и обслуживание

### Просмотр статуса всех сервисов

```bash
sudo systemctl status bankbot admin-web postgresql nginx
```

### Перезапуск сервисов

```bash
sudo systemctl restart bankbot
sudo systemctl restart admin-web
```

### Обновление кода

```bash
cd /home/bankbot/Bankbot
git pull  # если используете git
# или загрузите новый код вручную

# Перезапуск сервисов
sudo systemctl restart bankbot admin-web
```

---

## Решение проблем

### Бот не запускается

```bash
# Проверьте логи
sudo journalctl -u bankbot -n 100

# Проверьте .env файл
cat /home/bankbot/Bankbot/.env

# Проверьте подключение к БД
psql -U bankbot_user -d bankbot_db -h localhost
```

### Админка не работает

```bash
# Проверьте логи
sudo journalctl -u admin-web -n 100

# Проверьте доступность порта
sudo netstat -tlnp | grep 8000

# Проверьте Nginx
sudo nginx -t
sudo systemctl status nginx
```

### Проблемы с БД

```bash
# Проверьте статус PostgreSQL
sudo systemctl status postgresql

# Проверьте подключение
psql -U bankbot_user -d bankbot_db -h localhost
```

---

## Безопасность

1. ✅ Используйте сильные пароли для БД
2. ✅ Регулярно обновляйте систему: `sudo apt update && sudo apt upgrade`
3. ✅ Настройте fail2ban для защиты от брутфорса
4. ✅ Используйте HTTPS для админки
5. ✅ Ограничьте доступ к админке по IP (опционально в Nginx)
6. ✅ Регулярно проверяйте логи на подозрительную активность

---

## Готово! 🎉

Ваш бот и веб-админка развернуты и работают!

**Полезные команды:**
- `sudo systemctl status bankbot` - статус бота
- `sudo journalctl -u bankbot -f` - логи бота в реальном времени
- `sudo systemctl restart bankbot` - перезапуск бота

