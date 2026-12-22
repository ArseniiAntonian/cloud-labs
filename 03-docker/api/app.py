import psycopg
from flask import Flask, request
from psycopg.rows import dict_row

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096


@app.get("/tasks")
def list_tasks():
    with psycopg.connect(row_factory=dict_row, connect_timeout=3) as db:
        return db.execute(
            "SELECT id, title FROM tasks ORDER BY id DESC LIMIT 100"
        ).fetchall()


@app.post("/tasks")
def create_task():
    data = request.get_json()
    title = data.get("title") if isinstance(data, dict) else None
    if (
        not isinstance(title, str)
        or not 1 <= len(title.strip()) <= 160
        or "\x00" in title
    ):
        return {"error": "Title must have 1 to 160 printable characters"}, 400
    with psycopg.connect(row_factory=dict_row, connect_timeout=3) as db:
        row = db.execute(
            "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title",
            (title.strip(),),
        ).fetchone()
    return row, 201


@app.errorhandler(psycopg.OperationalError)
def unavailable(error):
    return {"error": "Database unavailable"}, 503
