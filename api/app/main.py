import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select

from app.api.v1 import auth, dashboard, game_assets, game_data, health, settings as settings_api, upload_records
from app.core.config import settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import AdminUser

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.app_env == "production" and (settings.jwt_secret == "change-me" or settings.admin_password == "change-me"):
        raise RuntimeError("生产环境必须配置安全的 ADMIN_PASSWORD 和 JWT_SECRET")
    with SessionLocal() as db:
        user = db.scalar(select(AdminUser).where(AdminUser.username == settings.admin_username))
        if not user:
            db.add(AdminUser(username=settings.admin_username, password_hash=hash_password(settings.admin_password)))
            db.commit()
    yield


app = FastAPI(title="小区经理统一后端", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

for router in (health.router, auth.router, dashboard.router, game_data.router, game_assets.router, upload_records.router, settings_api.router):
    app.include_router(router, prefix="/api/v1")


@app.exception_handler(HTTPException)
async def http_error(_: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"data": None, "message": str(exc.detail)})


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    first = exc.errors()[0] if exc.errors() else {}
    field = ".".join(str(x) for x in first.get("loc", [])[1:])
    return JSONResponse(status_code=422, content={"data": None, "message": f"请求参数错误：{field or '未知字段'}"})


@app.exception_handler(Exception)
async def unexpected_error(_: Request, exc: Exception):
    logger.exception("Unhandled error", exc_info=exc)
    return JSONResponse(status_code=500, content={"data": None, "message": "服务器内部错误"})
