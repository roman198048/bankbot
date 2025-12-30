# Подготовка продакшн-сервера для Telegram-бота и веб-админки

## ⚠️ ВАЖНО: Порядок выполнения критичен!

**Не пропускайте шаги и проверяйте каждый этап!**

---

## ШАГ 1: Первичная подготовка сервера

### 1.1. Обновление системы

```bash
sudo apt update
sudo apt upgrade -y
```

### 1.2. Установка базовых пакетов

```bash
sudo apt install -y \
    curl \
    wget \
    git \
    htop \
    ncdu \
    vim \
    ca-certificates \
    gnupg \
    lsb-release \
    software-properties-common \
    apt-transport-https \
    ufw \
    fail2ban \
    logrotate \
    unattended-upgrades
```

### 1.3. Установка Python 3.11+

```bash
# Добавление PPA для Python 3.11 (если Ubuntu 22.04)
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update

# Установка Python 3.11
sudo apt install -y \
    python3.11 \
    python3.11-venv \
    python3.11-dev \
    python3-pip \
    build-essential \
    libssl-dev \
    libffi-dev \
    libpq-dev
```

### 1.4. Установка Docker и docker-compose

```bash
# Добавление официального GPG ключа Docker
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Добавление репозитория Docker
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Установка Docker Engine
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Проверка установки
sudo docker --version
sudo docker compose version
```

### 1.5. Установка Nginx

```bash
sudo apt install -y nginx

# Проверка статуса
sudo systemctl status nginx
```

---

## ШАГ 2: Создание пользователя и каталогов

### 2.1. Создание пользователя appuser

```bash
# Создание пользователя без права sudo
sudo useradd -m -s /bin/bash appuser

# Создание пароля (можно пропустить, если используете только SSH ключи)
# sudo passwd appuser

# Добавление пользователя в группу docker (для работы с Docker)
sudo usermod -aG docker appuser

# Создание структуры каталогов
sudo mkdir -p /opt/fcb_bot
sudo mkdir -p /opt/fcb_admin
sudo mkdir -p /opt/uptime-kuma
sudo mkdir -p /var/log/fcb_bot

# Выдача прав на каталоги
sudo chown -R appuser:appuser /opt/fcb_bot
sudo chown -R appuser:appuser /opt/fcb_admin
sudo chown -R appuser:appuser /opt/uptime-kuma
sudo chown -R appuser:appuser /var/log/fcb_bot

# Создание каталога для .env файлов (защищенный)
sudo mkdir -p /etc/fcb_bot
sudo chmod 700 /etc/fcb_bot
sudo chown appuser:appuser /etc/fcb_bot
```

### 2.2. Проверка создания

```bash
# Проверка пользователя
id appuser

# Проверка каталогов
ls -la /opt/
ls -la /var/log/fcb_bot
```

---

## ШАГ 3: Настройка SSH (КРИТИЧНО - делать аккуратно!)

### 3.1. Проверка текущих SSH ключей

```bash
# Проверка, есть ли ключи в authorized_keys
cat ~/.ssh/authorized_keys

# Если ключей нет - сгенерируйте на ЛОКАЛЬНОЙ машине:
# ssh-keygen -t ed25519 -C "your_email@example.com"
# Затем добавьте публичный ключ на сервер:
# cat ~/.ssh/id_ed25519.pub | ssh user@185.152.93.48 "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"
```

### 3.2. Добавление ключа для appuser (если нужно)

```bash
# На локальной машине:
# ssh-copy-id appuser@185.152.93.48
# ИЛИ вручную:
# cat ~/.ssh/id_ed25519.pub | ssh user@185.152.93.48 "sudo mkdir -p /home/appuser/.ssh && sudo tee -a /home/appuser/.ssh/authorized_keys && sudo chown -R appuser:appuser /home/appuser/.ssh && sudo chmod 700 /home/appuser/.ssh && sudo chmod 600 /home/appuser/.ssh/authorized_keys"
```

### 3.3. Настройка SSH (только ключи, без паролей)

