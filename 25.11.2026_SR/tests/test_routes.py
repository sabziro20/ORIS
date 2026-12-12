import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

import base


def test_route_index_denis(denis_client):
    res = denis_client.get("/")
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert "Пост1" in html
    assert "Пост2" not in html

def test_route_index_guest(client):
    res = client.get("/")
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert "Пост1" in html
    assert "Пост2" in html

def test_route_create_post_denis(denis_client):
    res = denis_client.post("/posts/create", data = {
        "title": "test_title",
        "category": "учёба",
        "intro": "test_intro",
        "text": "test_textttttt"
    })
    assert res.status_code == 302
    assert "/posts/" in res.headers["Location"]

def test_route_create_post_guest(client):
    res = client.get("/posts/create")
    assert res.status_code == 302
    assert "/login" in res.headers["Location"]

def test_route_get_post_9999(client):
    res = client.get("/posts/9999")
    assert res.status_code == 404

def test_route_create_with_errors(denis_client):
    res = denis_client.post("/posts/create", data = {
        "title": "test_title",
        "category": "",
        "intro": "test_intro",
        "text": "test_text"
    })
    assert res.status_code == 200
    posts = base.get_posts("", "", "", 1)
    assert len(posts) == 1

def test_route_login_success(client):
    res = client.post("/login", data={
        "name": "Denis",
        "password": "2007"
    })
    assert res.status_code == 302
    create_post = client.get("/posts/create")
    assert create_post.status_code == 200

def test_route_edit_post(denis_client):
    res = denis_client.post("/edit/1", data = {
        "title": "Название изменили",
        "category": "код",
        "intro": "Интро изменили",
        "text": "Текст изменили"
    })
    assert res.status_code == 302
    assert res.headers["Location"].endswith("/")
    post = base.get_post(1)
    assert post["title"] == "Название изменили"
    assert post["category"] == "код"
    assert post["intro"] == "Интро изменили"
    assert post["text"] == "Текст изменили"

def test_route_edit_guest(client):
    res = client.post("/edit/1", data = {
        "title": "Название изменили",
        "category": "код",
        "intro": "Интро изменили",
        "text": "Текст изменили"
    })
    assert res.status_code == 403
