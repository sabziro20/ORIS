from flask import Flask, render_template, request, redirect, url_for
from db import get_db, init_db

app = Flask(__name__)


@app.route("/")
def index():
    with get_db() as conn:
        items = conn.execute("""
            SELECT items.id, items.name, items.quantity, categories.name AS category_name
            FROM items
            JOIN categories ON items.category_id = categories.id
            ORDER BY items.id DESC
        """).fetchall()

    return render_template("index.html", items=items)


@app.route("/items/<int:item_id>")
def detail(item_id):
    with get_db() as conn:
        item = conn.execute("""
            SELECT items.id, items.name, items.quantity, categories.name AS category_name
            FROM items
            JOIN categories ON items.category_id = categories.id
            WHERE items.id = ?
        """, (item_id,)).fetchone()

    if item is None:
        return "Товар не найден", 404

    return render_template("detail.html", item=item)


@app.route("/items/add", methods=["GET", "POST"])
def add_item():
    with get_db() as conn:
        categories = conn.execute("SELECT * FROM categories").fetchall()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        quantity = request.form.get("quantity", "").strip()
        category_id = request.form.get("category_id", "").strip()

        errors = []
        if not name:
            errors.append("Укажите название товара")
        if not quantity:
            errors.append("Укажите количество")
        if not category_id.isdigit():
            errors.append("Выберите категорию")

        if errors:
            return render_template(
                "add.html",
                errors=errors,
                name=name,
                quantity=quantity,
                category_id=category_id,
                categories=categories,
            )

        with get_db() as conn:
            cat = conn.execute("SELECT id FROM categories WHERE id = ?", (int(category_id),)).fetchone()
            if cat is None:
                return render_template(
                    "add.html",
                    errors=["Выбранная категория не существует"],
                    name=name,
                    quantity=quantity,
                    categories=categories,
                )

            conn.execute(
                "INSERT INTO items (name, quantity, category_id, user_id) VALUES (?, ?, ?, ?)",
                (name, quantity, int(category_id), None),
            )

        return redirect(url_for("index"))

    return render_template("add.html", categories=categories)


@app.route("/items/<int:item_id>/edit", methods=["GET", "POST"])
def edit_item(item_id):
    with get_db() as conn:
        item = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        categories = conn.execute("SELECT * FROM categories").fetchall()

    if item is None:
        return "Товар не найден", 404

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        quantity = request.form.get("quantity", "").strip()
        category_id = request.form.get("category_id", "").strip()

        errors = []
        if not name:
            errors.append("Укажите название товара")
        if not quantity:
            errors.append("Укажите количество")
        if not category_id.isdigit():
            errors.append("Выберите категорию")

        if errors:
            return render_template(
                "edit.html",
                errors=errors,
                item=item,
                name=name,
                quantity=quantity,
                category_id=int(category_id) if category_id.isdigit() else item["category_id"],
                categories=categories,
            )

        with get_db() as conn:
            cat = conn.execute("SELECT id FROM categories WHERE id = ?", (int(category_id),)).fetchone()
            if cat is None:
                return render_template(
                    "edit.html",
                    errors=["Выбранная категория не существует"],
                    item=item,
                    name=name,
                    quantity=quantity,
                    category_id=item["category_id"],
                    categories=categories,
                )

            conn.execute(
                "UPDATE items SET name = ?, quantity = ?, category_id = ? WHERE id = ?",
                (name, quantity, int(category_id), item_id),
            )

        return redirect(url_for("detail", item_id=item_id))

    return render_template(
        "edit.html",
        item=item,
        name=item["name"],
        quantity=item["quantity"],
        category_id=item["category_id"],
        categories=categories,
    )


@app.route("/items/<int:item_id>/delete", methods=["POST"])
def delete_item(item_id):
    with get_db() as conn:
        cursor = conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        if cursor.rowcount == 0:
            return "Товар не найден", 404

    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)