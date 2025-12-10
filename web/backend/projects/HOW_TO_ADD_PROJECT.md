# 🆕 Как добавить новый проект

## Шаг 1: Создайте папку проекта

```
backend/projects/your_project_name/
├── __init__.py
├── router.py
└── (другие файлы проекта)
```

## Шаг 2: Создайте `__init__.py`

```python
# Your Project Name
PROJECT_NAME = "your_project_name"
PROJECT_DISPLAY_NAME = "Your Project Name"
```

## Шаг 3: Создайте `router.py`

```python
from fastapi import APIRouter, Depends
from core.auth import require_project_access

router = APIRouter(prefix="/api/your_project_name", tags=["Your Project"])

# Защита всех эндпоинтов
project_access = Depends(require_project_access("your_project_name"))

@router.get("/status", dependencies=[project_access])
async def get_status():
    return {"status": "ok"}

# Добавьте свои эндпоинты...
```

## Шаг 4: Зарегистрируйте в main.py

В файле `main.py` добавьте импорт:

```python
from projects.your_project_name.router import router as your_project_router
app.include_router(your_project_router)
```

## Шаг 5: Добавьте в базу проектов

В `core/database.py` функция `init_db()`:

```python
cursor.execute('''
    INSERT OR IGNORE INTO projects (name, display_name, description, is_active) 
    VALUES ('your_project_name', 'Your Project Name', 'Описание', 1)
''')
```

## Шаг 6: Добавьте frontend

В `frontend/dashboard.html`:

```html
<div id="your_project_name_content" class="project-content">
    <!-- Ваш контент -->
</div>
```

В `frontend/js/dashboard.js` добавьте в `projectNames`:

```javascript
const projectNames = {
    'docs_packer': 'Docs Packer',
    'invoice_packer': 'Invoice Packer',
    'your_project_name': 'Your Project Name'  // Добавить
};
```

---

## ✅ Готово!

Новый проект:
- Изолирован в своей папке
- Имеет свой router с API
- Защищен авторизацией
- Не влияет на другие проекты

## 📁 Структура проекта

```
backend/
├── core/                    # Общие модули (НЕ ТРОГАТЬ)
│   ├── auth.py             # Авторизация
│   ├── database.py         # База пользователей
│   └── ...
├── projects/               # Проекты (ДОБАВЛЯТЬ СЮДА)
│   ├── docs_packer/
│   │   ├── router.py
│   │   └── ...
│   ├── invoice_packer/
│   │   ├── router.py
│   │   └── ...
│   └── your_new_project/   # Новый проект
│       ├── __init__.py
│       ├── router.py
│       └── ...
└── main.py                 # Главный файл
```
