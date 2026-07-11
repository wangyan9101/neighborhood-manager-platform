import os
import shutil
from pathlib import Path

os.environ.update({
    "APP_ENV": "test", "DATABASE_URL": "sqlite:///./data/test.db", "STORAGE_ROOT": "./storage/test",
    "MAX_UPLOAD_SIZE_MB": "1", "ADMIN_USERNAME": "tester", "ADMIN_PASSWORD": "safe-test-password", "JWT_SECRET": "test-secret-not-for-production",
})

import pytest
from fastapi.testclient import TestClient

from app.db.session import Base, engine
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def database():
    Path("data").mkdir(exist_ok=True); shutil.rmtree("storage/test", ignore_errors=True); Path("storage/test").mkdir(parents=True)
    Base.metadata.drop_all(engine); Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine); engine.dispose(); Path("data/test.db").unlink(missing_ok=True); shutil.rmtree("storage/test", ignore_errors=True)


@pytest.fixture()
def client():
    with TestClient(app) as value: yield value


@pytest.fixture()
def auth(client):
    response = client.post("/api/v1/auth/login", json={"username": "tester", "password": "safe-test-password"})
    return {"Authorization": f"Bearer {response.json()['data']['access_token']}"}
