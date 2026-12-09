from flask import Flask, redirect, request, url_for, render_template, abort, flash, session
import base
from werkzeug.security import generate_password_hash, check_password_hash
from flask_session import Session

def find_post(id):
    return base.get_post(id)

def validation(post):
    categories = base.get_categories()
    errors = []
    if not post["title"]:
        errors.append("Заполните название")
    else:
        if not 3 <= len(post["title"]) <= 60:
            errors.append("Название должно быть от 3 до 60 символов")
    if post["category"] not in categories:
        errors.append("Категории должны быть строго из списка")
    if not post["intro"]:
        errors.append("Заполните анонс")
    else:
        if not len(post["intro"]) <= 150:
            errors.append("Длинна анонса должна быть до 150 символов")
    if not post["text"]:
        errors.append("Заполните основной текст")
    else:
        if not len(post["text"]) >= 10:
            errors.append("Длинна основного текста должна быть не менее 10 символов")
    return errors
app = Flask(__name__)
app.config["SECRET_KEY"] = "dev"
app.config["SESSION_TYPE"] = "filesystem"
Session(app)
@app.route("/")
def index():
    q = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "")
    sort = request.args.get("sort", "new")
    categories = base.get_categories()
    res = base.get_posts(q, category, sort, user_id=session.get("user_id"))
    return render_template("index.html", posts=res, q=q, category=category, sort=sort, categories = categories)

@app.route("/posts/<int:id>")
def detail(id):
    post = find_post(id)
    if post is None:
        abort(404)
    return render_template("detail.html", post=post)

@app.route("/posts/create", methods=["GET", "POST"])
def create():
    categories = base.get_categories()
    if "user_id" not in session:
        flash("Сначала войдите в аккаунт")
        return redirect(url_for("login"))
    if request.method == "POST":
        values = {
            "title": request.form.get("title", "").strip(),
            "category": request.form.get("category", "").strip(),
            "intro": request.form.get("intro", "").strip(),
            "text": request.form.get("text", "").strip()
        }
        errors = validation(values)
        if errors:
            return render_template("create.html", values=values, errors=errors, categories=categories)
        new_id = base.create_post(values["title"], values["category"], values["intro"], values["text"], session["user_id"])
        flash("Пост опубликован")
        return redirect(url_for("detail", id=new_id))
    empty = {"title": "", "category": "", "intro": "", "text": ""}
    return render_template("create.html", errors=[], values=empty, categories=categories)

@app.route("/edit/<int:id>", methods=["POST", "GET"])
def edit(id):
    post = find_post(id)
    categories = base.get_categories()
    if post is None:
        abort(404)
    if "user_id" not in session or post["user_id"] != session["user_id"]:
        abort(403)
    if request.method == "POST":
        edit_post = {
            "id": id,
            "title": request.form.get("title", "").strip(),
            "category": request.form.get("category", "").strip(),
            "intro": request.form.get("intro", "").strip(),
            "text": request.form.get("text", "").strip()
        }
        errors = validation(edit_post)
        if errors:
            return render_template("edit.html", errors=errors, post=edit_post, categories=categories)
        base.edit_post(edit_post["id"], edit_post["title"], edit_post["category"], edit_post["intro"], edit_post["text"])
        flash("Пост обновлён")
        return redirect(url_for("index"))
    return render_template("edit.html", errors=[], categories=categories, post=post)

@app.route("/delete/<int:id>" ,methods=["POST"])
def delete(id):
    post = find_post(id)
    if post is None:
        abort(404)
    if "user_id" not in session or post["user_id"] != session["user_id"]:
        abort(403)
    base.delete_post(id)
    flash("Пост удалён")
    return redirect(url_for("index"))

@app.errorhandler(404)
def not_found(error):
    return render_template("error.html"), 404

@app.errorhandler(403)
def forbidden(error):
    return render_template("error.html", message="403: Нет доступа"), 403

@app.route("/register", methods=["POST", "GET"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        password = request.form.get("password", "").strip()
        if not name or not password:
            flash("Введите логин и пароль")
            return render_template("register.html")
        if base.get_user(name) is not None:
            flash("Логин занят!")
            return render_template('register.html')
        password_hash = generate_password_hash(password)
        base.create_user(name, password_hash)
        flash("Вы успешно зарегистрировались")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["POST", "GET"])
def login():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        password = request.form.get("password", "").strip()
        user = base.get_user(name)

        if user is None or not check_password_hash(user["password"], password):
            flash("Неверный логин или пароль")
            return render_template("login.html")
        session["user_id"] = user["id"]
        session["username"] = user["name"]
        flash("Вы успешно вошли в свою учетную запись")
        return redirect(url_for("index"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Вы вышли из аккаунта")
    return redirect(url_for("index"))

if __name__ == "__main__":
    base.init_db()
    app.run(debug=True)

