"""Command-line interface for the task manager.

This module owns all terminal input and output. Task rules stay in
``manager`` and ``models``; here we only translate between the user and
those objects.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path

from .manager import TaskManager, TaskNotFoundError
from .models import Task
from .storage import DEFAULT_TASKS_PATH, StorageError

MENU = """\
1. Add a task
2. List tasks
3. View a task
4. Update a task
5. Mark a task as completed
6. Delete a task
7. Quit"""


def format_task(task: Task) -> str:
    """Return a one-line summary of a task for the task list."""
    description = f" - {task.description}" if task.description else ""
    return f"#{task.id} [{task.status}] {task.title}{description}"


def format_task_detail(task: Task) -> str:
    """Return a multi-line description of a single task."""
    description = task.description or "(none)"
    return (
        f"#{task.id} {task.title}\n"
        f"Status: {task.status}\n"
        f"Created: {task.created_at}\n"
        f"Description: {description}"
    )


class TaskCLI:
    """Run the interactive menu against a task manager.

    ``read`` and ``write`` default to ``input`` and ``print`` and can be
    replaced in tests so no real terminal is needed.
    """

    def __init__(
        self,
        manager: TaskManager,
        read: Callable[[str], str] = input,
        write: Callable[[str], None] = print,
    ) -> None:
        self._manager = manager
        self._read = read
        self._write = write
        self._handlers: dict[str, Callable[[], None]] = {
            "1": self._add_task,
            "2": self._list_tasks,
            "3": self._view_task,
            "4": self._update_task,
            "5": self._complete_task,
            "6": self._delete_task,
        }

    def run(self) -> None:
        """Show the menu until the user quits or closes the input stream."""
        while True:
            self._write("")
            self._write(MENU)
            try:
                choice = self._read("Choose an option: ").strip()
                if choice == "7":
                    self._write("Goodbye.")
                    return
                self._handle(choice)
            except EOFError:
                self._write("")
                self._write("Goodbye.")
                return

    def _handle(self, choice: str) -> None:
        """Dispatch a menu choice, reporting expected user errors."""
        handler = self._handlers.get(choice)
        if handler is None:
            self._write("Error: choose a number from 1 to 7.")
            return
        try:
            handler()
        except (TaskNotFoundError, StorageError, ValueError) as error:
            self._write(f"Error: {error}")

    def _add_task(self) -> None:
        title = self._read("Title: ").strip()
        description = self._read("Description (optional): ").strip()
        task = self._manager.add_task(title, description)
        self._write(f"Added task #{task.id}.")

    def _list_tasks(self) -> None:
        tasks = self._manager.list_tasks()
        if not tasks:
            self._write("No tasks yet.")
            return
        for task in tasks:
            self._write(format_task(task))

    def _view_task(self) -> None:
        task_id = self._prompt_id("Task id: ")
        self._write(format_task_detail(self._manager.get_task(task_id)))

    def _update_task(self) -> None:
        task_id = self._prompt_id("Task id: ")
        current = self._manager.get_task(task_id)
        title = self._read(
            f"New title (leave blank to keep {current.title!r}): "
        ).strip()
        description = self._read(
            'New description (leave blank to keep, "-" to clear): '
        ).strip()

        changes: dict[str, str] = {}
        if title:
            changes["title"] = title
        if description == "-":
            changes["description"] = ""
        elif description:
            changes["description"] = description

        if not changes:
            self._write("No changes made.")
            return
        updated = self._manager.update_task(task_id, **changes)
        self._write(f"Updated task #{updated.id}.")

    def _complete_task(self) -> None:
        task_id = self._prompt_id("Task id: ")
        task = self._manager.complete_task(task_id)
        self._write(f"Task #{task.id} is completed.")

    def _delete_task(self) -> None:
        task_id = self._prompt_id("Task id: ")
        task = self._manager.get_task(task_id)
        answer = self._read(
            f"Delete task #{task.id} {task.title!r}? [y/N]: "
        ).strip().lower()
        if answer != "y":
            self._write("Cancelled.")
            return
        self._manager.delete_task(task_id)
        self._write(f"Deleted task #{task_id}.")

    def _prompt_id(self, prompt: str) -> int:
        """Read a task id, raising ``ValueError`` for non-numeric input."""
        text = self._read(prompt).strip()
        try:
            return int(text)
        except ValueError:
            raise ValueError(
                f"task id must be a whole number, got {text!r}."
            ) from None


def main(path: Path = DEFAULT_TASKS_PATH) -> int:
    """Run the application, returning a process exit code."""
    try:
        manager = TaskManager(path)
    except StorageError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    TaskCLI(manager).run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
