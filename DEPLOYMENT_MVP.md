# Инструкция по развертыванию MVP на сервере 185.152.93.48

## Быстрый старт для MVP

### Подготовка: подключение к серверу

```bash
ssh root@185.152.93.48
# или
ssh ваш_пользователь@185.152.93.48
```

---

## ШАГ 1: Подготовка системы (5 минут)

### 1.1. Обновление системы

```bash
sudo apt update && sudo apt upgrade -y
```

### 1.2. Установка базовых компонентов

```bash
sudo apt install -y \
    python3.11 \
    python3.11-venv \
    python3-pip \
    postgresql \
    postgresql-contrib \
    git \
    curl \
    build-essential \
    libpq-dev \
    nginx \
    supervisor
```

### 1.3. Проверка установки

```bash
python3.11 --version  # Должно быть Python 3.11+
postgresql --version   # Проверка PostgreSQL
```

---

## ШАГ 2: Настройка PostgreSQL (3 минуты)

### 2.1. Создание базы данных для бота

```bash
sudo -u postgres psql << EOF
CREATE DATABASE bankbot_db;
CREATE USER bankbot_user WITH PASSWORD 'Ваш_Безопасный_Пароль_123!';
GRANT ALL PRIVILEGES ON DATABASE bankbot_db TO bankbot_user;
\q
EOF
```

**Важно:** Замените `Ваш_Безопасный_Пароль_123!` на надежный пароль!

### 2.2. Создание базы данных для админки

```bash
sudo -u postgres psql << EOF
CREATE DATABASE bankbot_admin;
GRANT ALL PRIVILEGES ON DATABASE bankbot_admin TO bankbot_user;
\q
EOF
```

### 2.3. Проверка подключения

```bash
psql -U bankbot_user -d bankbot_db -h localhost -c "SELECT version();"
```

---

## ШАГ 3: Установка проекта (5 минут)

### 3.1. Создание пользователя для приложения

```bash
sudo useradd -m -s /bin/bash bankbot
sudo su - bankbot
```

### 3.2. Клонирование проекта

```bash
# Вариант A: Если есть Git репозиторий
cd ~
git clone <ваш_repo_url> Bankbot
cd Bankbot

# Вариант B: Загрузить архивом
# На локальной машине выполните:
# scp -r Bankbot/ bankbot@185.152.93.48:~/
# На сервере:
cd ~
cd Bankbot
```

### 3.3. Установка зависимостей бота

```bash
cd ~/Bankbot
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3.4. Установка зависимостей админки

```bash
cd ~/Bankbot/admin_web
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## ШАГ 4: Настройка конфигурации (10 минут)

### 4.1. Генерация секретов для админки

```bash
# Генерация SESSION_SECRET (32+ символов)
openssl rand -hex 32

# Генерация ADMIN_CREATE_TOKEN
openssl rand -hex 16

# Генерация BOT_API_TOKEN
openssl rand -hex 24
```

**ВАЖНО: Сохраните эти значения - они понадобятся ниже!**

### 4.2. Настройка .env для бота

```bash
cd ~/Bankbot
cp env.example .env
nano .env
```

**Содержимое .env (замените на свои значения):**
```env
# Telegram Bot
BOT_TOKEN=ваш_токен_от_BotFather
ADMIN_CHAT_ID=ваш_telegram_id

# Storage configuration
STORAGE=postgres

# PostgreSQL (используйте пароль из шага 2.1)
DATABASE_URL=postgresql+asyncpg://bankbot_user:Ваш_Безопасный_Пароль_123!@localhost:5432/bankbot_db

# Google Sheets (не используем в MVP)
# GOOGLE_SHEETS_CREDENTIALS_JSON=
# GOOGLE_SHEET_ID=
```

**Как узнать ADMIN_CHAT_ID:**
1. Напишите боту @userinfobot в Telegram
2. Скопируйте ваш ID (число)

### 4.3. Настройка .env для админки

```bash
cd ~/Bankbot/admin_web
cp .env.example .env
nano .env
```

