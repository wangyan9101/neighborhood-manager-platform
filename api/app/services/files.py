import csv
import io
import json
import mimetypes
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

DATA_EXTENSIONS = {"json", "csv"}
ASSET_TYPES = {
    "png": "image", "jpg": "image", "jpeg": "image", "webp": "image",
    "mp3": "audio", "wav": "audio", "ogg": "audio",
    "json": "config", "csv": "config", "zip": "archive",
    "txt": "other", "pdf": "other",
}
MIME_BY_EXTENSION = {
    "png": {"image/png"}, "jpg": {"image/jpeg"}, "jpeg": {"image/jpeg"},
    "webp": {"image/webp"}, "mp3": {"audio/mpeg", "audio/mp3"},
    "wav": {"audio/wav", "audio/x-wav", "audio/wave"},
    "ogg": {"audio/ogg", "application/ogg"}, "json": {"application/json", "text/json"},
    "csv": {"text/csv", "application/csv", "application/vnd.ms-excel", "text/plain"},
    "zip": {"application/zip", "application/x-zip-compressed"}, "txt": {"text/plain"},
    "pdf": {"application/pdf"},
}


def safe_filename(upload: UploadFile) -> tuple[str, str]:
    raw = upload.filename or ""
    if not raw or raw != Path(raw).name or "/" in raw or "\\" in raw or ".." in raw:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "文件名不合法")
    extension = Path(raw).suffix.lower().lstrip(".")
    if not extension:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "文件缺少扩展名")
    return raw, extension


def sniff_extension(data: bytes) -> str | None:
    if data.startswith(b"\x89PNG\r\n\x1a\n"): return "png"
    if data.startswith(b"\xff\xd8\xff"): return "jpg"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP": return "webp"
    if data.startswith(b"RIFF") and data[8:12] == b"WAVE": return "wav"
    if data.startswith(b"OggS"): return "ogg"
    if data.startswith((b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")): return "zip"
    if data.startswith(b"%PDF-"): return "pdf"
    if data.startswith(b"ID3") or (len(data) > 1 and data[0] == 0xFF and data[1] & 0xE0 == 0xE0): return "mp3"
    return None


async def validate_asset_upload(upload: UploadFile) -> tuple[str, str, str]:
    filename, extension = safe_filename(upload)
    if extension not in ASSET_TYPES:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "不允许上传该文件类型")
    head = await upload.read(512)
    await upload.seek(0)
    if head.startswith((b"MZ", b"\x7fELF", b"\xfe\xed\xfa", b"\xcf\xfa\xed\xfe")) or head.lstrip().startswith(b"#!"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "不允许上传可执行脚本或程序")
    detected = sniff_extension(head)
    if extension in {"jpg", "jpeg"}:
        if detected != "jpg":
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "文件内容与扩展名不匹配")
    elif extension not in {"json", "csv", "txt"} and detected != extension:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "文件内容与扩展名不匹配")
    supplied = (upload.content_type or "").split(";")[0].lower()
    if supplied and supplied != "application/octet-stream" and supplied not in MIME_BY_EXTENSION[extension]:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "MIME 类型与扩展名不匹配")
    mime = supplied if supplied and supplied != "application/octet-stream" else (mimetypes.guess_type(filename)[0] or "application/octet-stream")
    return extension, ASSET_TYPES[extension], mime


def parse_game_data(raw: bytes, extension: str) -> dict | list:
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "文件必须使用 UTF-8 编码") from exc
    if extension == "json":
        try:
            value = json.loads(text)
        except json.JSONDecodeError as exc:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"JSON 格式错误：第 {exc.lineno} 行") from exc
        if not isinstance(value, (dict, list)):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "JSON 顶层必须是对象或数组")
        return value
    try:
        rows = list(csv.DictReader(io.StringIO(text)))
    except csv.Error as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "CSV 格式错误") from exc
    if not rows or not rows[0].keys() or any(not header for header in rows[0].keys()):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "CSV 必须包含有效表头和至少一行数据")
    return {"headers": list(rows[0].keys()), "rows": rows}
