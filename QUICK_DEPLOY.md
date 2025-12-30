# Быстрое развертывание (TL;DR)

## Минимальные команды для запуска на сервере

### 1. Установка зависимостей
```bash
sudo apt update && sudo apt install -y python3.11 python3.11-venv postgresql git nginx
```

### 2. Настройка БД
```bash
sudo -u postgres psql
CREATE DATABASE bankbot_db;
CREATE USER bankbot_user WITH PASSWORD 'пароль';
GRANT ALL PRIVILEGES ON DATABASE bankbot_db TO bankbot_user;
\q
```

### 3. Установка проекта
```bash
cd /home
sudo useradd -m bankbot
sudo su - bankbot
git clone <repo> Bankbot
cd Bankbot
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Настройка .env
```bash
cp env.example .env
nano .env  # Заполните BOT_TOKEN, ADMIN_CHAT_ID, DATABASE_URL
python scripts/init_db.py
```

### 5. Systemd сервис
```bash
sudo nano /etc/systemd/system/bankbot.service
# Скопируйте конфигурацию из DEPLOYMENT.md

sudo systemctl daemon-reload
sudo systemctl enable bankbot
sudo systemctl start bankbot
sudo systemctl status bankbot
```

### 6. Проверка
```bash
# Логи
sudo journalctl -u bankbot -f

# Отправьте /start боту в Telegram
```

**Полная инструкция:** см. [DEPLOYMENT.md](DEPLOYMENT.md)

