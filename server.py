import json
import sqlite3
from contextlib import closing
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "tasks.db"
MAX_BODY_SIZE = 4096


def connect(database):
    connection = sqlite3.connect(database, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(database):
    with closing(connect(database)) as connection, connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1))
            )"""
        )


def serialize(row):
    return {"id": row["id"], "title": row["title"], "done": bool(row["done"])}


class TaskHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, database, **kwargs):
        self.database = database
        super().__init__(*args, directory=str(ROOT / "dist"), **kwargs)

    def respond_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY_SIZE:
                raise ValueError
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError
            return data
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            self.respond_json(400, {"error": "Provide a valid JSON object."})
            return None

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/tasks":
            with closing(connect(self.database)) as connection:
                rows = connection.execute(
                    "SELECT id, title, done FROM tasks ORDER BY id"
                ).fetchall()
            self.respond_json(200, [serialize(row) for row in rows])
        elif path == "/api" or path.startswith("/api/"):
            self.respond_json(404, {"error": "Not found."})
        else:
            super().do_GET()

    def do_POST(self):
        if urlsplit(self.path).path != "/api/tasks":
            self.respond_json(404, {"error": "Not found."})
            return
        data = self.read_json()
        if data is None:
            return
        title = data.get("title")
        if not isinstance(title, str) or not title.strip() or len(title.strip()) > 200:
            self.respond_json(400, {"error": "Task title must be between 1 and 200 characters."})
            return
        title = title.strip()
        with closing(connect(self.database)) as connection, connection:
            cursor = connection.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
            task_id = cursor.lastrowid
        self.respond_json(201, {"id": task_id, "title": title, "done": False})

    def do_PATCH(self):
        path = urlsplit(self.path).path
        prefix = "/api/tasks/"
        task_id = path[len(prefix):] if path.startswith(prefix) else ""
        if not task_id.isascii() or not task_id.isdigit() or len(task_id) > 18:
            self.respond_json(404, {"error": "Not found."})
            return
        data = self.read_json()
        if data is None:
            return
        if not isinstance(data.get("done"), bool):
            self.respond_json(400, {"error": "Provide a true or false done value."})
            return
        with closing(connect(self.database)) as connection, connection:
            cursor = connection.execute(
                "UPDATE tasks SET done = ? WHERE id = ?", (int(data["done"]), int(task_id))
            )
            if cursor.rowcount == 0:
                self.respond_json(404, {"error": "Task not found."})
                return
            row = connection.execute(
                "SELECT id, title, done FROM tasks WHERE id = ?", (int(task_id),)
            ).fetchone()
        self.respond_json(200, serialize(row))


def create_server(database=DATABASE, port=8000):
    init_db(database)
    handler = partial(TaskHandler, database=database)
    return ThreadingHTTPServer(("127.0.0.1", port), handler)


if __name__ == "__main__":
    server = create_server()
    print("Task list server running at http://127.0.0.1:8000", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server.")
    finally:
        server.server_close()