```bash
# Бэкап текущей конфигурации
sudo cp /etc/ssh/sshd_config /etc/ssh/sshd_config.backup

# Редактирование конфигурации
sudo nano /etc/ssh/sshd_config
```

**Найдите и измените следующие строки:**

```
# Отключить вход по паролю
PasswordAuthentication no

# Разрешить вход только по ключам
PubkeyAuthentication yes

# Отключить root login (рекомендуется)
PermitRootLogin no

# Разрешить вход для appuser
AllowUsers appuser root

# Увеличить время ожидания (опционально)
ClientAliveInterval 300
ClientAliveCountMax 2
```

**ВАЖНО:** Убедитесь, что `PubkeyAuthentication yes` включен!

### 3.4. Проверка конфигурации и перезапуск

```bash
# Проверка синтаксиса конфигурации
sudo sshd -t

# Если проверка прошла успешно, перезапускаем SSH
sudo systemctl restart sshd

# Проверка статуса
sudo systemctl status sshd
```

### 3.5. Тестирование SSH (в НОВОМ окне терминала!)

**ВАЖНО:** Откройте НОВОЕ окно терминала и попробуйте подключиться:

```bash
# На локальной машине:
ssh appuser@185.152.93.48

# Если подключение прошло успешно - можно продолжать
# Если нет - НЕ ЗАКРЫВАЙТЕ текущую сессию, вернитесь и проверьте настройки!
```

---

## ШАГ 4: Настройка systemd сервиса для бота

### 4.1. Создание systemd сервиса

```bash
sudo nano /etc/systemd/system/fcb_bot.service
```

**Содержимое файла:**

```ini
[Unit]
Description=FCB Telegram Bot
After=network.target postgresql.service
Wants=network-online.target
Documentation=https://github.com/your-repo/bankbot

[Service]
Type=simple
User=appuser
Group=appuser
WorkingDirectory=/opt/fcb_bot

# Окружение
Environment="PATH=/opt/fcb_bot/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
EnvironmentFile=/etc/fcb_bot/bot.env

# Команда запуска
ExecStart=/opt/fcb_bot/venv/bin/python -m app.bot

# Перезапуск
Restart=always
RestartSec=3
StartLimitInterval=300
StartLimitBurst=5

# Безопасность
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/fcb_bot /var/log/fcb_bot
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=CAP_NET_BIND_SERVICE

# Логирование
StandardOutput=journal
StandardError=journal
SyslogIdentifier=fcb_bot

[Install]
WantedBy=multi-user.target
```

### 4.2. Создание заглушки .env файла (пока кода нет)

```bash
sudo nano /etc/fcb_bot/bot.env
```

**Минимальное содержимое (замените на реальные значения когда код будет готов):**

```env
# Этот файл будет заполнен при загрузке кода
# BOT_TOKEN=your_bot_token_here
# DATABASE_URL=postgresql+asyncpg://...
```

### 4.3. Регистрация и проверка сервиса

```bash
# Перезагрузка systemd
sudo systemctl daemon-reload

# Включение автозапуска
sudo systemctl enable fcb_bot.service

# Проверка конфигурации (не запускать, пока нет кода!)
# sudo systemctl start fcb_bot
# sudo systemctl status fcb_bot

# Проверка, что сервис зарегистрирован
sudo systemctl list-unit-files | grep fcb_bot
```

---

## ШАГ 5: Настройка логирования и ротации

### 5.1. Создание директорий для логов

```bash
# Уже создано в шаге 2.1, проверяем:
ls -la /var/log/fcb_bot

# Если нужно пересоздать:
sudo mkdir -p /var/log/fcb_bot
sudo chown -R appuser:appuser /var/log/fcb_bot
sudo chmod 755 /var/log/fcb_bot
```

### 5.2. Настройка logrotate

```bash
sudo nano /etc/logrotate.d/fcb_bot
```

**Содержимое файла:**

