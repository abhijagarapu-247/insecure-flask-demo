import os
import sqlite3

from flask import Flask, g, redirect, render_template, request, session, url_for

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "insecure_demo.db")

app = Flask(__name__)
# Intentionally hard-coded. Do not do this in a real application.
app.secret_key = "insecure-demo-secret-key"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """
    )

    if db.execute("SELECT COUNT(*) AS count FROM users").fetchone()["count"] == 0:
        # Plain-text passwords are part of the deliberately insecure design.
        db.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            ("admin", "admin123"),
        )

    if db.execute("SELECT COUNT(*) AS count FROM posts").fetchone()["count"] == 0:
        db.executemany(
            "INSERT INTO posts (title, body) VALUES (?, ?)",
            [
                (
                    "Welcome to the demo",
                    "This tiny app originally contained SQL injection and cross-site scripting bugs. This branch has them patched.",
                ),
                (
                    "Flask basics",
                    "Routes receive requests, templates render HTML, and SQLite stores the data.",
                ),
                (
                    "Search tips",
                    "Try searching for Flask, SQLite, or demo.",
                ),
            ],
        )

    db.commit()
    db.close()


init_db()


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    username = ""

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        db = get_db()

        # FIXED: parameterized query. User input can never change the
        # structure of the SQL statement, no matter what characters it contains.
        user = db.execute(
            "SELECT id, username FROM users WHERE username = ? AND password = ?",
            (username, password),
        ).fetchone()

        if user is not None:
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("index"))

        # FIXED: username is no longer marked |safe in the template, so
        # Jinja2's default autoescaping neutralizes any HTML/JS in it.
        error = "Invalid username or password for " + username

    return render_template("login.html", error=error, username=username)


@app.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("login"))

    query = request.args.get("q", "").strip()
    db = get_db()

    if query:
        # FIXED: parameterized LIKE query. The % wildcards are added to the
        # bound parameter value, not concatenated into the SQL string itself.
        like_pattern = f"%{query}%"
        posts = db.execute(
            "SELECT id, title, body FROM posts "
            "WHERE title LIKE ? OR body LIKE ? "
            "ORDER BY id",
            (like_pattern, like_pattern),
        ).fetchall()
    else:
        posts = db.execute(
            "SELECT id, title, body FROM posts ORDER BY id"
        ).fetchall()

    comments = db.execute(
        "SELECT id, author, body, created_at FROM comments ORDER BY id DESC"
    ).fetchall()

    return render_template(
        "index.html",
        query=query,
        posts=posts,
        comments=comments,
    )


@app.post("/comment")
def add_comment():
    if "user_id" not in session:
        return redirect(url_for("login"))

    body = request.form.get("body", "").strip()
    if body:
        author = session["username"]
        db = get_db()

        # FIXED: parameterized INSERT.
        db.execute(
            "INSERT INTO comments (author, body) VALUES (?, ?)",
            (author, body),
        )
        db.commit()

    return redirect(url_for("index"))


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5001"))
    app.run(host="127.0.0.1", port=port)
