from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models import AdminUser, GameAsset, UploadRecord
from app.schemas.common import ApiResponse, PageData
from app.schemas.entities import GameAssetOut
from app.services.files import parse_game_data, validate_asset_upload
from app.storage.local import storage_service

router = APIRouter(prefix="/game-assets", tags=["游戏资源"])


def record(db: Session, filename: str, size: int, result: str, operator: str, error: str | None = None):
    db.add(UploadRecord(object_type="game_asset", filename=filename[:255], file_size=size, result=result, error_message=error, operator=operator)); db.commit()


@router.get("", response_model=ApiResponse[PageData[GameAssetOut]])
def list_assets(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), keyword: str | None = None,
    category: str | None = None, status_filter: str | None = Query(None, alias="status"), tag: str | None = None, asset_type: str | None = None,
    sort_by: str = "created_at", sort_order: str = "desc", db: Session = Depends(get_db), _: AdminUser = Depends(get_current_admin),
):
    stmt = select(GameAsset)
    if keyword:
        p = f"%{keyword}%"; stmt = stmt.where(or_(GameAsset.name.ilike(p), GameAsset.key.ilike(p), GameAsset.description.ilike(p)))
    if category: stmt = stmt.where(GameAsset.category == category)
    if status_filter: stmt = stmt.where(GameAsset.status == status_filter)
    if asset_type: stmt = stmt.where(GameAsset.asset_type == asset_type)
    if tag: stmt = stmt.where(GameAsset.tags.contains(tag))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    columns = {"created_at": GameAsset.created_at, "updated_at": GameAsset.updated_at, "name": GameAsset.name, "file_size": GameAsset.file_size}
    col = columns.get(sort_by, GameAsset.created_at)
    stmt = stmt.order_by(desc(col) if sort_order == "desc" else asc(col)).offset((page - 1) * page_size).limit(page_size)
    return {"data": {"items": list(db.scalars(stmt)), "page": page, "page_size": page_size, "total": total}}


@router.post("/upload", response_model=ApiResponse[GameAssetOut], status_code=201)
async def upload_asset(
    file: UploadFile = File(...), key: str = Form(..., min_length=1, max_length=120), name: str = Form(..., min_length=1, max_length=200),
    category: str = Form(..., min_length=1, max_length=50), version: str = Form(..., min_length=1, max_length=50),
    tags: str = Form(""), description: str | None = Form(None), db: Session = Depends(get_db), user: AdminUser = Depends(get_current_admin),
):
    filename, size, storage_key = file.filename or "未知文件", file.size or 0, None
    try:
        extension, asset_type, mime = await validate_asset_upload(file)
        filename = file.filename or "未知文件"
        if db.scalar(select(GameAsset.id).where(GameAsset.key == key.strip(), GameAsset.version == version.strip())):
            raise HTTPException(409, "相同 key 和 version 已存在")
        storage_key, size, sha256 = storage_service.save(file.file, extension)
        if asset_type == "config":
            with storage_service.open(storage_key) as stored:
                parse_game_data(stored.read(), extension)
        duplicate = db.scalar(select(GameAsset).where(GameAsset.sha256 == sha256))
        if duplicate:
            storage_service.delete(storage_key); storage_key = None
            raise HTTPException(409, f"文件内容重复，已存在资源：{duplicate.name} ({duplicate.key})")
        tag_list = list(dict.fromkeys(value.strip() for value in tags.split(",") if value.strip()))
        item = GameAsset(key=key.strip(), name=name.strip(), category=category.strip(), version=version.strip(), description=description,
                         tags=tag_list, asset_type=asset_type, original_filename=filename, storage_key=storage_key, mime_type=mime,
                         file_extension=extension, file_size=size, sha256=sha256)
        db.add(item); db.commit(); db.refresh(item); record(db, filename, size, "success", user.username)
        return {"data": item, "message": "上传成功"}
    except HTTPException as exc:
        if storage_key: storage_service.delete(storage_key)
        db.rollback(); record(db, filename, size, "failed", user.username, str(exc.detail)); raise
    except (ValueError, IntegrityError) as exc:
        if storage_key: storage_service.delete(storage_key)
        db.rollback(); message = str(exc) if isinstance(exc, ValueError) else "相同 key 和 version 已存在"
        record(db, filename, size, "failed", user.username, message); raise HTTPException(400, message) from exc


@router.get("/{item_id}", response_model=ApiResponse[GameAssetOut])
def get_asset(item_id: int, db: Session = Depends(get_db), _: AdminUser = Depends(get_current_admin)):
    item = db.get(GameAsset, item_id)
    if not item: raise HTTPException(404, "游戏资源不存在")
    return {"data": item}


@router.get("/{item_id}/preview")
def preview_asset(item_id: int, db: Session = Depends(get_db), _: AdminUser = Depends(get_current_admin)):
    item = db.get(GameAsset, item_id)
    if not item: raise HTTPException(404, "游戏资源不存在")
    if item.asset_type == "archive" or item.asset_type == "other": raise HTTPException(400, "该文件类型不支持在线预览")
    return FileResponse(storage_service.get_path(item.storage_key), media_type=item.mime_type)


@router.get("/{item_id}/download")
def download_asset(item_id: int, db: Session = Depends(get_db), _: AdminUser = Depends(get_current_admin)):
    item = db.get(GameAsset, item_id)
    if not item: raise HTTPException(404, "游戏资源不存在")
    return storage_service.get_download_response(item.storage_key, item.original_filename, item.mime_type)


@router.delete("/{item_id}", response_model=ApiResponse[dict])
def delete_asset(item_id: int, db: Session = Depends(get_db), _: AdminUser = Depends(get_current_admin)):
    item = db.get(GameAsset, item_id)
    if not item: raise HTTPException(404, "游戏资源不存在")
    key = item.storage_key; db.delete(item); db.commit(); storage_service.delete(key)
    return {"data": {}, "message": "删除成功"}
