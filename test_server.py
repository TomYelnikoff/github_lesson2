import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path

from server import create_server


class TaskApiTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.database = Path(self.directory.name) / "test.db"
        self.start_server()

    def start_server(self):
        self.server = create_server(self.database, port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def stop_server(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()

    def tearDown(self):
        self.stop_server()
        self.directory.cleanup()

    def request(self, method, path, body=None):
        connection = http.client.HTTPConnection(*self.server.server_address)
        headers = {"Content-Type": "application/json"}
        connection.request(method, path, json.dumps(body) if body is not None else None, headers)
        response = connection.getresponse()
        result = (response.status, json.loads(response.read()))
        connection.close()
        return result

    def test_create_toggle_and_persist(self):
        self.assertEqual(self.request("GET", "/api/tasks"), (200, []))
        status, task = self.request("POST", "/api/tasks", {"title": "  Buy milk  "})
        self.assertEqual(status, 201)
        self.assertEqual(task["title"], "Buy milk")
        self.assertFalse(task["done"])
        path = f"/api/tasks/{task['id']}"
        self.assertTrue(self.request("PATCH", path, {"done": True})[1]["done"])

        self.stop_server()
        self.start_server()
        self.assertEqual(self.request("GET", "/api/tasks")[1][0]["done"], True)
        self.assertFalse(self.request("PATCH", path, {"done": False})[1]["done"])

    def test_invalid_input_and_missing_task(self):
        for title in ("", "  ", "x" * 201, 123):
            self.assertEqual(self.request("POST", "/api/tasks", {"title": title})[0], 400)
        self.assertEqual(self.request("PATCH", "/api/tasks/1", {"done": 1})[0], 400)
        self.assertEqual(self.request("PATCH", "/api/tasks/999", {"done": True})[0], 404)
        self.assertEqual(self.request("GET", "/api/missing")[0], 404)


if __name__ == "__main__":
    unittest.main()
