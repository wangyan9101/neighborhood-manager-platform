from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models import AdminUser, GameAsset, GameData, UploadRecord
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/dashboard", tags=["仪表盘"])


@router.get("/summary", response_model=ApiResponse[dict])
def summary(db: Session = Depends(get_db), _: AdminUser = Depends(get_current_admin)):
    by_type = dict(db.execute(select(GameAsset.asset_type, func.count()).group_by(GameAsset.asset_type)).all())
    recent = db.scalars(select(UploadRecord).order_by(UploadRecord.created_at.desc()).limit(8)).all()
    return {"data": {
        "game_data_total": db.scalar(select(func.count(GameData.id))) or 0,
        "game_data_version_total": db.scalar(select(func.count(GameData.id))) or 0,
        "game_asset_total": db.scalar(select(func.count(GameAsset.id))) or 0,
        "storage_bytes": db.scalar(select(func.coalesce(func.sum(GameAsset.file_size), 0))) or 0,
        "asset_type_counts": by_type,
        "recent_uploads": [{"id": x.id, "object_type": x.object_type, "filename": x.filename, "result": x.result, "created_at": x.created_at.isoformat()} for x in recent],
    }}

