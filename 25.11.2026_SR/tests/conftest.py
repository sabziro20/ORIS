import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

import base
from app import app as flask_app
import pytest
from werkzeug.security import generate_password_hash


@pytest.fixture
def app(tmp_path, monkeypatch):
    new_path = tmp_path / "test.db"
    monkeypatch.setattr(base, "NAME_DB", new_path)
    flask_app.config["TESTING"] = True
    flask_app.config["SECRET_KEY"] = "test-key"
    base.init_db()
    base.create_user("Denis", generate_password_hash("2007"))
    base.create_user("Amir", generate_password_hash("123321"))
    base.create_post("Пост1", "учёба", "интро1", "текст1", 1)
    base.create_post("Пост2", "жизнь", "интро2", "текст2", 2)
    yield flask_app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def denis_client(client):
    with client.session_transaction() as sess:
        sess["user_id"] = 1
    return client