"""Optional HTTP smoke tests. Use only the service dependencies and stdlib."""
from http.client import HTTPConnection
from importlib.util import find_spec
import json
from pathlib import Path
import socket
import tempfile
from threading import Thread
import time
import unittest

from dashboard import history, save


@unittest.skipUnless(find_spec("fastapi") and find_spec("uvicorn"),
                     "optional service requires requirements.txt")
class ApiTests(unittest.TestCase):
    def setUp(self):
        import uvicorn
        from api import create_app

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Path(directory.name) / "history.sqlite3"
        listener = socket.socket()
        self.addCleanup(listener.close)
        listener.bind(("127.0.0.1", 0))
        self.address = listener.getsockname()
        config = uvicorn.Config(create_app(self.db), log_level="error", lifespan="on")
        self.server = uvicorn.Server(config)
        self.thread = Thread(target=self.server.run, kwargs={"sockets": [listener]}, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)
        deadline = time.monotonic() + 10
        while not self.server.started:
            if not self.thread.is_alive() or time.monotonic() >= deadline:
                self.fail("Uvicorn did not complete application startup")
            time.sleep(0.02)

    def stop_server(self):
        self.server.should_exit = True
        self.thread.join(timeout=5)
        self.assertFalse(self.thread.is_alive(), "Uvicorn did not shut down")

    def request(self, path, method="GET", status=200):
        connection = HTTPConnection(*self.address, timeout=5)
        try:
            connection.request(method, path)
            response = connection.getresponse()
            self.assertEqual(response.status, status)
            body = response.read().decode("utf-8")
            if path == "/":
                self.assertEqual(response.headers.get_content_type(), "text/html")
                return body
            self.assertEqual(response.headers.get_content_type(), "application/json")
            return json.loads(body)
        finally:
            connection.close()

    def test_startup_serves_dashboard_and_read_only_history(self):
        self.assertEqual(self.request("/health"), {"status": "ok", "runs": 2})
        rows = self.request("/api/runs")
        self.assertEqual(rows, history(self.db))
        self.assertEqual([row["result"]["decision"] for row in rows], ["PASS", "BLOCK"])
        page = self.request("/")
        self.assertEqual(page, self.db.with_name("index.html").read_text(encoding="utf-8"))
        self.assertIn("Working copy", page)
        for row in rows:
            self.assertIn(row["label"], page)
        self.request("/api/runs", method="POST", status=405)
        self.assertEqual(self.request("/api/runs"), rows)

    def test_health_counts_runs_beyond_the_recent_page(self):
        result = history(self.db)[0]["result"]
        for number in range(19):
            save(self.db, f"Example {number}", result)
        self.assertEqual(self.request("/health"), {"status": "ok", "runs": 21})
        rows = self.request("/api/runs")
        self.assertEqual(len(rows), 20)
        self.assertEqual(rows[0]["label"], "Example 18")
