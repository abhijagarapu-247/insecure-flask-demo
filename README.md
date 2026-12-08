# Insecure Flask Demo

> **Warning:** This app is intentionally vulnerable. It is for local, educational
> use only. Do not deploy it, expose it to a network, or use it with real data.

A small Flask app with:

- A login page
- A post search box
- A comment form

It deliberately contains SQL injection and cross-site scripting (XSS).

## Vulnerabilities

1. **SQL injection in login** — the username and password are concatenated
   directly into the `SELECT` statement.
2. **SQL injection in search** — the search term is concatenated into a `LIKE`
   query.
3. **SQL injection in comments** — the comment body is concatenated into an
   `INSERT` statement.
4. **Reflected XSS** — the failed-login message and search term are rendered
   with Jinja's `|safe` filter.
5. **Stored XSS** — comments are rendered with `|safe`.
6. **Plain-text passwords** — the seeded account stores `admin123` as-is.
7. **Hard-coded secret key** — `app.secret_key` is committed in source.

## Run it

```bash
cd insecure-flask-demo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5001>.

If port 5001 is busy, run `PORT=5050 python app.py` and open
<http://127.0.0.1:5050>. On macOS, port 5000 is commonly occupied by the
AirPlay Receiver, so the app defaults to 5001.

Demo account:

- Username: `admin`
- Password: `admin123`

The SQLite database (`insecure_demo.db`) is created automatically on first run.

## What "insecure" looks like

Login query:

```python
query = (
    "SELECT id, username FROM users "
    "WHERE username = '" + username + "' "
    "AND password = '" + password + "'"
)
```

Unescaped template output:

```jinja
<p>Results for: <strong>{{ query|safe }}</strong></p>
```

## How to fix it

- Use parameterized SQL queries:

  ```python
  db.execute(
      "SELECT id, username FROM users WHERE username = ? AND password = ?",
      (username, password),
  )
  ```

- Remove `|safe` and let Jinja autoescape user input.
- Store passwords with a real password hash (for example, `werkzeug.security`
  or `argon2-cffi`), never plain text.
- Load the secret key from an environment variable.
- Add CSRF protection and server-side validation for forms.
- Run with `debug=False` and do not expose the development server.

For a safe reference, see the
[Flask security docs](https://flask.palletsprojects.com/en/stable/security/) and
the [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html).
