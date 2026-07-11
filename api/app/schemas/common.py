from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    data: T
    message: str = "success"


class PageData(BaseModel, Generic[T]):
    items: list[T]
    page: int
    page_size: int
    total: int

