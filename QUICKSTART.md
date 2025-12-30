# Быстрый старт

## 1. Установка зависимостей

```bash
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# или venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

## 2. Настройка .env

```bash
cp env.example .env
# Отредактируйте .env и заполните:
# - BOT_TOKEN (получите у @BotFather)
# - ADMIN_CHAT_ID (ваш Telegram ID)
# - STORAGE (postgres или sheets)
# - DATABASE_URL (если postgres)
# - GOOGLE_SHEETS_* (если sheets)
```

## 3. Запуск

```bash
python -m app.bot
```

## Команды для проверки

- `/start` - главное меню
- `/menu` - вернуться в меню
- `/help` - справка

## Структура проекта

- `app/bot.py` - точка входа
- `handlers/` - обработчики команд
- `kb/faq_questions_ru.json` - FAQ вопросы
- `services/storage.py` - адаптер хранилища
- `tests/` - тесты

## Важно

- Для PostgreSQL: убедитесь, что БД создана и доступна
- Для Google Sheets: настройте Service Account и поделитесь таблицей
- Проверьте логи при запуске на наличие ошибок

