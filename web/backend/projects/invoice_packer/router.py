"""
Invoice Packer Router
Заглушка - проект в разработке
"""
from fastapi import APIRouter, Depends
from core.auth import require_project_access

router = APIRouter(prefix="/api/invoice_packer", tags=["Invoice Packer"])

project_access = Depends(require_project_access("invoice_packer"))

@router.get("/status", dependencies=[project_access])
async def get_status():
    return {"status": "in_development", "message": "Проект в разработке"}

# TODO: Добавить эндпоинты для Invoice Packer
