# Шпаргалка: Быстрые команды для продакшн-сервера

## 🚀 Быстрый старт (после настройки)

```bash
# Статус всех сервисов
sudo systemctl status fcb_bot nginx docker fail2ban

# Логи бота
sudo journalctl -u fcb_bot -f

# Перезапуск бота
sudo systemctl restart fcb_bot
```

---

## 📋 Диагностика

### Статус сервисов
```bash
systemctl status fcb_bot        # Бот
systemctl status nginx          # Nginx
systemctl status docker         # Docker
systemctl status fail2ban       # fail2ban
systemctl status unattended-upgrades  # Автообновления
```

### Логи (последние 50 строк)
```bash
journalctl -u fcb_bot -n 50
journalctl -u nginx -n 50
docker logs uptime-kuma --tail 50
```

### Логи в реальном времени
```bash
journalctl -u fcb_bot -f
journalctl -u nginx -f
docker logs -f uptime-kuma
```

### Только ошибки
```bash
journalctl -u fcb_bot -p err
journalctl -u fcb_bot --since "1 hour ago" | grep -i error
```

---

## 🔥 Firewall (UFW)

```bash
ufw status verbose              # Статус
ufw status numbered             # С номерами правил
ufw allow 8080/tcp              # Открыть порт
ufw delete allow 8080/tcp       # Закрыть порт
ufw delete 2                    # Удалить правило по номеру
```

---

## 🛡️ fail2ban

```bash
fail2ban-client status                    # Все jail
fail2ban-client status sshd               # SSH jail
fail2ban-client get sshd banned           # Заблокированные IP
fail2ban-client set sshd unbanip 1.2.3.4  # Разблокировать IP
fail2ban-client unban --all               # Разблокировать все
```

---

## 🐳 Docker

```bash
docker ps                         # Запущенные контейнеры
docker ps -a                      # Все контейнеры
docker logs uptime-kuma           # Логи
docker logs -f uptime-kuma        # Логи в реальном времени
docker restart uptime-kuma        # Перезапуск
docker stats                      # Использование ресурсов
```

---

## 💾 Диск и память

```bash
df -h                            # Использование диска
du -sh /var/log/*                # Размер логов
free -h                          # Память
htop                             # Мониторинг ресурсов
```

---

## 🔧 Управление ботом

```bash
# Запуск/остановка/перезапуск
systemctl start fcb_bot
systemctl stop fcb_bot
systemctl restart fcb_bot
systemctl reload fcb_bot

# Статус и логи
systemctl status fcb_bot
journalctl -u fcb_bot -f

# Включить/выключить автозапуск
systemctl enable fcb_bot
systemctl disable fcb_bot
```

---

## 📊 Мониторинг

```bash
# Uptime Kuma (через SSH tunnel на локальной машине)
ssh -L 3001:localhost:3001 appuser@185.152.93.48 -N

# Затем открыть: http://localhost:3001
```

---

## 🚨 Экстренные действия

### Бот не запускается
```bash
# 1. Проверка логов
journalctl -u fcb_bot -n 100

# 2. Проверка .env
cat /etc/fcb_bot/bot.env

# 3. Проверка прав
ls -la /opt/fcb_bot/
ls -la /var/log/fcb_bot/

# 4. Ручной запуск (для отладки)
cd /opt/fcb_bot
source venv/bin/activate
python -m app.bot
```

### SSH заблокирован
```bash
# Если есть другая SSH сессия:
fail2ban-client set sshd unbanip ВАШ_IP

# Или через консоль сервера:
ufw allow from ВАШ_IP to any port 22
```

### Диск переполнен
```bash
# Очистка старых логов
journalctl --vacuum-time=7d

# Очистка Docker
docker system prune -a

# Поиск больших файлов
find / -size +100M -type f 2>/dev/null
```

---

## 📝 Полезные пути

```
Конфигурация:
  /etc/systemd/system/fcb_bot.service   # systemd сервис
  /etc/fcb_bot/bot.env                  # Переменные окружения
  /etc/logrotate.d/fcb_bot              # Ротация логов
  /etc/fail2ban/jail.local              # fail2ban конфиг
  /etc/nginx/sites-available/           # Nginx конфиги

Код:
  /opt/fcb_bot/                         # Бот
  /opt/fcb_admin/                       # Админка
  /opt/uptime-kuma/                     # Uptime Kuma

Логи:
  /var/log/fcb_bot/                     # Логи бота
  /var/log/nginx/                       # Логи Nginx
  journalctl -u fcb_bot                 # systemd логи
```

---

## ✅ Чек-лист после настройки

- [ ] Все сервисы работают: `systemctl status fcb_bot nginx docker`
- [ ] UFW включен: `ufw status`
- [ ] fail2ban работает: `fail2ban-client status`
- [ ] SSH только по ключам
- [ ] Логи ротируются: `logrotate -d /etc/logrotate.d/fcb_bot`
- [ ] Автообновления включены: `systemctl status unattended-upgrades`
- [ ] Uptime Kuma доступен и настроен

---

## 🔄 После обновления кода

```bash
# 1. Перейти в каталог
cd /opt/fcb_bot

# 2. Обновить код (git pull или scp)

# 3. Обновить зависимости (если нужно)
source venv/bin/activate
pip install -r requirements.txt

# 4. Перезапустить сервис
sudo systemctl restart fcb_bot

# 5. Проверить логи
sudo journalctl -u fcb_bot -f
```