```
/var/log/fcb_bot/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0644 appuser appuser
    copytruncate
    missingok
    sharedscripts
    postrotate
        systemctl reload fcb_bot > /dev/null 2>&1 || true
    endscript
}
```

### 5.3. Проверка конфигурации logrotate

```bash
# Тест конфигурации
sudo logrotate -d /etc/logrotate.d/fcb_bot

# Принудительная ротация (если логи уже есть)
# sudo logrotate -f /etc/logrotate.d/fcb_bot
```

---

## ШАГ 6: Настройка Firewall (UFW)

### 6.1. Проверка текущих открытых портов

```bash
# Проверка слушающих портов
sudo ss -tulpn

# Убедитесь, что видите порт 22 (SSH)!
```

### 6.2. Настройка UFW

```bash
# Сброс правил (если были)
sudo ufw --force reset

# Разрешить SSH (КРИТИЧНО - делайте первым!)
sudo ufw allow 22/tcp comment 'SSH'

# Разрешить HTTP и HTTPS
sudo ufw allow 80/tcp comment 'HTTP'
sudo ufw allow 443/tcp comment 'HTTPS'

# Разрешить порт для админки (временно, позже через nginx)
sudo ufw allow 8000/tcp comment 'Admin Web'

# Разрешить порт для Uptime Kuma (временно, позже через SSH tunnel)
sudo ufw allow 3001/tcp comment 'Uptime Kuma'

# Настройка политик по умолчанию
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Включение UFW
sudo ufw --force enable

# Проверка статуса
sudo ufw status verbose
```

### 6.3. Проверка, что SSH все еще работает

**Откройте новое окно терминала и проверьте подключение!**

```bash
ssh appuser@185.152.93.48
```

**Если подключение не работает - немедленно вернитесь и выполните:**

```bash
# Отключить UFW через консоль сервера (если есть физический доступ)
sudo ufw disable

# Или через другую SSH сессию
```

---

## ШАГ 7: Настройка fail2ban

### 7.1. Установка (уже установлен в шаге 1.2)

```bash
# Проверка установки
sudo systemctl status fail2ban
```

### 7.2. Настройка jail.local

```bash
# Создание конфигурации
sudo nano /etc/fail2ban/jail.local
```

**Содержимое файла:**

```ini
[DEFAULT]
# Время бана
bantime = 1h

# Количество попыток
maxretry = 5

# Время окна для подсчета попыток
findtime = 10m

# Адрес для отправки email (опционально)
# destemail = admin@example.com

# Действие при бане
action = %(action_)s

[sshd]
enabled = true
port = 22
filter = sshd
logpath = /var/log/auth.log
maxretry = 5
bantime = 1h
findtime = 10m

[sshd-ddos]
enabled = true
port = 22
filter = sshd-ddos
logpath = /var/log/auth.log
maxretry = 10
bantime = 1h
```

### 7.3. Запуск fail2ban

```bash
# Перезапуск fail2ban
sudo systemctl restart fail2ban

# Включение автозапуска
sudo systemctl enable fail2ban

# Проверка статуса
sudo systemctl status fail2ban

# Проверка активных jail
sudo fail2ban-client status

# Проверка заблокированных IP для SSH
sudo fail2ban-client status sshd
```

### 7.4. Полезные команды fail2ban

```bash
# Просмотр всех заблокированных IP
sudo fail2ban-client status sshd

# Разблокировать IP вручную
sudo fail2ban-client set sshd unbanip 1.2.3.4

# Разблокировать все IP
sudo fail2ban-client unban --all
```

---

## ШАГ 8: Настройка автообновлений безопасности

### 8.1. Настройка unattended-upgrades

```bash
# Создание конфигурации
sudo nano /etc/apt/apt.conf.d/50unattended-upgrades
```

**Найдите и раскомментируйте/измените:**