**Содержимое .env (вставьте сгенерированные токены из шага 4.1):**
```env
# Database (используйте пароль из шага 2.1)
DATABASE_URL=postgresql+asyncpg://bankbot_user:Ваш_Безопасный_Пароль_123!@localhost:5432/bankbot_admin

# Admin Web
ADMIN_BASE_URL=http://185.152.93.48:8000
SESSION_SECRET=вставьте_результат_openssl_rand_hex_32
ADMIN_CREATE_TOKEN=вставьте_результат_openssl_rand_hex_16

# Bot API
BOT_API_TOKEN=вставьте_результат_openssl_rand_hex_24

# CORS
CORS_ORIGINS=http://185.152.93.48:8000

# Environment
ENVIRONMENT=production
```

---

## ШАГ 5: Инициализация баз данных (2 минуты)

### 5.1. Инициализация БД бота

```bash
cd ~/Bankbot
source venv/bin/activate
python scripts/init_db.py
```

**Ожидаемый вывод:** Таблицы созданы без ошибок.

### 5.2. Применение миграций админки

```bash
cd ~/Bankbot/admin_web
source venv/bin/activate

# Создание начальной миграции
alembic revision --autogenerate -m "Initial migration"

# Применение миграций
alembic upgrade head
```

**Ожидаемый вывод:** Миграции применены успешно.

---

## ШАГ 6: Создание первого администратора (3 минуты)

### 6.1. Запуск админки временно

```bash
cd ~/Bankbot/admin_web
source venv/bin/activate

# Запуск на всех интерфейсах
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**Не закрывайте этот терминал! Оставьте его работать.**

### 6.2. Создание админа через браузер

1. Откройте браузер на вашем компьютере
2. Перейдите на: `http://185.152.93.48:8000/auth/create-first-admin?token=ВАШ_ADMIN_CREATE_TOKEN`
   - Замените `ВАШ_ADMIN_CREATE_TOKEN` на значение из шага 4.1
3. Заполните форму:
   - **Email:** ваш_email@example.com
   - **Пароль:** придумайте надежный пароль (минимум 8 символов)
4. Нажмите "Создать администратора"
5. Вы автоматически авторизуетесь в админке

### 6.3. Остановка временного сервера

Вернитесь в терминал с запущенной админкой и нажмите `Ctrl+C`

---

## ШАГ 7: Настройка systemd сервисов (5 минут)

### 7.1. Создание сервиса для бота

```bash
sudo nano /etc/systemd/system/bankbot.service
```

**Скопируйте и вставьте (Ctrl+Shift+V в nano):**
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

[Install]
WantedBy=multi-user.target
```

**Сохраните:** `Ctrl+O`, `Enter`, `Ctrl+X`

### 7.2. Создание сервиса для веб-админки

```bash
sudo nano /etc/systemd/system/admin-web.service
```

**Скопируйте и вставьте:**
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
ExecStart=/home/bankbot/Bankbot/admin_web/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=admin-web

[Install]
WantedBy=multi-user.target
```

**Сохраните:** `Ctrl+O`, `Enter`, `Ctrl+X`

### 7.3. Запуск сервисов

```bash
# Перезагрузка systemd
sudo systemctl daemon-reload

# Включение автозапуска
sudo systemctl enable bankbot
sudo systemctl enable admin-web

# Запуск сервисов
sudo systemctl start bankbot
sudo systemctl start admin-web
```

### 7.4. Проверка статуса

```bash
# Статус бота
sudo systemctl status bankbot

# Статус админки
sudo systemctl status admin-web
```

**Должно быть:** `Active: active (running)`

### 7.5. Просмотр логов

```bash
# Логи бота (в реальном времени)
sudo journalctl -u bankbot -f

# Логи админки (в реальном времени)
sudo journalctl -u admin-web -f

# Последние 50 строк логов бота
sudo journalctl -u bankbot -n 50
```

---

## ШАГ 8: Настройка брандмауэра (2 минуты)

### 8.1. Настройка UFW

```bash
# Проверка статуса
sudo ufw status

# Разрешить SSH (ОБЯЗАТЕЛЬНО!)
sudo ufw allow 22/tcp

# Разрешить HTTP для админки
sudo ufw allow 8000/tcp

# Включить брандмауэр
sudo ufw enable

# Подтвердите: введите 'y' и нажмите Enter

# Проверка
sudo ufw status
```

