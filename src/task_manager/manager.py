"""Task operations and business rules.

The manager owns the in-memory task list and persists every change through
``storage``. It never prompts the user or prints to the terminal.
"""

from __future__ import annotations

from pathlib import Path

from .models import Task
from .storage import DEFAULT_TASKS_PATH, load_tasks, save_tasks


class TaskNotFoundError(Exception):
    """Raised when no task exists with the requested id."""


class TaskManager:
    """Load, change, and save a collection of tasks."""

    def __init__(self, path: Path = DEFAULT_TASKS_PATH) -> None:
        """Load the task store from ``path``, treating a missing file as empty."""
        self._path = path
        self._tasks: list[Task] = load_tasks(path)

    def list_tasks(self) -> list[Task]:
        """Return a copy of all tasks in storage order."""
        return list(self._tasks)

    def get_task(self, task_id: int) -> Task:
        """Return the task with ``task_id`` or raise ``TaskNotFoundError``."""
        return self._find(task_id)

    def add_task(self, title: str, description: str = "") -> Task:
        """Create and save a new pending task with the next available id."""
        task = Task.create(self._next_id(), title, description)
        self._tasks.append(task)
        self._save()
        return task

    def update_task(
        self,
        task_id: int,
        title: str | None = None,
        description: str | None = None,
    ) -> Task:
        """Replace the title and/or description of an existing task.

        Passing ``None`` for a field leaves it unchanged. The task is rebuilt
        through the model so invalid values are rejected before saving.
        """
        current = self._find(task_id)
        updated = Task(
            id=current.id,
            title=current.title if title is None else title,
            description=(
                current.description if description is None else description
            ),
            status=current.status,
            created_at=current.created_at,
        )
        self._tasks[self._tasks.index(current)] = updated
        self._save()
        return updated

    def complete_task(self, task_id: int) -> Task:
        """Mark a task as completed and save the change.

        Completing an already completed task is harmless and simply returns it.
        """
        current = self._find(task_id)
        if current.status == "completed":
            return current
        completed = Task(
            id=current.id,
            title=current.title,
            description=current.description,
            status="completed",
            created_at=current.created_at,
        )
        self._tasks[self._tasks.index(current)] = completed
        self._save()
        return completed

    def delete_task(self, task_id: int) -> None:
        """Remove a task from the store and save the change."""
        self._tasks.remove(self._find(task_id))
        self._save()

    def _find(self, task_id: int) -> Task:
        """Return the task with ``task_id`` or raise ``TaskNotFoundError``."""
        for task in self._tasks:
            if task.id == task_id:
                return task
        raise TaskNotFoundError(f"No task exists with id {task_id}.")

    def _next_id(self) -> int:
        """Return the largest id plus one, guaranteeing no collision."""
        if not self._tasks:
            return 1
        return max(task.id for task in self._tasks) + 1

    def _save(self) -> None:
        """Persist the current task list."""
        save_tasks(self._tasks, self._path)