```
Unattended-Upgrade::Allowed-Origins {
    "${distro_id}:${distro_codename}-security";
    "${distro_id}ESMApps:${distro_codename}-apps-security";
    "${distro_id}ESM:${distro_codename}-infra-security";
};

// Автоматическая перезагрузка при необходимости
Unattended-Upgrade::AutoFixInterruptedDpkg "true";
Unattended-Upgrade::MinimalSteps "true";
Unattended-Upgrade::Remove-Unused-Kernel-Packages "true";
Unattended-Upgrade::Remove-New-Unused-Dependencies "true";
Unattended-Upgrade::Remove-Unused-Dependencies "true";
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-Time "02:00";
Unattended-Upgrade::Automatic-Reboot-WithUsers "false";
Unattended-Upgrade::SyslogEnable "true";
Unattended-Upgrade::SyslogFacility "daemon";
```

### 8.2. Включение автообновлений

```bash
# Создание конфигурации для включения обновлений
sudo nano /etc/apt/apt.conf.d/20auto-upgrades
```

**Содержимое файла:**

```
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
APT::Periodic::Download-Upgradeable-Packages "1";
APT::Periodic::AutocleanInterval "7";
APT::Periodic::Verbose "1";
```

### 8.3. Тестирование и проверка

```bash
# Запуск обновлений вручную (тест)
sudo unattended-upgrades --dry-run --debug

# Проверка логов
sudo tail -f /var/log/unattended-upgrades/unattended-upgrades.log

# Проверка статуса
sudo systemctl status unattended-upgrades
```

---

## ШАГ 9: Развертывание Uptime Kuma

### 9.1. Создание docker-compose для Uptime Kuma

```bash
sudo nano /opt/uptime-kuma/docker-compose.yml
```

**Содержимое файла:**

```yaml
version: '3.8'

services:
  uptime-kuma:
    image: louislam/uptime-kuma:1
    container_name: uptime-kuma
    volumes:
      - ./data:/app/data
    ports:
      - "127.0.0.1:3001:3001"  # Только локально, доступ через SSH tunnel
    restart: unless-stopped
    environment:
      - UPTIME_KUMA_PORT=3001
    healthcheck:
      test: ["CMD", "node", "/app/extra/healthcheck.js"]
      interval: 60s
      timeout: 30s
      retries: 3
```

### 9.2. Запуск Uptime Kuma

```bash
cd /opt/uptime-kuma

# Выдача прав на каталог data
sudo mkdir -p data
sudo chown -R appuser:appuser data

# Запуск через docker-compose
sudo docker compose up -d

# Проверка статуса
sudo docker ps | grep uptime-kuma

# Просмотр логов
sudo docker logs -f uptime-kuma
```

### 9.3. Настройка доступа через SSH tunnel

**На локальной машине создайте SSH tunnel:**

```bash
# Создание SSH tunnel (на локальной машине)
ssh -L 3001:localhost:3001 appuser@185.152.93.48 -N

# В новом окне терминала откройте:
# http://localhost:3001
```

### 9.4. Альтернатива: Nginx с Basic Auth (если нужен доступ извне)

```bash
# Установка apache2-utils для htpasswd
sudo apt install -y apache2-utils

# Создание пароля для uptime-kuma
sudo htpasswd -c /etc/nginx/.htpasswd uptime_admin

# Создание конфигурации Nginx
sudo nano /etc/nginx/sites-available/uptime-kuma
```

**Содержимое:**

```nginx
server {
    listen 80;
    server_name your-domain.com;  # или IP

    location / {
        auth_basic "Uptime Kuma";
        auth_basic_user_file /etc/nginx/.htpasswd;
        
        proxy_pass http://127.0.0.1:3001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

```bash
# Активация конфигурации
sudo ln -s /etc/nginx/sites-available/uptime-kuma /etc/nginx/sites-enabled/

# Проверка конфигурации
sudo nginx -t

