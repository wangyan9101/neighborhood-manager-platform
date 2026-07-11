from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, field_validator


class OrmUtcModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    @field_validator("created_at", "updated_at", mode="after", check_fields=False)
    @classmethod
    def ensure_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


class AdminOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str


class LoginIn(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: AdminOut


class GameDataOut(OrmUtcModel):
    id: int
    key: str
    name: str
    category: str
    version: str
    description: str | None
    format: str
    status: str
    original_filename: str
    storage_key: str
    file_size: int
    sha256: str
    parsed_content: dict | list
    created_at: datetime
    updated_at: datetime


class GameAssetOut(OrmUtcModel):
    id: int
    key: str
    name: str
    category: str
    version: str
    description: str | None
    tags: list[str]
    asset_type: str
    original_filename: str
    storage_key: str
    mime_type: str
    file_extension: str
    file_size: int
    sha256: str
    status: str
    created_at: datetime
    updated_at: datetime


class UploadRecordOut(OrmUtcModel):
    id: int
    object_type: str
    filename: str
    file_size: int
    result: str
    error_message: str | None
    operator: str
    created_at: datetime
