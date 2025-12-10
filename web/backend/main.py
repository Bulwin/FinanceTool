import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Dict
import asyncio
import json
from dotenv import load_dotenv

# Загружаем .env
load_dotenv()

from core.processor import DocsProcessor
from core.config import CompanyConfig, DocumentsConfig, TasksConfig, SlackConfig, ResponsiblesConfig, logger
from core.auth import (
    get_current_user, require_admin, require_project_access,
    create_access_token, verify_password, get_password_hash
)
from core.database import (
    get_user_by_username, get_user_by_id, create_user, get_all_users,
    update_password, delete_user, get_user_projects, set_user_projects,
    get_all_projects, generate_password
)

# Импорт роутеров проектов
from projects.docs_packer.router import router as docs_packer_router
from projects.invoice_packer.router import router as invoice_packer_router

app = FastAPI(title="Financial Admin API")

# Подключение роутеров проектов
app.include_router(docs_packer_router)
app.include_router(invoice_packer_router)

# CORS - настройка из переменных окружения
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

# Глобальные переменные
processor: DocsProcessor = None
monitoring_task = None
ws_connections: List[WebSocket] = []

# WebSocket для real-time обновлений
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    ws_connections.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_connections.remove(websocket)

async def broadcast_message(message: dict):
    """Отправка сообщения всем подключенным клиентам"""
    for connection in ws_connections:
        try:
            await connection.send_json(message)
        except:
            pass

# API: Компании (с защитой)
@app.get("/api/companies", dependencies=[Depends(require_project_access("docs_packer"))])
async def get_companies():
    return CompanyConfig.load_companies()

@app.post("/api/companies", dependencies=[Depends(require_project_access("docs_packer"))])
async def add_company(data: dict):
    companies = CompanyConfig.load_companies()
    companies[data['name']] = data['folder_id']
    CompanyConfig.save_json(CompanyConfig.CONFIG_FILE, companies)
    await broadcast_message({"type": "companies_updated"})
    return {"success": True}

@app.delete("/api/companies/{name}")
async def delete_company(name: str):
    companies = CompanyConfig.load_companies()
    if name in companies:
        del companies[name]
        CompanyConfig.save_json(CompanyConfig.CONFIG_FILE, companies)
        await broadcast_message({"type": "companies_updated"})
        return {"success": True}
    raise HTTPException(status_code=404, detail="Компания не найдена")

# API: Документы
@app.get("/api/documents")
async def get_documents():
    return DocumentsConfig.load_documents()

@app.post("/api/documents")
async def add_document(data: dict):
    documents = DocumentsConfig.load_documents()
    documents[data['type']] = data['mapping']
    DocumentsConfig.save_json(DocumentsConfig.CONFIG_FILE, documents)
    await broadcast_message({"type": "documents_updated"})
    return {"success": True}

@app.delete("/api/documents/{doc_type}")
async def delete_document(doc_type: str):
    documents = DocumentsConfig.load_documents()
    if doc_type in documents:
        del documents[doc_type]
        DocumentsConfig.save_json(DocumentsConfig.CONFIG_FILE, documents)
        await broadcast_message({"type": "documents_updated"})
        return {"success": True}
    raise HTTPException(status_code=404, detail="Тип документа не найден")

# API: Задачи
@app.get("/api/tasks")
async def get_tasks(include_completed: bool = False):
    return TasksConfig.get_tasks(include_completed=include_completed)

@app.put("/api/tasks/{thread_id}/complete")
async def complete_task(thread_id: str):
    TasksConfig.update_task_status(thread_id, 'Завершена')
    await broadcast_message({"type": "tasks_updated"})
    return {"success": True}

@app.post("/api/tasks/{thread_id}/remind")
async def send_reminder(thread_id: str, data: dict):
    global processor
    if not processor:
        raise HTTPException(status_code=400, detail="Процессор не инициализирован")
    
    success = processor.send_reminder(
        thread_id,
        data.get('responsible', ''),
        data.get('text', '')
    )
    return {"success": success}

# API: Slack настройки
@app.get("/api/slack/config")
async def get_slack_config():
    return SlackConfig.get_config()

@app.post("/api/slack/config")
async def update_slack_config(data: dict):
    SlackConfig.save_json(SlackConfig.CONFIG_FILE, data)
    await broadcast_message({"type": "slack_config_updated"})
    return {"success": True}

# API: Ответственные
@app.get("/api/responsibles")
async def get_responsibles():
    return ResponsiblesConfig.load_responsibles()

