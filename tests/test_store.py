"""True unit tests of the persistence layer, without HTTP."""
import tempfile
import unittest
from pathlib import Path

from app.store import TaskStore


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = TaskStore(str(Path(self.tmp.name) / "tasks.db"))
        self.store.initialize()

    def test_empty(self):
        self.assertEqual(self.store.list(), [])

    def test_create_and_list(self):
        task = self.store.create("read")
        self.assertEqual(task["title"], "read")
        self.assertFalse(task["completed"])
        self.assertEqual(self.store.list(), [task])

    def test_update(self):
        task = self.store.create("read")
        updated = self.store.update(task["id"], None, True)
        self.assertTrue(updated["completed"])
        self.assertEqual(updated["title"], "read")

    def test_delete(self):
        task = self.store.create("read")
        self.assertTrue(self.store.delete(task["id"]))
        self.assertIsNone(self.store.get(task["id"]))
        self.assertFalse(self.store.delete(task["id"]))

    def test_missing_update(self):
        self.assertIsNone(self.store.update(999, "new", True))

    def test_parameterized_sql(self):
        title = "'; DROP TABLE tasks; --"
        self.assertEqual(self.store.create(title)["title"], title)
        self.assertEqual(len(self.store.list()), 1)
