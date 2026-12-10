"""Tests for the task data model."""

import unittest
from datetime import datetime

from task_manager import Task


class TaskTests(unittest.TestCase):
    """Verify task construction, validation, and serialization."""

    def test_valid_task_can_be_serialized_and_restored(self) -> None:
        task = Task(
            id=1,
            title="Learn Python",
            description="Practice dataclasses",
            status="pending",
            created_at="2026-12-10T12:00:00+00:00",
        )

        restored = Task.from_dict(task.to_dict())

        self.assertEqual(restored, task)
        self.assertEqual(restored.to_dict()["title"], "Learn Python")

    def test_empty_description_is_allowed(self) -> None:
        task = Task(1, "Read", "", "pending", "2026-12-10T12:00:00+00:00")

        self.assertEqual(task.description, "")

    def test_create_sets_pending_status_and_utc_timestamp(self) -> None:
        task = Task.create(1, "Read")

        self.assertEqual(task.status, "pending")
        self.assertEqual(task.description, "")
        self.assertIsNotNone(datetime.fromisoformat(task.created_at).tzinfo)

    def test_invalid_id_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "positive"):
            Task(0, "Read", "", "pending", "2026-12-10T12:00:00+00:00")

    def test_non_integer_id_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "integer"):
            Task("1", "Read", "", "pending", "2026-12-10T12:00:00+00:00")  # type: ignore[arg-type]

    def test_empty_title_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "non-empty"):
            Task(1, "  ", "", "pending", "2026-12-10T12:00:00+00:00")

    def test_non_string_description_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "description"):
            Task(1, "Read", None, "pending", "2026-12-10T12:00:00+00:00")  # type: ignore[arg-type]

    def test_invalid_status_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "status"):
            Task(1, "Read", "", "started", "2026-12-10T12:00:00+00:00")

    def test_invalid_timestamp_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "ISO 8601"):
            Task(1, "Read", "", "pending", "not-a-timestamp")

    def test_missing_serialized_field_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "description"):
            Task.from_dict(
                {
                    "id": 1,
                    "title": "Read",
                    "status": "pending",
                    "created_at": "2026-12-10T12:00:00+00:00",
                }
            )


if __name__ == "__main__":
    unittest.main()