@app.post("/api/responsibles")
async def update_responsibles(data: dict):
    ResponsiblesConfig.save_json(ResponsiblesConfig.CONFIG_FILE, data)
    await broadcast_message({"type": "responsibles_updated"})
    return {"success": True}

# API: Авторизация
@app.post("/api/auth/login")
async def login(data: dict):
    username = data.get("username")
    password = data.get("password")
    
    if not username or not password:
        raise HTTPException(status_code=400, detail="Введите логин и пароль")
    
    user = get_user_by_username(username)
    if not user or not verify_password(password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")
    
    projects = get_user_projects(user["id"])
    
    token = create_access_token({
        "sub": user["username"],
        "user_id": user["id"],
        "role": user["role"],
        "projects": projects
    })
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "username": user["username"],
            "role": user["role"],
            "projects": projects,
            "must_change_password": user["must_change_password"]
        }
    }

@app.post("/api/auth/change-password")
async def change_password(data: dict, current_user: dict = Depends(get_current_user)):
    old_password = data.get("old_password")
    new_password = data.get("new_password")
    
    if not old_password or not new_password:
        raise HTTPException(status_code=400, detail="Введите старый и новый пароль")
    
    user = get_user_by_id(current_user["id"])
    if not verify_password(old_password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Неверный текущий пароль")
    
    update_password(current_user["id"], get_password_hash(new_password), must_change=False)
    return {"success": True}

@app.get("/api/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user

# API: Управление пользователями (только админы)
@app.get("/api/admin/users")
async def admin_get_users(current_user: dict = Depends(require_admin)):
    users = get_all_users()
    for user in users:
        user["projects"] = get_user_projects(user["id"])
    return users

@app.post("/api/admin/users")
async def admin_create_user(data: dict, current_user: dict = Depends(require_admin)):
    try:
        username = data.get("username")
        role = data.get("role", "user")
        email = data.get("email")
        
        if not username:
            raise HTTPException(status_code=400, detail="Введите имя пользователя")
        
        # Генерируем пароль
        temp_password = generate_password()
        
        # Хешируем пароль
        try:
            password_hash = get_password_hash(temp_password)
        except Exception as e:
            logger.error(f"Ошибка хеширования пароля: {e}")
            raise HTTPException(status_code=500, detail=f"Ошибка хеширования пароля. Убедитесь что bcrypt установлен: {str(e)}")
        
        user_id = create_user(username, password_hash, role, email)
        if not user_id:
            raise HTTPException(status_code=400, detail="Пользователь уже существует")
        
        return {
            "success": True,
            "user_id": user_id,
            "username": username,
            "temporary_password": temp_password
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка создания пользователя: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Ошибка создания пользователя: {str(e)}")

@app.put("/api/admin/users/{user_id}/projects")
async def admin_update_user_projects(user_id: int, data: dict, current_user: dict = Depends(require_admin)):
    projects = data.get("projects", [])
    set_user_projects(user_id, projects)
    return {"success": True}

@app.post("/api/admin/users/{user_id}/reset-password")
async def admin_reset_password(user_id: int, current_user: dict = Depends(require_admin)):
    try:
        user = get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")
        
        # Генерируем новый пароль
        new_password = generate_password()
        password_hash = get_password_hash(new_password)
        
        # Обновляем пароль (must_change=True)
        update_password(user_id, password_hash, must_change=True)
        
        return {
            "success": True,
            "temporary_password": new_password,
            "username": user["username"]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка сброса пароля: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Ошибка сброса пароля: {str(e)}")

@app.delete("/api/admin/users/{user_id}")
async def admin_delete_user(user_id: int, current_user: dict = Depends(require_admin)):
    if user_id == current_user["id"]:
        raise HTTPException(status_code=400, detail="Нельзя удалить себя")
    delete_user(user_id)
    return {"success": True}

@app.get("/api/admin/projects")
async def admin_get_projects(current_user: dict = Depends(require_admin)):
    return get_all_projects()

# API: Процессор (с защитой)
@app.post("/api/processor/start", dependencies=[Depends(require_project_access("docs_packer"))])
async def start_processor():
    global processor, monitoring_task
    
    print("=" * 50)
    print("Запрос на старт процессора")
    logger.info("=" * 50)
    logger.info("Запрос на старт процессора")
    
    try:
        if not processor:
            print("Инициализация DocsProcessor...")
            logger.info("Инициализация DocsProcessor...")
            processor = DocsProcessor()
            print("✓ DocsProcessor инициализирован")
            logger.info("✓ DocsProcessor инициализирован")
        else:
            print("✓ DocsProcessor уже инициализирован")
            logger.info("✓ DocsProcessor уже инициализирован")
        
        if monitoring_task and not monitoring_task.done():
            print("Мониторинг уже запущен")
            logger.warning("Мониторинг уже запущен")
            return {"success": False, "message": "Мониторинг уже запущен"}
        
        print("Запуск фоновой задачи мониторинга...")
        logger.info("Запуск фоновой задачи мониторинга...")
        monitoring_task = asyncio.create_task(monitoring_loop())
        print("✓ Мониторинг запущен")
        logger.info("✓ Мониторинг запущен")
        print("=" * 50)
        logger.info("=" * 50)
        return {"success": True, "message": "Мониторинг запущен"}
    except FileNotFoundError as e:
        print(f"✗ Ошибка: {e}")
        logger.error(f"✗ Ошибка: {e}")
        raise HTTPException(status_code=400, detail="Отсутствует token.json. Запустите get_token.bat")
    except Exception as e:
        print(f"✗ Ошибка при старте процессора: {e}")
        logger.error(f"✗ Ошибка при старте процессора: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Ошибка инициализации: {str(e)}")

@app.post("/api/processor/stop")
async def stop_processor():
    global monitoring_task
    
    if monitoring_task:
        monitoring_task.cancel()
        monitoring_task = None
        await broadcast_message({
            "type": "status_update",
            "status": "stopped",
            "message": "Мониторинг остановлен"
        })
        return {"success": True, "message": "Мониторинг остановлен"}
    return {"success": False, "message": "Мониторинг не запущен"}

@app.post("/api/processor/reset")
async def reset_processor():
    global processor
    
    if not processor:
        processor = DocsProcessor()
    
    success = processor.reset_processed_threads()
    if success:
        await broadcast_message({"type": "reset_complete"})
    return {"success": success}

@app.get("/api/processor/status")
async def get_processor_status():
    return {
        "running": monitoring_task is not None and not monitoring_task.done(),
        "processor_initialized": processor is not None
    }

async def monitoring_loop():
    """Фоновая задача мониторинга"""
    global processor
    
    logger.info(">>> Фоновая задача мониторинга запущена")
    
    while True:
        try:
            logger.info("-" * 50)
            logger.info("Начало проверки Slack...")
            
            await broadcast_message({
                "type": "status_update",
                "status": "checking",
                "message": "🔍 Подключаемся к Slack..."
            })
            
            await broadcast_message({
                "type": "status_update",
                "status": "checking",
                "message": "📨 Получаем треды из канала..."
            })
            
            logger.info("Вызов processor.process_threads()...")
            tasks = processor.process_threads()
            logger.info(f"✓ process_threads() вернул {len(tasks)} задач")
            
            await broadcast_message({
                "type": "status_update",
                "status": "checking",
                "message": f"✅ Обработано {len(tasks)} новых задач"
            })
            
            new_completed = len(tasks)
            new_tasks = TasksConfig.get_tasks(include_completed=False)
            new_in_progress = len(new_tasks)
            
            logger.info(f"Статистика: Завершено={new_completed}, В работе={new_in_progress}")
            
            await broadcast_message({
                "type": "status_update",
                "status": "completed",
                "message": f"Найдено: {new_completed + new_in_progress}, Завершено: {new_completed}, В работе: {new_in_progress}",
                "completed": new_completed,
                "in_progress": new_in_progress
            })
            
            logger.info("Отправка обновления задач клиентам...")
            await broadcast_message({"type": "tasks_updated"})
            
            # Интервал проверки
            config = SlackConfig.get_config()
            auto_check = config.get('auto_check', False)
            logger.info(f"auto_check = {auto_check}")
            
            # Если автопроверка отключена, завершаем после первой проверки
            if not auto_check:
                logger.info("Автопроверка отключена, завершение мониторинга")
                await broadcast_message({
                    "type": "status_update",
                    "status": "stopped",
                    "message": "Проверка завершена. Автопроверка отключена."
                })
                break
            
            interval = config.get('check_interval', 60)
            logger.info(f"Следующая проверка через {interval} секунд...")
            await asyncio.sleep(interval)
            
        except asyncio.CancelledError:
            logger.info(">>> Фоновая задача отменена")
            break
        except Exception as e:
            logger.error(f"✗ Ошибка в monitoring_loop: {e}", exc_info=True)
            await broadcast_message({
                "type": "status_update",
                "status": "error",
                "message": f"Ошибка: {str(e)}"
            })
            await asyncio.sleep(10)
    
    logger.info(">>> Фоновая задача мониторинга завершена")

# Статические файлы (frontend)
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info"
    )