**Ожидаемый вывод:** Порты 22 и 8000 должны быть разрешены.

---

## ШАГ 9: Финальная проверка работы (5 минут)

### 9.1. Проверка бота в Telegram

1. Откройте Telegram
2. Найдите вашего бота
3. Отправьте команду `/start`
4. **Ожидаемый результат:** Бот отвечает и показывает главное меню

### 9.2. Проверка веб-админки

1. Откройте браузер
2. Перейдите на: `http://185.152.93.48:8000`
3. Войдите с email и паролем, созданными в шаге 6.2
4. **Ожидаемый результат:** Открывается дашборд админки

### 9.3. Проверка API

```bash
# Health check
curl http://185.152.93.48:8000/health

# Ожидаемый результат: {"status":"ok"}

# Проверка API с токеном (замените BOT_API_TOKEN)
curl -H "Authorization: Bearer ВАШ_BOT_API_TOKEN" \
     http://185.152.93.48:8000/api/kb/published

# Ожидаемый результат: JSON с базой знаний
```

### 9.4. Проверка статуса всех сервисов

```bash
sudo systemctl status bankbot admin-web postgresql
```

**Все должны быть:** `Active: active (running)`

---

## Чек-лист завершения MVP

Проверьте все пункты:

- [ ] PostgreSQL запущен: `sudo systemctl status postgresql`
- [ ] Базы данных созданы (проверьте в psql)
- [ ] Бот запущен: `sudo systemctl status bankbot` = `active (running)`
- [ ] Админка запущена: `sudo systemctl status admin-web` = `active (running)`
- [ ] Бот отвечает в Telegram на `/start`
- [ ] Админка доступна: `http://185.152.93.48:8000`
- [ ] Можно войти в админку
- [ ] Порты открыты: `sudo ufw status` показывает 22 и 8000
- [ ] API health check работает: `curl http://185.152.93.48:8000/health`

---

## Полезные команды для управления

### Перезапуск сервисов

```bash
# Перезапуск бота
sudo systemctl restart bankbot

# Перезапуск админки
sudo systemctl restart admin-web

# Перезапуск обоих
sudo systemctl restart bankbot admin-web
```

### Просмотр логов

```bash
# Бот (последние 100 строк)
sudo journalctl -u bankbot -n 100

# Админка (последние 100 строк)
sudo journalctl -u admin-web -n 100

# Бот (в реальном времени, выход Ctrl+C)
sudo journalctl -u bankbot -f

# Только ошибки
sudo journalctl -u bankbot -p err
sudo journalctl -u admin-web -p err
```

### Остановка/запуск

```bash
# Остановка
sudo systemctl stop bankbot
sudo systemctl stop admin-web

# Запуск
sudo systemctl start bankbot
sudo systemctl start admin-web
```

### Проверка статуса

```bash
# Детальный статус
sudo systemctl status bankbot
sudo systemctl status admin-web

# Краткий статус всех
sudo systemctl is-active bankbot admin-web postgresql
```

---

## Решение проблем

### Проблема: Бот не запускается

```bash
# 1. Проверьте логи
sudo journalctl -u bankbot -n 50

# 2. Проверьте .env файл
cat /home/bankbot/Bankbot/.env

# 3. Проверьте подключение к БД
psql -U bankbot_user -d bankbot_db -h localhost

# 4. Проверьте права доступа
ls -la /home/bankbot/Bankbot/.env
```

**Частые ошибки:**
- ❌ `ModuleNotFoundError` → Переустановите зависимости: `pip install -r requirements.txt`
- ❌ `Connection refused` → Проверьте, что PostgreSQL запущен: `sudo systemctl start postgresql`
- ❌ `invalid BOT_TOKEN` → Проверьте токен в .env файле

### Проблема: Админка не доступна

