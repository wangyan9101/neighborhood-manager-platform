import base64
import hashlib
import json
from pathlib import Path

from sqlalchemy import select

from app.core.config import settings
from app.db.session import SessionLocal
from app.models import GameAsset, GameData

DATA = [
    ("facility.elevator", "电梯设施配置", "facility", {"development_data": True, "capacity": 13, "maintenance_cycle_days": 30}),
    ("facility.parking", "停车场设施配置", "facility", {"development_data": True, "spaces": 260, "hourly_fee": 5}),
    ("facility.locker", "快递柜设施配置", "facility", {"development_data": True, "cells": 80}),
    ("event.complaint.noise", "噪音投诉事件配置", "event", {"development_data": True, "priority": 2, "deadline_hours": 24}),
    ("balance.budget", "预算平衡配置", "balance", {"development_data": True, "starting_budget": 200000}),
]
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")


def main():
    if settings.app_env != "development":
        raise SystemExit("种子数据仅允许在 APP_ENV=development 时创建")
    settings.storage_root.mkdir(parents=True, exist_ok=True)
    with SessionLocal() as db:
        for key, name, category, content in DATA:
            if db.scalar(select(GameData.id).where(GameData.key == key, GameData.version == "dev-1")): continue
            raw = json.dumps(content, ensure_ascii=False, indent=2).encode()
            storage_key = f"seed-{key.replace('.', '-')}.json"; (settings.storage_root / storage_key).write_bytes(raw)
            db.add(GameData(key=key, name=f"{name}（开发数据）", category=category, version="dev-1", description="仅用于开发环境的示例数据", format="json", status="active", original_filename=f"{key}.json", storage_key=storage_key, file_size=len(raw), sha256=hashlib.sha256(raw).hexdigest(), parsed_content=content))
        for key, name in [("asset.dev.community-icon", "社区图标（开发数据）"), ("asset.dev.facility-icon", "设施图标（开发数据）")]:
            if db.scalar(select(GameAsset.id).where(GameAsset.key == key, GameAsset.version == "dev-1")): continue
            storage_key = f"seed-{key.replace('.', '-')}.png"; (settings.storage_root / storage_key).write_bytes(PNG)
            db.add(GameAsset(key=key, name=name, category="ui", version="dev-1", description="仅用于开发环境的示例资源", tags=["开发数据"], asset_type="image", original_filename=f"{key}.png", storage_key=storage_key, mime_type="image/png", file_extension="png", file_size=len(PNG), sha256=hashlib.sha256(PNG).hexdigest(), status="active"))
        db.commit()
    print("开发种子数据创建完成")


if __name__ == "__main__": main()
