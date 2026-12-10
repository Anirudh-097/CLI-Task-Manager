"""Tests for JSON storage."""

import json
import tempfile
import unittest
from pathlib import Path

from task_manager import Task, load_tasks, save_tasks
from task_manager.storage import StorageError

TIMESTAMP = "2026-12-10T12:00:00+00:00"


def make_task(id: int, title: str = "Read", description: str = "") -> Task:
    """Build a task directly from known values, bypassing ``Task.create``."""
    return Task(id, title, description, "pending", TIMESTAMP)


class StorageTestCase(unittest.TestCase):
    """Base case that gives each test its own temporary data directory."""

    def setUp(self) -> None:
        self._temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary_directory.cleanup)
        self.data_directory = Path(self._temporary_directory.name)
        self.tasks_path = self.data_directory / "data" / "tasks.json"

    def write_raw(self, content: str) -> None:
        """Write arbitrary text to the task file for malformed-data tests."""
        self.tasks_path.parent.mkdir(parents=True, exist_ok=True)
        self.tasks_path.write_text(content, encoding="utf-8")


class LoadTasksTests(StorageTestCase):
    """Verify loading task data from disk."""

    def test_missing_file_returns_empty_list(self) -> None:
        self.assertEqual(load_tasks(self.tasks_path), [])

    def test_saved_tasks_survive_reloading(self) -> None:
        tasks = [
            make_task(1, "Read", "Finish the book"),
            make_task(2, "Café", ""),
        ]

        save_tasks(tasks, self.tasks_path)
        reloaded = load_tasks(self.tasks_path)

        self.assertEqual(reloaded, tasks)

    def test_empty_list_round_trips(self) -> None:
        save_tasks([], self.tasks_path)

        self.assertEqual(load_tasks(self.tasks_path), [])

    def test_malformed_json_is_reported_and_left_untouched(self) -> None:
        broken = '{"id": 1, "title": '
        self.write_raw(broken)

        with self.assertRaisesRegex(StorageError, "not valid JSON"):
            load_tasks(self.tasks_path)

        self.assertEqual(self.tasks_path.read_text(encoding="utf-8"), broken)

    def test_empty_file_is_treated_as_malformed_json(self) -> None:
        self.write_raw("")

        with self.assertRaisesRegex(StorageError, "not valid JSON"):
            load_tasks(self.tasks_path)

    def test_non_array_json_is_rejected(self) -> None:
        self.write_raw('{"tasks": []}')

        with self.assertRaisesRegex(StorageError, "JSON array"):
            load_tasks(self.tasks_path)

    def test_non_object_entry_is_rejected(self) -> None:
        self.write_raw('["Read the book"]')

        with self.assertRaisesRegex(StorageError, "position 0"):
            load_tasks(self.tasks_path)

    def test_invalid_task_data_is_rejected(self) -> None:
        self.write_raw(
            json.dumps(
                [
                    {
                        "id": 1,
                        "description": "",
                        "status": "pending",
                        "created_at": TIMESTAMP,
                    }
                ]
            )
        )

        with self.assertRaisesRegex(StorageError, "title"):
            load_tasks(self.tasks_path)

    def test_duplicate_ids_are_rejected(self) -> None:
        self.write_raw(
            json.dumps([make_task(1).to_dict(), make_task(1).to_dict()])
        )

        with self.assertRaisesRegex(StorageError, "duplicate id 1"):
            load_tasks(self.tasks_path)


class SaveTasksTests(StorageTestCase):
    """Verify writing task data to disk."""

    def test_save_creates_missing_directories(self) -> None:
        self.assertFalse(self.tasks_path.parent.exists())

        save_tasks([make_task(1)], self.tasks_path)

        self.assertTrue(self.tasks_path.is_file())

    def test_saved_file_is_readable_utf8_json(self) -> None:
        save_tasks([make_task(1, "Café", "Ünïcode")], self.tasks_path)

        text = self.tasks_path.read_text(encoding="utf-8")
        data = json.loads(text)

        self.assertIn("\n  ", text)
        self.assertEqual(data[0]["title"], "Café")
        self.assertTrue(text.endswith("\n"))

    def test_save_replaces_previous_contents_and_leaves_no_temp_file(self) -> None:
        save_tasks([make_task(1, "Old"), make_task(2, "Also old")],
                   self.tasks_path)

        save_tasks([make_task(3, "New")], self.tasks_path)

        self.assertEqual(load_tasks(self.tasks_path), [make_task(3, "New")])
        self.assertEqual(
            list(self.tasks_path.parent.iterdir()), [self.tasks_path]
        )


if __name__ == "__main__":
    unittest.main()
