import sys
from pathlib import Path
from werkzeug.security import generate_password_hash


PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

import pytest
import base
import app

@pytest.mark.parametrize(["title", "category", "intro", "text"], [
    ("aaa", "учёба", "aaa", "a" * 10),
    ("a" * 60, "жизнь", "a", "a" * 1000),
    ("aaa", "код", "a" * 150, "a" * 130),
])
def test_validation_success(title, category, intro, text):
    post = {
        "title": title,
        "category": category,
        "intro": intro,
        "text": text
    }
    errors = app.validation(post)
    assert not errors

@pytest.mark.parametrize(["title", "category", "intro", "text"], [
    ("aa", "учёба", "aaa", "a" * 10),
    ("a" * 61, "жизнь", "a", "a" * 1000),
    ("aaa", "кд", "a" * 150, "a" * 130),
    ("aaa", "код", "a" * 151, "a" * 130),
    ("aaa", "код", "a" * 150, "a" * 9),
    ("", "код", "a" * 150, "a" * 130),
    ("aaa", "код", "", "a" * 130),
    ("aaa", "код", "a" * 150, ""),
])
def test_validation_errors(title, category, intro, text):
    post = {
        "title": title,
        "category": category,
        "intro": intro,
        "text": text
    }
    errors = app.validation(post)
    assert errors

def test_get_post_success_err(app):
    base.create_user("test", generate_password_hash("test"))
    user_id = base.get_user("test")["id"]
    post_id = base.create_post("test_title", "учёба", "test_intro", "test_text", user_id)
    post = base.get_post(post_id)
    assert post is not None
    assert post["title"] == "test_title"
    assert base.get_post(999999) is None

def test_get_posts_login(app):
    posts = base.get_posts("", "", "", 1)
    assert len(posts) == 1
    assert posts[0]["title"] == "Пост1"

def test_get_categories(app):
    categories = base.get_categories()
    assert isinstance(categories, list)
    assert len(categories) == 3
