"""HTTP integration tests using an isolated temporary database."""
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        api = create_app(str(Path(self.tmp.name) / "db.sqlite"), "v1.2.3", "test")
        self.client = TestClient(api)
        self.client.__enter__()
        self.addCleanup(self.client.__exit__, None, None, None)

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_version(self):
        self.assertEqual(
            self.client.get("/version").json(),
            {"version": "v1.2.3", "environment": "test"},
        )

    def test_lifecycle(self):
        res = self.client.post("/tasks", json={"title": "  Study CI  "})
        self.assertEqual(res.status_code, 201)
        task = res.json()
        self.assertEqual(task["title"], "Study CI")
        url = f"/tasks/{task['id']}"
        self.assertEqual(self.client.get(url).json(), task)
        self.assertEqual(self.client.get("/tasks").json(), [task])
        self.assertTrue(self.client.patch(url, json={"completed": True}).json()["completed"])
        self.assertEqual(self.client.patch(url, json={"title": "Done"}).json()["title"], "Done")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_bad_title(self):
        for title in ("", "  ", "x" * 201):
            with self.subTest(title=title):
                self.assertEqual(self.client.post("/tasks", json={"title": title}).status_code, 422)

    def test_bad_patch(self):
        task_id = self.client.post("/tasks", json={"title": "test"}).json()["id"]
        self.assertEqual(self.client.patch(f"/tasks/{task_id}", json={}).status_code, 422)

    def test_missing_task(self):
        self.assertEqual(self.client.patch("/tasks/999", json={"completed": True}).status_code, 404)
        self.assertEqual(self.client.delete("/tasks/999").status_code, 404)
