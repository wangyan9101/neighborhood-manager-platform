from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import asc, desc, func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models import AdminUser, GameData, UploadRecord
from app.schemas.common import ApiResponse, PageData
from app.schemas.entities import GameDataOut
from app.services.files import DATA_EXTENSIONS, parse_game_data, safe_filename
from app.storage.local import storage_service

router = APIRouter(tags=["游戏数据"])
CATEGORIES = {"facility", "event", "balance", "system", "localization"}
STATUSES = {"draft", "active", "archived"}


def add_upload_record(db: Session, filename: str, size: int, result: str, operator: str, error: str | None = None):
    db.add(UploadRecord(object_type="game_data", filename=filename[:255], file_size=size, result=result, error_message=error, operator=operator))
    db.commit()


@router.get("/game-data", response_model=ApiResponse[PageData[GameDataOut]])
def list_game_data(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), keyword: str | None = None,
    category: str | None = None, status_filter: str | None = Query(None, alias="status"),
    sort_by: str = "created_at", sort_order: str = "desc", db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    stmt = select(GameData)
    if keyword:
        pattern = f"%{keyword}%"
        stmt = stmt.where(or_(GameData.name.ilike(pattern), GameData.key.ilike(pattern), GameData.description.ilike(pattern)))
    if category: stmt = stmt.where(GameData.category == category)
    if status_filter: stmt = stmt.where(GameData.status == status_filter)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    columns = {"created_at": GameData.created_at, "updated_at": GameData.updated_at, "name": GameData.name, "version": GameData.version, "file_size": GameData.file_size}
    column = columns.get(sort_by, GameData.created_at)
    stmt = stmt.order_by(desc(column) if sort_order == "desc" else asc(column)).offset((page - 1) * page_size).limit(page_size)
    return {"data": {"items": list(db.scalars(stmt)), "page": page, "page_size": page_size, "total": total}}


@router.post("/game-data/upload", response_model=ApiResponse[GameDataOut], status_code=201)
async def upload_game_data(
    file: UploadFile = File(...), key: str = Form(..., min_length=1, max_length=120), name: str = Form(..., min_length=1, max_length=200),
    category: str = Form(...), version: str = Form(..., min_length=1, max_length=50), description: str | None = Form(None),
    db: Session = Depends(get_db), user: AdminUser = Depends(get_current_admin),
):
    filename, raw_size = file.filename or "未知文件", 0
    storage_key = None
    try:
        filename, extension = safe_filename(file)
        if extension not in DATA_EXTENSIONS: raise HTTPException(400, "游戏数据仅支持 JSON 或 CSV")
        if category not in CATEGORIES: raise HTTPException(400, "游戏数据分类不合法")
        if db.scalar(select(GameData.id).where(GameData.key == key.strip(), GameData.version == version.strip())):
            raise HTTPException(409, "相同 key 和 version 已存在")
        raw = await file.read()
        raw_size = len(raw)
        if raw_size > storage_service.max_bytes: raise HTTPException(413, "文件超过大小限制")
        parsed = parse_game_data(raw, extension)
        await file.seek(0)
        storage_key, raw_size, sha256 = storage_service.save(file.file, extension)
        item = GameData(key=key.strip(), name=name.strip(), category=category, version=version.strip(), description=description,
                        format=extension, original_filename=filename, storage_key=storage_key, file_size=raw_size, sha256=sha256, parsed_content=parsed)
        db.add(item); db.commit(); db.refresh(item)
        add_upload_record(db, filename, raw_size, "success", user.username)
        return {"data": item, "message": "上传成功"}
    except HTTPException as exc:
        if storage_key: storage_service.delete(storage_key)
        db.rollback(); add_upload_record(db, filename, raw_size, "failed", user.username, str(exc.detail)); raise
    except (ValueError, IntegrityError) as exc:
        if storage_key: storage_service.delete(storage_key)
        db.rollback(); message = str(exc) if isinstance(exc, ValueError) else "相同 key 和 version 已存在"
        add_upload_record(db, filename, raw_size, "failed", user.username, message)
        raise HTTPException(400, message) from exc


@router.get("/game-data/{item_id}", response_model=ApiResponse[GameDataOut])
def get_game_data(item_id: int, db: Session = Depends(get_db), _: AdminUser = Depends(get_current_admin)):
    item = db.get(GameData, item_id)
    if not item: raise HTTPException(404, "游戏数据不存在")
    return {"data": item}


@router.get("/game-data/{item_id}/download")
def download_game_data(item_id: int, db: Session = Depends(get_db), _: AdminUser = Depends(get_current_admin)):
    item = db.get(GameData, item_id)
    if not item: raise HTTPException(404, "游戏数据不存在")
    return storage_service.get_download_response(item.storage_key, item.original_filename, "application/json" if item.format == "json" else "text/csv")


@router.patch("/game-data/{item_id}/activate", response_model=ApiResponse[GameDataOut])
def activate_game_data(item_id: int, db: Session = Depends(get_db), _: AdminUser = Depends(get_current_admin)):
    item = db.get(GameData, item_id)
    if not item: raise HTTPException(404, "游戏数据不存在")
    db.execute(update(GameData).where(GameData.key == item.key, GameData.id != item.id, GameData.status == "active").values(status="archived"))
    item.status = "active"; db.commit(); db.refresh(item)
    return {"data": item, "message": "已设为当前生效版本"}


@router.delete("/game-data/{item_id}", response_model=ApiResponse[dict])
def delete_game_data(item_id: int, force: bool = False, db: Session = Depends(get_db), _: AdminUser = Depends(get_current_admin)):
    item = db.get(GameData, item_id)
    if not item: raise HTTPException(404, "游戏数据不存在")
    if item.status == "active" and not force: raise HTTPException(409, "生效中的数据需要二次确认")
    key = item.storage_key; db.delete(item); db.commit(); storage_service.delete(key)
    return {"data": {}, "message": "删除成功"}


@router.get("/runtime/game-data/{key}", response_model=ApiResponse[dict | list])
def runtime_game_data(key: str, db: Session = Depends(get_db)):
    item = db.scalar(select(GameData).where(GameData.key == key, GameData.status == "active").order_by(GameData.updated_at.desc()))
    if not item: raise HTTPException(404, "未找到当前生效的游戏数据")
    return {"data": item.parsed_content}
