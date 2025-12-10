# Docs Packer Web

Веб-версия Docs Packer - приложения для автоматизации работы с документами в Slack и Google Drive.

## Установка

1. Установите зависимости backend:
```bash
cd web/backend
pip install -r requirements.txt
```

2. **ВАЖНО:** Создайте файл `token.json` в папке `web/` (не в backend!):
   - Перейдите в корневую папку проекта
   - Запустите `windows/get_token.bat` для получения токена Google Drive
   - Скопируйте созданный `token.json` в папку `web/`

3. Настройте конфигурационные файлы в корневой папке:
   - `companies.json`
   - `documents.json`
   - `slack_config.json`
   - `tasks.json`

## Запуск

### Windows
```bash
cd web/backend
python main.py
```

### Linux/Mac
```bash
cd web/backend
python3 main.py
```

Приложение будет доступно по адресу: http://localhost:8000

## Особенности

### Backend (FastAPI)
- REST API для управления данными
- WebSocket для real-time обновлений
- Фоновые задачи для мониторинга Slack
- Автоматическая обработка документов

### Frontend (Vanilla JS)
- Современный интерфейс
- Адаптивный дизайн
- Real-time обновления статуса
- Модальные окна для всех операций

## API Endpoints

- `GET /api/companies` - Список компаний
- `POST /api/companies` - Добавить компанию
- `DELETE /api/companies/{name}` - Удалить компанию
- `GET /api/documents` - Список типов документов
- `POST /api/documents` - Добавить тип
- `GET /api/tasks` - Список задач
- `POST /api/processor/start` - Запустить мониторинг
- `POST /api/processor/stop` - Остановить мониторинг
- `GET /api/slack/config` - Настройки Slack
- `POST /api/slack/config` - Обновить настройки

## WebSocket

Подключение: `ws://localhost:8000/ws`

События:
- `status_update` - Обновление статуса
- `tasks_updated` - Обновление задач
- `companies_updated` - Обновление компаний
- `documents_updated` - Обновление документов

## Преимущества веб-версии

✅ Доступ из любого браузера
✅ Кроссплатформенность
✅ Возможность удаленного доступа
✅ Современный UI/UX
✅ Real-time обновления
✅ Легко обновлять и поддерживать

## Требования

- Python 3.8+
- Современный браузер (Chrome, Firefox, Edge)
- Доступ к Google Drive API
- Slack Bot Token

## Безопасность

- Не храните токены в репозитории
- Используйте HTTPS для продакшена
- Ограничьте доступ к серверу
- Регулярно обновляйте зависимости
