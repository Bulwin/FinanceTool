# 🚀 Deployment Guide (Hostinger)

## ⚠️ Безопасность - ОБЯЗАТЕЛЬНО перед деплоем

### 1. Создайте файл .env

```bash
cd web/backend
cp .env.example .env
```

### 2. Сгенерируйте SECRET_KEY

```python
python -c "import secrets; print(secrets.token_hex(32))"
```

Скопируйте результат в `.env`:
```
SECRET_KEY=ваш_сгенерированный_ключ_64_символа
```

### 3. Настройте ALLOWED_ORIGINS

В `.env` укажите ваш домен:
```
ALLOWED_ORIGINS=https://yourdomain.com
```

### 4. Смените пароль админа

После первого входа **ОБЯЗАТЕЛЬНО** смените пароль!

---

## 📁 Файлы которые НЕ загружать на сервер

❌ **Никогда не загружайте:**
- `.env` (создавайте на сервере)
- `credentials.json` (Google API)
- `token.json` (Google OAuth)
- `users.db` (база пользователей)
- `client_secret*.json`

---

## 🔧 Требования Hostinger

### Python хостинг
- Python 3.9+
- Поддержка FastAPI/ASGI
- Доступ к терминалу

### Установка

```bash
# 1. Клонируйте репозиторий
git clone your-repo web

# 2. Установите зависимости
cd web/backend
pip install -r requirements.txt

# 3. Создайте .env
cp .env.example .env
# Отредактируйте .env!

# 4. Создайте админа
python init_admin.py

# 5. Запустите
uvicorn main:app --host 0.0.0.0 --port 8000
```

---

## 🔐 Чеклист безопасности

- [ ] SECRET_KEY уникальный (64+ символов)
- [ ] ALLOWED_ORIGINS ограничен вашим доменом
- [ ] Пароль admin изменен
- [ ] HTTPS включен (через Hostinger)
- [ ] credentials.json не в репозитории
- [ ] token.json не в репозитории
- [ ] .env не в репозитории

---

## 🌐 HTTPS

Hostinger автоматически предоставляет SSL. Убедитесь что:
1. SSL активирован в панели Hostinger
2. Редирект HTTP → HTTPS включен
3. В ALLOWED_ORIGINS используется `https://`

---

## 📝 Настройка Google API

На сервере создайте `credentials.json`:
1. Google Cloud Console → APIs & Services → Credentials
2. Create OAuth 2.0 Client ID
3. Download JSON
4. Переименуйте в `credentials.json`
5. Запустите `python -c "from core.google_drive import get_drive_service; get_drive_service()"` для получения token.json

---

## ⚡ Systemd (для авто-запуска)

Создайте `/etc/systemd/system/docspacker.service`:

```ini
[Unit]
Description=Docs Packer API
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/web/backend
ExecStart=/usr/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always
Environment="PATH=/usr/bin"

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable docspacker
sudo systemctl start docspacker
```
