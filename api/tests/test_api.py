import io
import json
from pathlib import Path


def data_form(key="facility.test", version="1.0.0"):
    return {"key": key, "name": "测试设施", "category": "facility", "version": version, "description": "测试"}


def asset_form(key="asset.test", version="1.0.0"):
    return {"key": key, "name": "测试图片", "category": "ui", "version": version, "tags": "测试,图标", "description": "测试"}


def test_health(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200 and response.json()["data"]["status"] == "ok"


def test_login_success_and_failure(client):
    assert client.post("/api/v1/auth/login", json={"username": "tester", "password": "safe-test-password"}).status_code == 200
    response = client.post("/api/v1/auth/login", json={"username": "tester", "password": "wrong"})
    assert response.status_code == 401 and "错误" in response.json()["message"]


def test_json_upload_list_activate_runtime_download(client, auth):
    content = json.dumps({"capacity": 10}).encode()
    response = client.post("/api/v1/game-data/upload", headers=auth, data=data_form(), files={"file": ("facility.json", content, "application/json")})
    assert response.status_code == 201
    item = response.json()["data"]
    assert Path("storage/test", item["storage_key"]).exists()
    listing = client.get("/api/v1/game-data", headers=auth)
    assert listing.status_code == 200 and listing.json()["data"]["total"] >= 1
    assert client.get(f"/api/v1/game-data/{item['id']}/download", headers=auth).content == content
    assert client.patch(f"/api/v1/game-data/{item['id']}/activate", headers=auth).status_code == 200
    runtime = client.get("/api/v1/runtime/game-data/facility.test")
    assert runtime.json()["data"] == {"capacity": 10}


def test_invalid_json_and_extension(client, auth):
    bad = client.post("/api/v1/game-data/upload", headers=auth, data=data_form("bad.json"), files={"file": ("bad.json", b"{oops", "application/json")})
    assert bad.status_code == 400
    exe = client.post("/api/v1/game-assets/upload", headers=auth, data=asset_form("asset.exe"), files={"file": ("bad.exe", b"MZ", "application/octet-stream")})
    assert exe.status_code == 400 and "不允许" in exe.json()["message"]
    disguised = client.post("/api/v1/game-assets/upload", headers=auth, data=asset_form("asset.disguised"), files={"file": ("fake.txt", b"MZ executable", "text/plain")})
    assert disguised.status_code == 400 and "可执行" in disguised.json()["message"]


def test_upload_size_limit(client, auth):
    response = client.post("/api/v1/game-assets/upload", headers=auth, data=asset_form("asset.large"), files={"file": ("large.txt", b"a" * (1024 * 1024 + 1), "text/plain")})
    assert response.status_code == 400 and "超过" in response.json()["message"]


def test_path_traversal_filename(client, auth):
    response = client.post("/api/v1/game-data/upload", headers=auth, data=data_form("path.test"), files={"file": ("../evil.json", b"{}", "application/json")})
    assert response.status_code == 400
    assert not Path("evil.json").exists()


def test_asset_list_download_delete_removes_file(client, auth):
    png = b"\x89PNG\r\n\x1a\n" + b"valid-test-payload"
    response = client.post("/api/v1/game-assets/upload", headers=auth, data=asset_form("asset.delete"), files={"file": ("image.png", png, "image/png")})
    assert response.status_code == 201
    item = response.json()["data"]; stored = Path("storage/test", item["storage_key"])
    assert stored.exists()
    listing = client.get("/api/v1/game-assets", headers=auth)
    assert listing.status_code == 200 and listing.json()["data"]["total"] >= 1
    assert client.get(f"/api/v1/game-assets/{item['id']}/download", headers=auth).content == png
    assert client.delete(f"/api/v1/game-assets/{item['id']}", headers=auth).status_code == 200
    assert not stored.exists()


def test_upload_records_written(client, auth):
    response = client.get("/api/v1/upload-records", headers=auth)
    assert response.status_code == 200
    assert {item["result"] for item in response.json()["data"]["items"]} >= {"success", "failed"}