# Перезапуск Nginx
sudo systemctl reload nginx
```

### 9.5. Настройка мониторинга в Uptime Kuma

1. **Откройте Uptime Kuma** через SSH tunnel (http://localhost:3001)

2. **Создайте учетную запись** (первый вход)

3. **Настройка Telegram-уведомлений:**
   - Перейдите в Settings → Notifications
   - Нажмите "Setup" для Telegram
   - Создайте бота через @BotFather в Telegram:
     ```
     /newbot
     Название: Your Uptime Monitor
     Username: your_uptime_monitor_bot
     ```
   - Получите токен и вставьте в Uptime Kuma
   - Нажмите "Test" для проверки

4. **Добавление мониторов:**
   - **Systemd сервис (fcb_bot):**
     - Type: `Push`
     - Название: `FCB Bot Service`
     - Heartbeat Interval: 60 секунд
     - URL: `http://127.0.0.1:3001/api/push/XXXXX` (сгенерируется автоматически)
   
   - **Nginx:**
     - Type: `HTTP(s)`
     - URL: `http://localhost/health` или `http://localhost`
     - Interval: 60 секунд

5. **Настройка Heartbeat для systemd сервиса:**

Создайте скрипт, который будет отправлять heartbeat:

```bash
sudo nano /usr/local/bin/uptime-heartbeat.sh
```

**Содержимое:**

```bash
#!/bin/bash
# Heartbeat для Uptime Kuma
UPTIME_URL="http://127.0.0.1:3001/api/push/ВАШ_PUSH_ID"
curl -s -X GET "$UPTIME_URL" > /dev/null 2>&1
```

```bash
sudo chmod +x /usr/local/bin/uptime-heartbeat.sh
```

Добавьте в systemd сервис fcb_bot (в секцию [Service]):

```ini
ExecStartPost=/usr/local/bin/uptime-heartbeat.sh
```

### 9.6. Тестирование алертов

```bash
# Остановите бот (когда он будет запущен)
sudo systemctl stop fcb_bot

# Подождите 1-2 минуты
# Проверьте Telegram - должен прийти алерт

# Запустите обратно
sudo systemctl start fcb_bot
```

---

## ЧЕК-ЛИСТ: Сервер готов к продакшену

Проверьте все пункты:

### Базовые компоненты
- [ ] Система обновлена: `sudo apt list --upgradable` (должен быть пустой или только некритичные обновления)
- [ ] Python 3.11 установлен: `python3.11 --version`
- [ ] Docker установлен: `sudo docker --version`
- [ ] Nginx установлен: `sudo nginx -v`
- [ ] Пользователь appuser создан: `id appuser`
- [ ] Каталоги созданы: `ls -la /opt/`

### Безопасность
- [ ] SSH работает только по ключам: `sudo grep PasswordAuthentication /etc/ssh/sshd_config` = `no`
- [ ] UFW включен и настроен: `sudo ufw status` показывает разрешенные порты
- [ ] fail2ban работает: `sudo fail2ban-client status`
- [ ] Автообновления включены: `sudo systemctl status unattended-upgrades`

### Сервисы
- [ ] systemd сервис fcb_bot создан: `sudo systemctl list-unit-files | grep fcb_bot`
- [ ] Логирование настроено: `ls -la /var/log/fcb_bot`
- [ ] logrotate настроен: `sudo logrotate -d /etc/logrotate.d/fcb_bot`

### Мониторинг
- [ ] Uptime Kuma запущен: `sudo docker ps | grep uptime-kuma`
- [ ] Telegram-уведомления настроены в Uptime Kuma
- [ ] Мониторы созданы в Uptime Kuma

---

## Команды быстрой диагностики

### Статус сервисов

```bash
# Все сервисы
sudo systemctl status fcb_bot nginx docker fail2ban unattended-upgrades

# Отдельно
sudo systemctl status fcb_bot
sudo systemctl status nginx
sudo systemctl status docker
sudo systemctl status fail2ban
```

### Логи

```bash
# Логи бота (последние 50 строк)
sudo journalctl -u fcb_bot -n 50

# Логи бота (в реальном времени)
sudo journalctl -u fcb_bot -f

# Логи бота (только ошибки)
sudo journalctl -u fcb_bot -p err

# Логи за последний час
sudo journalctl -u fcb_bot --since "1 hour ago"

# Все логи за сегодня
sudo journalctl -u fcb_bot --since today
```

