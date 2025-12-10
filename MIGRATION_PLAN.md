# План миграции Docs Packer на веб

## Архитектура

### Backend (FastAPI)
- REST API для всех операций
- WebSocket для real-time обновлений статуса
- Фоновые задачи для мониторинга Slack
- Сохранение бизнес-логики из main.py

### Frontend (HTML/CSS/JS)
- SPA интерфейс
- WebSocket клиент для обновлений
- Модальные окна вместо tkinter окон
- Адаптивный дизайн

## Структура проекта

```
web/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── api/
│   │   ├── companies.py     # API компаний
│   │   ├── documents.py     # API документов
│   │   ├── tasks.py         # API задач
│   │   ├── slack.py         # API настроек Slack
│   │   └── processor.py     # API обработчика
│   ├── core/
│   │   ├── processor.py     # Из main.py
│   │   ├── slack_bot.py     # Без изменений
│   │   ├── config.py        # Без изменений
│   │   └── mappings.py      # Без изменений
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── css/
│   │   └── styles.css
│   └── js/
│       ├── app.js
│       ├── api.js
│       └── websocket.js
└── README.md
```

## API Endpoints

### Компании
- GET /api/companies - Список компаний
- POST /api/companies - Добавить компанию
- DELETE /api/companies/{name} - Удалить компанию

### Документы
- GET /api/documents - Список типов документов
- POST /api/documents - Добавить тип
- DELETE /api/documents/{type} - Удалить тип

### Задачи
- GET /api/tasks - Список задач
- PUT /api/tasks/{id}/complete - Завершить задачу
- POST /api/tasks/{id}/remind - Отправить напоминание

### Процессор
- POST /api/processor/start - Запустить мониторинг
- POST /api/processor/stop - Остановить мониторинг
- POST /api/processor/reset - Сброс тредов
- GET /api/processor/status - Статус процессора

### Slack
- GET /api/slack/config - Настройки
- POST /api/slack/config - Обновить настройки

### WebSocket
- ws://localhost:8000/ws - Real-time обновления

## Этапы миграции

1. **Backend структура**
   - Создать FastAPI приложение
   - Настроить API роутеры
   - Интегрировать существующий код

2. **API endpoints**
   - Реализовать все REST endpoints
   - Добавить WebSocket сервер
   - Фоновые задачи для мониторинга

3. **Frontend базовый**
   - HTML структура
   - CSS стили
   - JavaScript модули

4. **Интеграция**
   - Подключить API
   - WebSocket клиент
   - Тестирование

## Преимущества веб-версии

- Доступ из браузера без установки
- Кроссплатформенность
- Возможность удаленного доступа
- Современный UI/UX
- Легче обновлять и поддерживать