```bash
# 1. Проверьте логи
sudo journalctl -u admin-web -n 50

# 2. Проверьте, что порт открыт
sudo netstat -tlnp | grep 8000

# 3. Проверьте firewall
sudo ufw status

# 4. Проверьте .env
cat /home/bankbot/Bankbot/admin_web/.env
```

**Частые ошибки:**
- ❌ `Address already in use` → Порты заняты, проверьте: `sudo lsof -i :8000`
- ❌ `Connection refused` → Брандмауэр блокирует: `sudo ufw allow 8000/tcp`
- ❌ `Cannot connect to database` → Проверьте DATABASE_URL в .env

### Проблема: Ошибки миграций

```bash
# Откатите и примените заново
cd ~/Bankbot/admin_web
source venv/bin/activate
alembic downgrade base
alembic upgrade head
```

### Проблема: PostgreSQL не доступен

```bash
# Проверьте статус
sudo systemctl status postgresql

# Перезапустите
sudo systemctl restart postgresql

# Проверьте подключение
sudo -u postgres psql -c "SELECT version();"
```

---

## Первые действия после запуска

1. ✅ **Добавьте категории в админке:**
   - Откройте `http://185.152.93.48:8000`
   - Перейдите в "Категории"
   - Добавьте категории для вопросов

2. ✅ **Добавьте Q/A:**
   - Перейдите в "Q/A"
   - Создайте вопросы и ответы
   - Статус: `draft` (черновик) или `published` (опубликовано)

3. ✅ **Опубликуйте базу знаний:**
   - Перейдите в "Публикации"
   - Нажмите "Опубликовать текущую версию"
   - Это создаст снапшот для бота

4. ✅ **Протестируйте бота:**
   - Отправьте `/start` боту
   - Проверьте раздел "📚 Вопросы про банкротство"
   - Проверьте другие функции

---

## Настройка автоматических бэкапов (опционально)

### Создание скрипта бэкапа

```bash
sudo nano /home/bankbot/backup.sh
```

**Содержимое:**
```bash
#!/bin/bash
BACKUP_DIR="/home/bankbot/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

# Бэкап БД бота
PGPASSWORD='Ваш_Безопасный_Пароль_123!' pg_dump -U bankbot_user -h localhost bankbot_db > $BACKUP_DIR/bankbot_db_$DATE.sql

# Бэкап БД админки
PGPASSWORD='Ваш_Безопасный_Пароль_123!' pg_dump -U bankbot_user -h localhost bankbot_admin > $BACKUP_DIR/bankbot_admin_$DATE.sql

# Удаление старых (старше 30 дней)
find $BACKUP_DIR -name "*.sql" -mtime +30 -delete

echo "Backup completed: $DATE"
```

```bash
chmod +x /home/bankbot/backup.sh
```

### Настройка cron

```bash
crontab -e -u bankbot
```

**Добавьте строку:**
```
0 3 * * * /home/bankbot/backup.sh >> /home/bankbot/backup.log 2>&1
```

---

## Безопасность для продакшена

### Рекомендации:

1. ✅ Используйте сильные пароли для БД
2. ✅ Регулярно обновляйте систему: `sudo apt update && sudo apt upgrade`
3. ✅ Настройте fail2ban: `sudo apt install fail2ban`
4. ✅ Используйте SSH ключи вместо паролей
5. ✅ Ограничьте доступ к админке по IP (опционально через Nginx)
6. ✅ Регулярно проверяйте логи: `sudo journalctl -u bankbot -p err`

---

## 🎉 Готово!

Ваш MVP развернут и работает!

**Доступ:**
- 🤖 **Бот:** Работает в Telegram
- 🌐 **Админка:** http://185.152.93.48:8000
- 🔌 **API:** http://185.152.93.48:8000/api/kb/published (требует токен)

**Полезные ссылки:**
- Логи бота: `sudo journalctl -u bankbot -f`
- Логи админки: `sudo journalctl -u admin-web -f`
- Статус сервисов: `sudo systemctl status bankbot admin-web`

---

## Следующие шаги

1. Добавьте контент через веб-админку
2. Опубликуйте первую версию базы знаний
3. Протестируйте все функции бота
4. Настройте домен и HTTPS (если есть)
5. Настройте мониторинг и алерты