### Firewall

```bash
# Статус UFW
sudo ufw status verbose

# Список правил с номерами
sudo ufw status numbered

# Открыть порт временно (пример)
sudo ufw allow 8080/tcp

# Закрыть порт
sudo ufw delete allow 8080/tcp
```

### fail2ban

```bash
# Статус всех jail
sudo fail2ban-client status

# Статус конкретного jail
sudo fail2ban-client status sshd

# Заблокированные IP
sudo fail2ban-client get sshd banned

# Разблокировать IP
sudo fail2ban-client set sshd unbanip 1.2.3.4
```

### Docker

```bash
# Запущенные контейнеры
sudo docker ps

# Все контейнеры (включая остановленные)
sudo docker ps -a

# Логи контейнера
sudo docker logs uptime-kuma

# Логи в реальном времени
sudo docker logs -f uptime-kuma

# Использование ресурсов
sudo docker stats
```

### Системные ресурсы

```bash
# Использование диска
df -h

# Использование памяти
free -h

# Загрузка CPU
htop
# или
top

# Использование диска по каталогам
sudo ncdu /
```

### Сеть

```bash
# Открытые порты
sudo ss -tulpn

# Проверка подключения
curl -I http://localhost:8000
curl -I http://localhost:3001

# Проверка DNS
nslookup google.com
```

---

## Что делать ПОСЛЕ загрузки кода бота (3 шага)

### ШАГ 1: Загрузка кода

```bash
# Переключение на appuser
sudo su - appuser

# Переход в каталог бота
cd /opt/fcb_bot

# Клонирование репозитория (или загрузка файлов)
# git clone <your-repo-url> .

# Или загрузка через scp с локальной машины:
# scp -r ./Bankbot/* appuser@185.152.93.48:/opt/fcb_bot/

# Создание виртуального окружения
python3.11 -m venv venv

# Активация окружения
source venv/bin/activate

# Установка зависимостей
pip install --upgrade pip
pip install -r requirements.txt
```

### ШАГ 2: Настройка .env файла

```bash
# Создание .env файла в защищенном каталоге
sudo nano /etc/fcb_bot/bot.env
```

**Заполните реальными значениями:**

```env
BOT_TOKEN=ваш_реальный_токен
ADMIN_CHAT_ID=ваш_telegram_id
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/dbname
# ... остальные переменные
```

```bash
# Выдача прав
sudo chown appuser:appuser /etc/fcb_bot/bot.env
sudo chmod 600 /etc/fcb_bot/bot.env
```

### ШАГ 3: Запуск бота

```bash
# Проверка конфигурации сервиса (должен быть создан ранее)
sudo systemctl status fcb_bot

# Запуск бота
sudo systemctl start fcb_bot

# Проверка статуса
sudo systemctl status fcb_bot

# Просмотр логов
sudo journalctl -u fcb_bot -f

# Включение автозапуска (если еще не включен)
sudo systemctl enable fcb_bot
```

**Готово! Бот должен работать.**

---

## Дополнительные рекомендации

### Настройка Nginx для админки (когда будет готова)

```bash
sudo nano /etc/nginx/sites-available/fcb_admin
```

```nginx
server {
    listen 80;
    server_name your-domain.com;  # или IP

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/fcb_admin /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Настройка SSL (Let's Encrypt)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### Мониторинг дискового пространства

```bash
# Установка утилиты для мониторинга
sudo apt install -y smartmontools

# Проверка SMART
sudo smartctl -a /dev/sda
```

---

## Резюме

✅ **Сервер полностью подготовлен:**
- Безопасность настроена (UFW, fail2ban, SSH ключи)
- Автозапуск настроен (systemd)
- Логирование и ротация настроены
- Автообновления включены
- Мониторинг работает (Uptime Kuma)
- Все готово к загрузке кода

**Следующий шаг:** Загрузите код бота и следуйте инструкциям в разделе "Что делать ПОСЛЕ загрузки кода бота".

