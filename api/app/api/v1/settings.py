from fastapi import APIRouter, Depends

from app.api.deps import get_current_admin
from app.core.config import settings
from app.models import AdminUser
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/settings", tags=["系统设置"])


@router.get("/environment", response_model=ApiResponse[dict])
def environment(_: AdminUser = Depends(get_current_admin)):
    return {"data": {"app_env": settings.app_env, "database": "SQLite" if settings.database_url.startswith("sqlite") else "PostgreSQL", "storage": "本地文件", "max_upload_size_mb": settings.max_upload_size_mb}}

