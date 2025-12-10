# Система авторизации - Финансовая админка

## Обзор

Реализована полная система многопользовательской авторизации с JWT токенами, ролями и управлением доступами к проектам.

## Возможности

### Роли
- **Администратор** - полный доступ ко всем функциям и проектам
- **Пользователь** - доступ только к назначенным проектам

### Функции администратора
- Создание пользователей с автогенерацией временных паролей
- Управление доступами к проектам через галочки
- Удаление пользователей
- Просмотр всех пользователей системы

### Функции пользователя
- Смена собственного пароля
- Доступ только к назначенным проектам
- Работа с функционалом проекта

## Первый запуск

### 1. Установка зависимостей
```bash
cd web/backend
pip install -r requirements.txt
```

### 2. Создание первого администратора
```bash
# Windows
cd web
init_admin.bat

# Linux/Mac
cd web/backend
python init_admin.py
```

**Данные по умолчанию:**
- Логин: `admin`
- Пароль: `admin123`

⚠️ **ВАЖНО:** Смените пароль после первого входа!

### 3. Запуск сервера
```bash
cd web
start.bat  # Windows
./start.sh # Linux/Mac
```

### 4. Вход в систему
Откройте `http://localhost:8000/login.html`

## Структура БД

### Таблица users
```sql
id INTEGER PRIMARY KEY
username TEXT UNIQUE NOT NULL
password_hash TEXT NOT NULL
role TEXT NOT NULL (admin/user)
email TEXT
created_at TEXT
must_change_password INTEGER (0/1)
```

### Таблица projects
```sql
id INTEGER PRIMARY KEY
name TEXT UNIQUE NOT NULL
display_name TEXT NOT NULL
is_active INTEGER (0/1)
description TEXT
```

### Таблица user_projects
```sql
id INTEGER PRIMARY KEY
user_id INTEGER (FK -> users.id)
project_name TEXT
has_access INTEGER (0/1)
```

## Проекты

### Docs Packer
- Автоматизация обработки документов из Slack
- Статус: Активен ✅

### Invoice Packer
- Автоматизация обработки инвойсов
- Статус: В разработке 🚧

## API Endpoints

### Авторизация
- `POST /api/auth/login` - Вход в систему
- `POST /api/auth/change-password` - Смена пароля
- `GET /api/auth/me` - Получение данных текущего пользователя

### Администрирование (только админы)
- `GET /api/admin/users` - Список всех пользователей
- `POST /api/admin/users` - Создание пользователя
- `PUT /api/admin/users/{id}/projects` - Обновление доступов
- `DELETE /api/admin/users/{id}` - Удаление пользователя
- `GET /api/admin/projects` - Список проектов

### Защищенные endpoints
Все API endpoints проектов требуют JWT токен в заголовке:
```
Authorization: Bearer <token>
```

## Workflow создания пользователя

1. Админ открывает "Управление пользователями"
2. Заполняет: имя пользователя, email (опционально), роль
3. Нажимает "Создать"
4. Система генерирует временный пароль (8 символов)
5. Админ видит пароль в модальном окне
6. Админ передает логин/пароль пользователю
7. Админ настраивает доступы к проектам через галочки
8. Пользователь входит с временным паролем
9. Система требует смену пароля при первом входе

## Безопасность

### JWT токены
- Алгоритм: HS256
- Время жизни: 8 часов
- Хранение: localStorage браузера

### Пароли
- Хеширование: bcrypt
- Генерация временных: 8 символов (буквы + цифры)
- Обязательная смена после первого входа

### Защита endpoints
- Все API защищены JWT middleware
- Проверка роли для админских функций
- Проверка доступа к проекту для обычных пользователей

## Добавление нового проекта

1. Добавить в БД:
```python
cursor.execute('''
    INSERT INTO projects (name, display_name, description) 
    VALUES ('new_project', 'Новый проект', 'Описание')
''')
```

2. Создать контент в `dashboard.html`:
```html
<div id="new_project_content" class="project-content">
    <!-- Содержимое проекта -->
</div>
```

3. Добавить в маппинг `dashboard.js`:
```javascript
const projectNames = {
    'docs_packer': 'Docs Packer',
    'invoice_packer': 'Invoice Packer',
    'new_project': 'Новый проект'  // добавить
};
```

4. Защитить API endpoints:
```python
@app.get("/api/new_project/...", dependencies=[Depends(require_project_access("new_project"))])
```

## Сброс системы

Для полного сброса удалите файл БД:
```bash
rm web/backend/users.db
```

Затем запустите `init_admin.bat` заново.

## Структура файлов

```
web/
├── backend/
│   ├── core/
│   │   ├── auth.py          # JWT, хеширование паролей
│   │   ├── database.py      # Работа с SQLite
│   │   └── ...
│   ├── main.py              # FastAPI endpoints
│   ├── init_admin.py        # Скрипт создания админа
│   ├── requirements.txt     # Зависимости
│   └── users.db            # БД (создается автоматически)
├── frontend/
│   ├── login.html          # Страница входа
│   ├── dashboard.html      # Главная страница
│   └── js/
│       ├── auth.js         # Модуль авторизации
│       ├── dashboard.js    # Логика dashboard
│       └── api.js          # API клиент с JWT
├── init_admin.bat          # Создание админа (Windows)
└── start.bat              # Запуск сервера (Windows)
```

## Troubleshooting

### Забыл пароль админа
Удалите `users.db` и запустите `init_admin.bat`

### Ошибка при входе
Проверьте:
1. Запущен ли backend сервер
2. Правильность логина/пароля
3. Консоль браузера (F12) на ошибки

### Пользователь не видит проекты
Проверьте:
1. Админ назначил доступы через галочки
2. Проект активен в БД (`is_active = 1`)
3. Перелогиньтесь для обновления токена

### API возвращает 401
Токен истек или невалиден. Перелогиньтесь.

### API возвращает 403
Нет доступа к проекту. Обратитесь к администратору.
