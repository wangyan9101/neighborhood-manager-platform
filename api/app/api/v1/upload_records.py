from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models import AdminUser, UploadRecord
from app.schemas.common import ApiResponse, PageData
from app.schemas.entities import UploadRecordOut

router = APIRouter(prefix="/upload-records", tags=["上传记录"])


@router.get("", response_model=ApiResponse[PageData[UploadRecordOut]])
def list_records(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), result: str | None = None,
                 db: Session = Depends(get_db), _: AdminUser = Depends(get_current_admin)):
    stmt = select(UploadRecord)
    if result: stmt = stmt.where(UploadRecord.result == result)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = db.scalars(stmt.order_by(UploadRecord.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return {"data": {"items": list(items), "page": page, "page_size": page_size, "total": total}}

