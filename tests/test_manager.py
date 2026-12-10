"""Tests for task operations and persistence through the manager."""

import tempfile
import unittest
from pathlib import Path

from task_manager import TaskManager, TaskNotFoundError
from task_manager.storage import StorageError


class ManagerTestCase(unittest.TestCase):
    """Base case that gives each test its own temporary task file."""

    def setUp(self) -> None:
        self._temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary_directory.cleanup)
        self.tasks_path = (
            Path(self._temporary_directory.name) / "data" / "tasks.json"
        )
        self.manager = TaskManager(self.tasks_path)


class AddAndListTasksTests(ManagerTestCase):
    """Verify creating tasks and listing them."""

    def test_new_manager_starts_with_no_tasks(self) -> None:
        self.assertEqual(self.manager.list_tasks(), [])

    def test_add_assigns_sequential_ids(self) -> None:
        first = self.manager.add_task("Read")
        second = self.manager.add_task("Write", "Draft a chapter")

        self.assertEqual((first.id, second.id), (1, 2))
        self.assertEqual([task.id for task in self.manager.list_tasks()],
                         [1, 2])

    def test_added_task_is_pending_with_timestamp_and_default_description(
        self,
    ) -> None:
        task = self.manager.add_task("Read")

        self.assertEqual(task.status, "pending")
        self.assertEqual(task.description, "")
        self.assertTrue(task.created_at)

    def test_tasks_survive_a_new_manager_instance(self) -> None:
        self.manager.add_task("Read", "Finish the book")
        self.manager.add_task("Write")

        reloaded = TaskManager(self.tasks_path)

        self.assertEqual(reloaded.list_tasks(), self.manager.list_tasks())

    def test_empty_title_is_rejected_and_store_is_unchanged(self) -> None:
        with self.assertRaisesRegex(ValueError, "non-empty"):
            self.manager.add_task("   ")

        self.assertEqual(TaskManager(self.tasks_path).list_tasks(), [])

    def test_list_returns_a_copy(self) -> None:
        self.manager.add_task("Read")

        self.manager.list_tasks().clear()

        self.assertEqual(len(self.manager.list_tasks()), 1)

    def test_new_ids_do_not_collide_with_existing_ids(self) -> None:
        first = self.manager.add_task("Read")
        second = self.manager.add_task("Write")
        third = self.manager.add_task("Review")
        self.manager.delete_task(second.id)

        replacement = self.manager.add_task("Archive")

        ids = [task.id for task in self.manager.list_tasks()]
        self.assertEqual(ids, [1, 3, 4])
        self.assertNotIn(replacement.id, (first.id, third.id))


class GetTaskTests(ManagerTestCase):
    """Verify reading a single task."""

    def test_get_returns_the_requested_task(self) -> None:
        created = self.manager.add_task("Read", "Finish the book")

        self.assertEqual(self.manager.get_task(created.id), created)

    def test_unknown_id_raises(self) -> None:
        self.manager.add_task("Read")

        with self.assertRaisesRegex(TaskNotFoundError, "id 99"):
            self.manager.get_task(99)


class UpdateTaskTests(ManagerTestCase):
    """Verify updating task text."""

    def test_title_only_update_keeps_description(self) -> None:
        created = self.manager.add_task("Read", "Finish the book")

        updated = self.manager.update_task(created.id, title="Read more")

        self.assertEqual(updated.title, "Read more")
        self.assertEqual(updated.description, "Finish the book")
        self.assertEqual(updated.status, created.status)
        self.assertEqual(updated.created_at, created.created_at)

    def test_description_only_update_keeps_title(self) -> None:
        created = self.manager.add_task("Read", "Finish the book")

        updated = self.manager.update_task(created.id, description="")

        self.assertEqual(updated.title, "Read")
        self.assertEqual(updated.description, "")

    def test_update_is_persisted(self) -> None:
        created = self.manager.add_task("Read")

        self.manager.update_task(created.id, title="Read more", description="X")

        self.assertEqual(
            TaskManager(self.tasks_path).get_task(created.id).title, "Read more"
        )

    def test_invalid_title_is_rejected_and_task_is_unchanged(self) -> None:
        created = self.manager.add_task("Read")

        with self.assertRaisesRegex(ValueError, "non-empty"):
            self.manager.update_task(created.id, title="  ")

        self.assertEqual(self.manager.get_task(created.id).title, "Read")

    def test_unknown_id_raises(self) -> None:
        with self.assertRaisesRegex(TaskNotFoundError, "id 99"):
            self.manager.update_task(99, title="Read")


class CompleteTaskTests(ManagerTestCase):
    """Verify marking tasks as completed."""

    def test_completing_marks_status_and_persists(self) -> None:
        created = self.manager.add_task("Read")

        completed = self.manager.complete_task(created.id)

        self.assertEqual(completed.status, "completed")
        self.assertEqual(
            TaskManager(self.tasks_path).get_task(created.id).status,
            "completed",
        )

    def test_completing_twice_is_harmless(self) -> None:
        created = self.manager.add_task("Read")

        self.manager.complete_task(created.id)
        again = self.manager.complete_task(created.id)

        self.assertEqual(again.status, "completed")

    def test_completing_one_task_leaves_others_pending(self) -> None:
        first = self.manager.add_task("Read")
        second = self.manager.add_task("Write")

        self.manager.complete_task(first.id)

        self.assertEqual(self.manager.get_task(first.id).status, "completed")
        self.assertEqual(self.manager.get_task(second.id).status, "pending")

    def test_unknown_id_raises(self) -> None:
        with self.assertRaisesRegex(TaskNotFoundError, "id 99"):
            self.manager.complete_task(99)


class DeleteTaskTests(ManagerTestCase):
    """Verify deleting tasks."""

    def test_delete_removes_only_the_requested_task(self) -> None:
        first = self.manager.add_task("Read")
        second = self.manager.add_task("Write")

        self.manager.delete_task(first.id)

        remaining = [task.id for task in self.manager.list_tasks()]
        self.assertEqual(remaining, [second.id])

    def test_delete_is_persisted(self) -> None:
        created = self.manager.add_task("Read")

        self.manager.delete_task(created.id)

        self.assertEqual(TaskManager(self.tasks_path).list_tasks(), [])

    def test_unknown_id_raises(self) -> None:
        with self.assertRaisesRegex(TaskNotFoundError, "id 99"):
            self.manager.delete_task(99)


class StartupTests(unittest.TestCase):
    """Verify manager behaviour when loading existing data."""

    def test_malformed_data_is_reported_at_startup(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data" / "tasks.json"
            path.parent.mkdir(parents=True)
            path.write_text("{not json", encoding="utf-8")

            with self.assertRaises(StorageError):
                TaskManager(path)


if __name__ == "__main__":
    unittest.main()
