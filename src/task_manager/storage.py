"""JSON persistence for tasks.

This module only reads and writes task data. It never prompts the user or
prints to the terminal, so it can be tested in isolation.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from .models import Task

DEFAULT_TASKS_PATH: Path = Path("data") / "tasks.json"


class StorageError(Exception):
    """Raised when task data cannot be read or written safely."""


def load_tasks(path: Path = DEFAULT_TASKS_PATH) -> list[Task]:
    """Return the tasks stored in ``path``.

    A missing file is treated as an empty task store. Malformed JSON or
    invalid task data raises :class:`StorageError` instead of being
    silently discarded, so corrupted data is never overwritten by accident.
    """
    try:
        raw_text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    except OSError as error:
        raise StorageError(
            f"Could not read task data from {path}: {error}"
        ) from error

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as error:
        raise StorageError(
            f"Task data in {path} is not valid JSON "
            f"(line {error.lineno}, column {error.colno}): {error.msg}."
        ) from error

    if not isinstance(data, list):
        raise StorageError(
            f"Task data in {path} must be a JSON array of tasks."
        )

    tasks: list[Task] = []
    seen_ids: set[int] = set()
    for index, item in enumerate(data):
        if not isinstance(item, dict):
            raise StorageError(
                f"Task data in {path} at position {index} "
                "must be a JSON object."
            )
        try:
            task = Task.from_dict(item)
        except ValueError as error:
            raise StorageError(
                f"Invalid task data in {path} at position {index}: {error}"
            ) from error
        if task.id in seen_ids:
            raise StorageError(
                f"Task data in {path} contains duplicate id {task.id}."
            )
        seen_ids.add(task.id)
        tasks.append(task)

    return tasks


def save_tasks(tasks: list[Task], path: Path = DEFAULT_TASKS_PATH) -> None:
    """Write ``tasks`` to ``path`` as readable UTF-8 JSON.

    The data is first written to a temporary file in the same directory and
    then moved into place, so a failed write cannot truncate existing data.
    """
    payload = [task.to_dict() for task in tasks]

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise StorageError(
            f"Could not create data directory {path.parent}: {error}"
        ) from error

    temporary_path = path.with_name(f"{path.name}.tmp")
    try:
        with temporary_path.open("w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        os.replace(temporary_path, path)
    except OSError as error:
        _remove_temporary_file(temporary_path)
        raise StorageError(
            f"Could not write task data to {path}: {error}"
        ) from error


def _remove_temporary_file(path: Path) -> None:
    """Best-effort cleanup of a leftover temporary file."""
    try:
        path.unlink(missing_ok=True)
    except OSError:
        # Cleanup must not hide the original write error.
        pass
