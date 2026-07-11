from fastapi import APIRouter

from app.schemas.common import ApiResponse

router = APIRouter(tags=["健康检查"])


@router.get("/health", response_model=ApiResponse[dict])
def health():
    return {"data": {"status": "ok"}}

