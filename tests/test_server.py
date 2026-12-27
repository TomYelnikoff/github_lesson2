import io
from unittest.mock import MagicMock, Mock, patch

import pytest

from server import MAX_BODY_SIZE, TaskHandler


@pytest.fixture
def handler():
def handler():
    instance = object.__new__(TaskHandler)
    instance.database = "unused.db"
    instance.respond_json = Mock()
    return instance


@pytest.fixture
def connection():
    instance = MagicMock()
    instance.__enter__.return_value = instance
    with patch("server.connect", return_value=instance):
        yield instance


@pytest.mark.parametrize(
    "body, length",
    [
        (b"", "0"),
        (b"{}", "-1"),
        (b"{}", str(MAX_BODY_SIZE + 1)),
        (b"{}", "invalid"),
        (b"{", "1"),
        (b"null", "4"),
        (b"[]", "2"),
        (b"\xff", "1"),
    ],
)
def test_read_json_rejects_invalid_input(handler, body, length):
    handler.headers = {"Content-Length": length}
    handler.rfile = io.BytesIO(body)

    result = handler.read_json()

    assert result is None
    handler.respond_json.assert_called_once_with(400, {"error": "Provide a valid JSON object."})


def test_read_json_accepts_object(handler):
    handler.headers = {"Content-Length": "14"}
    handler.rfile = io.BytesIO(b'{"done": true}')

    result = handler.read_json()

    assert result == {"done": True}
    handler.respond_json.assert_not_called()


@pytest.mark.parametrize("title", [None, "", "   ", 123, [], "x" * 201])
def test_create_rejects_invalid_title(handler, title):
    handler.path = "/api/tasks"
    handler.read_json = Mock(return_value={"title": title})

    with patch("server.connect") as connect:
        handler.do_POST()

    connect.assert_not_called()
    handler.respond_json.assert_called_once_with(
        400, {"error": "Task title must be between 1 and 200 characters."}
    )


@pytest.mark.parametrize("title, expected", [("  Task  ", "Task"), ("x" * 200, "x" * 200)])
def test_create_saves_trimmed_title(handler, connection, title, expected):
    handler.path = "/api/tasks"
    handler.read_json = Mock(return_value={"title": title})
    connection.execute.return_value.lastrowid = 7

    handler.do_POST()

    connection.execute.assert_called_once_with("INSERT INTO tasks (title) VALUES (?)", (expected,))
    handler.respond_json.assert_called_once_with(201, {"id": 7, "title": expected, "done": False})


@pytest.mark.parametrize("path", ["/api/tasks/", "/api/other", "/api/tasks/-1", "/api/tasks/１", "/api/tasks/" + "9" * 19])
def test_update_rejects_invalid_path(handler, path):
    handler.path = path
    handler.read_json = Mock()

    handler.do_PATCH()

    handler.read_json.assert_not_called()
    handler.respond_json.assert_called_once_with(404, {"error": "Not found."})


@pytest.mark.parametrize("data", [{}, {"done": None}, {"done": 1}, {"done": "true"}, {"done": []}])
def test_update_rejects_non_boolean_done(handler, data):
    handler.path = "/api/tasks/1"
    handler.read_json = Mock(return_value=data)

    with patch("server.connect") as connect:
        handler.do_PATCH()

    connect.assert_not_called()
    handler.respond_json.assert_called_once_with(400, {"error": "Provide a true or false done value."})


@pytest.mark.parametrize("done", [True, False])
def test_update_returns_saved_task(handler, connection, done):
    handler.path = "/api/tasks/4"
    handler.read_json = Mock(return_value={"done": done})
    connection.execute.side_effect = [
        Mock(rowcount=1),
        Mock(fetchone=Mock(return_value={"id": 4, "title": "Task", "done": int(done)})),
    ]

    handler.do_PATCH()

    assert connection.execute.call_args_list[0].args[1] == (int(done), 4)
    handler.respond_json.assert_called_once_with(200, {"id": 4, "title": "Task", "done": done})


def test_update_reports_missing_task(handler, connection):
    handler.path = "/api/tasks/99"
    handler.read_json = Mock(return_value={"done": True})
    connection.execute.return_value.rowcount = 0

    handler.do_PATCH()

    handler.respond_json.assert_called_once_with(404, {"error": "Task not found."})


def test_list_serializes_tasks(handler, connection):
    handler.path = "/api/tasks?view=all"
    connection.execute.return_value.fetchall.return_value = [
        {"id": 1, "title": "First", "done": 0},
        {"id": 2, "title": "Second", "done": 1},
    ]

    handler.do_GET()

    handler.respond_json.assert_called_once_with(200, [
        {"id": 1, "title": "First", "done": False},
        {"id": 2, "title": "Second", "done": True},
    ])


def test_get_unknown_api_route_reports_not_found(handler):
    handler.path = "/api/missing"

    handler.do_GET()

    handler.respond_json.assert_called_once_with(404, {"error": "Not found."})
