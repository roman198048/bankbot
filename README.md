# Telegram-бот для Федерального центра банкротств

Telegram-бот для предоставления информации о банкротстве физических лиц, сбора заявок и проведения мини-опросов для подбора сценариев.

## Функционал

- 📚 **База знаний (FAQ)** — 60+ вопросов и ответов по 10 темам о банкротстве
- 🔎 **Поиск по базе знаний** — быстрый поиск по ключевым словам
- 🧭 **Мини-опрос «Мой сценарий»** — 5 вопросов для подбора вариантов действий
- ✅ **Чек-лист «Проверить подхожу ли я»** — проверка критериев для банкротства
- 👤 **Сбор заявок** — форма для сбора контактов (имя, город, телефон)
- ☎️ **Уведомления менеджеру** — автоматические уведомления о новых заявках

## Технологии

- Python 3.11+
- aiogram 3.x
- PostgreSQL (asyncpg) или Google Sheets (gspread)
- SQLAlchemy (async)

## Установка

### 1. Клонирование репозитория

```bash
git clone <repository_url>
cd Bankbot
```

### 2. Создание виртуального окружения

```bash
python3.11 -m venv venv
source venv/bin/activate  # На Linux/Mac
# или
venv\Scripts\activate  # На Windows
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

Скопируйте `env.example` в `.env` и заполните значения:

```bash
cp env.example .env
```

Отредактируйте `.env`:

```env
# Telegram Bot
BOT_TOKEN=your_bot_token_here
ADMIN_CHAT_ID=your_admin_chat_id_here

# Storage configuration: postgres or sheets
STORAGE=postgres

# PostgreSQL configuration (если STORAGE=postgres)
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/bankbot_db

# Google Sheets configuration (если STORAGE=sheets)
GOOGLE_SHEETS_CREDENTIALS_JSON=path/to/credentials.json
GOOGLE_SHEET_ID=your_google_sheet_id_here
```

### 5. Настройка хранилища

#### Вариант A: PostgreSQL

1. Установите PostgreSQL
2. Создайте базу данных:
```bash
createdb bankbot_db
```
3. Укажите `STORAGE=postgres` и `DATABASE_URL` в `.env`
4. Таблицы создадутся автоматически при первом запуске

#### Вариант B: Google Sheets

1. Создайте проект в [Google Cloud Console](https://console.cloud.google.com/)
2. Включите Google Sheets API и Google Drive API
3. Создайте Service Account и скачайте JSON-ключ
4. Сохраните файл как `credentials.json` в корне проекта
5. Создайте Google Sheet и поделитесь им с email из Service Account (с правами редактора)
6. Скопируйте Sheet ID из URL
7. Укажите `STORAGE=sheets`, `GOOGLE_SHEETS_CREDENTIALS_JSON` и `GOOGLE_SHEET_ID` в `.env`

## Запуск

### Локальный запуск

```bash
python -m app.bot
```

Или:

```bash
python app/bot.py
```

### Запуск с systemd (Ubuntu/Debian)

1. Создайте файл `/etc/systemd/system/bankbot.service`:

```ini
[Unit]
Description=Bankbot Telegram Bot
After=network.target postgresql.service

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/Bankbot
Environment="PATH=/path/to/Bankbot/venv/bin"
ExecStart=/path/to/Bankbot/venv/bin/python -m app.bot
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

2. Перезагрузите systemd и запустите службу:

```bash
sudo systemctl daemon-reload
sudo systemctl enable bankbot
sudo systemctl start bankbot
```

3. Проверьте статус:

```bash
sudo systemctl status bankbot
```

4. Просмотр логов:

```bash
sudo journalctl -u bankbot -f
```

## Структура проекта

```
Bankbot/
├── app/
│   ├── __init__.py
│   ├── bot.py              # Основной файл бота
│   └── config.py           # Конфигурация
├── db/
│   ├── __init__.py
│   ├── models.py           # Модели БД
│   └── base.py             # Настройка БД
├── handlers/
│   ├── __init__.py
│   ├── menu.py             # Главное меню
│   ├── faq.py              # FAQ и поиск
│   ├── leads.py            # Форма лидов
│   ├── scenario.py         # Опрос «Мой сценарий»
│   └── check.py            # Чек-лист
├── kb/
│   ├── __init__.py
│   └── faq_questions_ru.json  # FAQ вопросы
├── services/
│   ├── __init__.py
│   └── storage.py          # Адаптер хранилища
├── utils/
│   ├── __init__.py
│   ├── loader.py           # Загрузка базы знаний
│   ├── validators.py       # Валидация данных
│   └── notifications.py    # Уведомления менеджеру
├── tests/
│   ├── __init__.py
│   ├── test_validators.py  # Тесты валидации
│   ├── test_storage.py     # Тесты хранилища
│   └── test_search.py      # Тесты поиска
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Тестирование

Запуск тестов:

```bash
python -m pytest tests/
```

Или с unittest:

```bash
python -m unittest discover tests
```

## Особенности

- **Защита от спама**: ограничение на 1 заявку в 24 часа на пользователя
- **Валидация телефона**: автоматическое преобразование форматов (8 → +7)
- **Обработка ошибок**: логирование и graceful handling ошибок
- **Адаптер хранилища**: легко переключиться между PostgreSQL и Google Sheets
- **Уведомления**: автоматическая отправка заявок менеджеру в Telegram

## Переключение хранилища

Для переключения между PostgreSQL и Google Sheets измените переменную `STORAGE` в `.env`:

```env
STORAGE=postgres  # или sheets
```

При переключении убедитесь, что соответствующие настройки (DATABASE_URL или GOOGLE_SHEETS_*) заполнены корректно.

## Разработка

### Добавление новых вопросов в FAQ

Отредактируйте файл `kb/faq_questions_ru.json` и добавьте/измените вопросы в соответствующих категориях. После изменений выполните команду `/reload_faq` (только для администратора) или перезапустите бота.

### Изменение сценариев опроса

Отредактируйте функцию `generate_scenarios()` в `handlers/scenario.py`.

## Лицензия

Проект разработан для Федерального центра банкротств.

## Развертывание на сервере

### Быстрое развертывание MVP
- **Для конкретного сервера:** [DEPLOYMENT_MVP.md](DEPLOYMENT_MVP.md) - инструкция с IP 185.152.93.48
- **Полная инструкция:** [DEPLOYMENT.md](DEPLOYMENT.md) - общая инструкция развертывания

### Продакшн-настройка сервера
- **Подготовка сервера "под ключ":** [PRODUCTION_SERVER_SETUP.md](PRODUCTION_SERVER_SETUP.md)
  - Базовая настройка ОС
  - Безопасность (UFW, fail2ban, SSH ключи)
  - Автозапуск через systemd
  - Логирование и ротация
  - Автообновления безопасности
  - Мониторинг (Uptime Kuma)
- **Шпаргалка:** [PRODUCTION_QUICK_REF.md](PRODUCTION_QUICK_REF.md) - быстрые команды для управления

## Поддержка

При возникновении проблем проверьте:
1. Правильность настроек в `.env`
2. Доступность базы данных (если используется PostgreSQL)
3. Логи бота: `journalctl -u bankbot` (для systemd) или вывод в консоль
4. См. [DEPLOYMENT.md](DEPLOYMENT.md) для решения проблем при развертывании

