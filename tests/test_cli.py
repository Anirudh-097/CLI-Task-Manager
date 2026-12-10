"""Tests for the interactive command-line interface."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from task_manager import TaskManager
from task_manager.__main__ import TaskCLI, main


class CLITestCase(unittest.TestCase):
    """Base case that runs the menu against a temporary task file."""

    def setUp(self) -> None:
        self._temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary_directory.cleanup)
        self.tasks_path = (
            Path(self._temporary_directory.name) / "data" / "tasks.json"
        )
        self.manager = TaskManager(self.tasks_path)
        self.output: list[str] = []

    def run_cli(self, *responses: str) -> None:
        """Run the menu, answering prompts from ``responses`` in order."""
        answers = iter(responses)
        TaskCLI(
            self.manager,
            read=lambda prompt: next(answers),
            write=self.output.append,
        ).run()

    def assert_output_contains(self, expected: str) -> None:
        self.assertTrue(
            any(expected in line for line in self.output),
            f"{expected!r} not found in output: {self.output}",
        )


class MenuTests(CLITestCase):
    """Verify the menu loop and its error handling."""

    def test_quit_exits_with_goodbye(self) -> None:
        self.run_cli("7")

        self.assert_output_contains("Goodbye.")

    def test_invalid_choice_reports_the_valid_range(self) -> None:
        self.run_cli("9", "7")

        self.assert_output_contains("Error: choose a number from 1 to 7.")

    def test_closed_input_exits_cleanly(self) -> None:
        def closed_input(prompt: str) -> str:
            raise EOFError

        TaskCLI(
            self.manager, read=closed_input, write=self.output.append
        ).run()

        self.assert_output_contains("Goodbye.")


class AddAndListTests(CLITestCase):
    """Verify adding and listing tasks from the menu."""

    def test_add_creates_and_persists_a_task(self) -> None:
        self.run_cli("1", "Read", "Finish the book", "7")

        self.assert_output_contains("Added task #1.")
        self.assertEqual(TaskManager(self.tasks_path).get_task(1).title, "Read")

    def test_add_rejects_an_empty_title(self) -> None:
        self.run_cli("1", "   ", "", "7")

        self.assert_output_contains(
            "Error: Task title must be a non-empty string."
        )
        self.assertEqual(self.manager.list_tasks(), [])

    def test_list_reports_an_empty_store(self) -> None:
        self.run_cli("2", "7")

        self.assert_output_contains("No tasks yet.")

    def test_list_shows_id_status_title_and_description(self) -> None:
        self.manager.add_task("Read", "Book")

        self.run_cli("2", "7")

        self.assert_output_contains("#1 [pending] Read - Book")


class ViewTests(CLITestCase):
    """Verify viewing a single task."""

    def test_view_shows_task_details(self) -> None:
        created = self.manager.add_task("Read", "Book")

        self.run_cli("3", "1", "7")

        self.assert_output_contains(f"#{created.id} Read")
        self.assert_output_contains("Status: pending")
        self.assert_output_contains("Description: Book")
        self.assert_output_contains("Created: ")

    def test_view_reports_an_unknown_id(self) -> None:
        self.run_cli("3", "5", "7")

        self.assert_output_contains("Error: No task exists with id 5.")

    def test_non_numeric_id_is_reported(self) -> None:
        self.run_cli("3", "abc", "7")

        self.assert_output_contains(
            "Error: task id must be a whole number, got 'abc'."
        )


class UpdateTests(CLITestCase):
    """Verify updating tasks from the menu."""

    def test_title_can_be_changed_while_description_is_kept(self) -> None:
        self.manager.add_task("Read", "Book")

        self.run_cli("4", "1", "Read more", "", "7")

        updated = self.manager.get_task(1)
        self.assertEqual(updated.title, "Read more")
        self.assertEqual(updated.description, "Book")
        self.assert_output_contains("Updated task #1.")

    def test_blank_answers_make_no_changes(self) -> None:
        self.manager.add_task("Read", "Book")

        self.run_cli("4", "1", "", "", "7")

        self.assertEqual(self.manager.get_task(1).title, "Read")
        self.assert_output_contains("No changes made.")

    def test_dash_clears_the_description(self) -> None:
        self.manager.add_task("Read", "Book")

        self.run_cli("4", "1", "", "-", "7")

        self.assertEqual(self.manager.get_task(1).description, "")


class CompleteAndDeleteTests(CLITestCase):
    """Verify completing and deleting tasks from the menu."""

    def test_complete_marks_and_persists_the_task(self) -> None:
        self.manager.add_task("Read")

        self.run_cli("5", "1", "7")

        self.assert_output_contains("Task #1 is completed.")
        self.assertEqual(
            TaskManager(self.tasks_path).get_task(1).status, "completed"
        )

    def test_delete_confirm_removes_the_task(self) -> None:
        self.manager.add_task("Read")

        self.run_cli("6", "1", "y", "7")

        self.assert_output_contains("Deleted task #1.")
        self.assertEqual(self.manager.list_tasks(), [])

    def test_delete_is_cancelled_by_default(self) -> None:
        self.manager.add_task("Read")

        self.run_cli("6", "1", "", "7")

        self.assert_output_contains("Cancelled.")
        self.assertEqual(len(self.manager.list_tasks()), 1)


class MainTests(unittest.TestCase):
    """Verify the process entry point."""

    def test_malformed_data_exits_with_an_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            path.write_text("{not json", encoding="utf-8")
            error_output = io.StringIO()

            with redirect_stderr(error_output):
                exit_code = main(path)

        self.assertEqual(exit_code, 1)
        self.assertIn("not valid JSON", error_output.getvalue())

    def test_quit_returns_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            standard_output = io.StringIO()

            with mock.patch("builtins.input", side_effect=["7"]):
                with redirect_stdout(standard_output):
                    exit_code = main(Path(directory) / "tasks.json")

        self.assertEqual(exit_code, 0)
        self.assertIn("Goodbye.", standard_output.getvalue())


if __name__ == "__main__":
    unittest.main()
