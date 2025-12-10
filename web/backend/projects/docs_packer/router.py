"""
Docs Packer Router
Все API эндпоинты проекта Docs Packer
"""
from fastapi import APIRouter, HTTPException, Depends
from core.auth import require_project_access
from core.config import CompanyConfig, DocumentsConfig, TasksConfig, SlackConfig, ResponsiblesConfig

router = APIRouter(prefix="/api/docs_packer", tags=["Docs Packer"])

# Защита всех эндпоинтов проекта
project_access = Depends(require_project_access("docs_packer"))

# === Компании ===
@router.get("/companies", dependencies=[project_access])
async def get_companies():
    return CompanyConfig.load_companies()

@router.post("/companies", dependencies=[project_access])
async def add_company(data: dict):
    companies = CompanyConfig.load_companies()
    companies[data['name']] = data['folder_id']
    CompanyConfig.save_json(CompanyConfig.CONFIG_FILE, companies)
    return {"success": True}

@router.delete("/companies/{name}", dependencies=[project_access])
async def delete_company(name: str):
    companies = CompanyConfig.load_companies()
    if name in companies:
        del companies[name]
        CompanyConfig.save_json(CompanyConfig.CONFIG_FILE, companies)
        return {"success": True}
    raise HTTPException(status_code=404, detail="Компания не найдена")

# === Документы ===
@router.get("/documents", dependencies=[project_access])
async def get_documents():
    return DocumentsConfig.load_documents()

@router.post("/documents", dependencies=[project_access])
async def add_document(data: dict):
    documents = DocumentsConfig.load_documents()
    documents[data['type']] = data['mapping']
    DocumentsConfig.save_json(DocumentsConfig.CONFIG_FILE, documents)
    return {"success": True}

@router.delete("/documents/{doc_type}", dependencies=[project_access])
async def delete_document(doc_type: str):
    documents = DocumentsConfig.load_documents()
    if doc_type in documents:
        del documents[doc_type]
        DocumentsConfig.save_json(DocumentsConfig.CONFIG_FILE, documents)
        return {"success": True}
    raise HTTPException(status_code=404, detail="Тип документа не найден")

# === Задачи ===
@router.get("/tasks", dependencies=[project_access])
async def get_tasks(include_completed: bool = False):
    return TasksConfig.get_tasks(include_completed=include_completed)

@router.put("/tasks/{thread_id}/complete", dependencies=[project_access])
async def complete_task(thread_id: str):
    TasksConfig.update_task_status(thread_id, 'Завершена')
    return {"success": True}

# === Slack ===
@router.get("/slack/config", dependencies=[project_access])
async def get_slack_config():
    return SlackConfig.get_config()

@router.post("/slack/config", dependencies=[project_access])
async def update_slack_config(data: dict):
    SlackConfig.save_json(SlackConfig.CONFIG_FILE, data)
    return {"success": True}

# === Ответственные ===
@router.get("/responsibles", dependencies=[project_access])
async def get_responsibles():
    return ResponsiblesConfig.load_responsibles()

@router.post("/responsibles", dependencies=[project_access])
async def update_responsibles(data: dict):
    ResponsiblesConfig.save_json(ResponsiblesConfig.CONFIG_FILE, data)
    return {"success": True}
