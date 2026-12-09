import sqlite3


NAME_DB = "blog.db"

def get_db():
    conn = sqlite3.connect(NAME_DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS categories(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL)
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS posts(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            intro TEXT NOT NULL,
            text TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        for cat in ["учёба", "жизнь", "код"]:
            conn.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", (cat,))

def get_categories():
    with get_db() as conn:
        rows = conn.execute("""SELECT name FROM categories""").fetchall()
        return [row["name"] for row in rows]

def get_posts(q, category, sort="new", user_id=None):
    par = []
    sorter = {
        "new": "posts.id DESC",
        "old": "posts.id ASC",
        "title": "posts.title ASC"
    }
    query = """
        SELECT posts.*,
            categories.name as category
        FROM posts
        JOIN categories ON categories.id = posts.category_id
        WHERE 1=1
        """
    if user_id is not None:
        query += " AND posts.user_id = ?"
        par.append(user_id)
    if q:
        query += " AND (LOWER(posts.title) LIKE ? OR LOWER(posts.intro) LIKE ?)"
        l = f"%{q.lower()}%"
        par.extend([l, l])
    if category:
        query += " AND categories.name = ?"
        par.append(category)
    query += f" ORDER BY {sorter.get(sort, 'posts.id ASC')}"
    with get_db() as conn:
        return conn.execute(query, par).fetchall()

def get_post(id):
    with get_db() as conn:
        return conn.execute("""
            SELECT
                posts.*,
                categories.name as category
            FROM posts
            JOIN categories ON posts.category_id = categories.id
            WHERE posts.id = ?
        """, (id, )).fetchone()

def delete_post(id):
    with get_db() as conn:
        conn.execute("""DELETE FROM posts WHERE id = ?""", (id,))

def edit_post(id, title, category, intro, text):
    with get_db() as conn:
        cat = conn.execute("""SELECT id FROM categories WHERE name = ?""", (category, )).fetchone()

        conn.execute("""
            UPDATE posts
            SET category_id = ?, intro = ?, text = ?, title = ?
            WHERE id = ?
        """, (cat['id'], intro, text, title, id))

def create_post(title, category, intro, text, user_id):
    with get_db() as conn:
        cat = conn.execute("""SELECT id FROM categories WHERE name = ?""", (category, )).fetchone()
        cur = conn.execute("""
            INSERT INTO posts
                (title, category_id, intro, text, user_id)
            VALUES (?, ?, ?, ?, ?)
        """, (title, cat["id"], intro, text, user_id))
        return cur.lastrowid

def create_user(name, password):
    with get_db() as conn:
        conn.execute("""INSERT INTO users (name, password) VALUES (?, ?)""", (name, password))

def get_user(name):
    with get_db() as conn:
        return conn.execute("""SELECT * FROM users WHERE name = ?""", (name, )).fetchone()