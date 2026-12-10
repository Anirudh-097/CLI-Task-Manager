# CLI Task Manager

A small command-line task manager written in Python. It is intended as a
learning project for practicing clear separation between models, JSON
persistence, business logic, and command-line interaction.

This repository is being implemented incrementally. The validated task model,
JSON persistence, and task operations are now available; the command-line
interface is still under development.

## Requirements

- Python 3.10 or newer
- Python's standard library only

No third-party runtime or testing dependencies are required.

## Setup

The package lives under `src/`, so install it in editable mode from the
repository root once per checkout:

```bash
python -m pip install -e .
```

This only registers the local package; it does not download any runtime
dependencies.

## Project structure

```text
pyproject.toml        # Editable-install metadata for the src/ layout
src/task_manager/
├── __init__.py       # Package metadata and public exports
├── __main__.py       # Command-line entry point
├── models.py         # Task representation and validation
├── storage.py        # JSON loading and saving
└── manager.py        # Task operations and business rules
tests/
├── __init__.py
├── test_models.py
├── test_storage.py
└── test_manager.py
data/
└── .gitkeep          # Runtime task data will live here
```

## Running the application

The command-line application is not implemented yet. Once the CLI is
complete, it will be run from the repository root with:

```bash
python -m task_manager
```

If you have not run the editable install, you can put the source directory on
`PYTHONPATH` instead:

```bash
PYTHONPATH=src python -m task_manager
```

## Supported operations

The following operations are implemented by `TaskManager` in `manager.py`:

- Add a task with a title and optional description.
- List all tasks.
- View a task by its ID.
- Update a task's title and description.
- Mark a task as completed.
- Delete a task.

Unknown IDs raise `TaskNotFoundError`, and invalid titles raise `ValueError`.
Each change is saved immediately to `data/tasks.json`.

The command-line interface that exposes these operations is not implemented
yet. For now they can be used from Python:

```python
from task_manager import TaskManager

manager = TaskManager()
task = manager.add_task("Read", "Finish the book")
manager.update_task(task.id, title="Read more")
manager.complete_task(task.id)
manager.delete_task(task.id)
```

## Task data

Tasks are stored as UTF-8 JSON in `data/tasks.json`. Runtime task data is
intentionally excluded from version control.

Persistence behaviour, as implemented in `storage.py`:

- A missing data file represents an empty task store.
- The `data/` directory is created automatically when it does not exist.
- Writes go to a temporary file that replaces the target only after a
  successful write, so a failed save does not truncate existing data.
- Malformed JSON, a non-array file, invalid task records, and duplicate IDs
  are reported as a `StorageError` rather than silently discarded or
  overwritten.

## Running tests

After the editable install described in [Setup](#setup), run the
standard-library test suite from the repository root with:

```bash
python -m unittest discover -s tests -v
```

Without installing, the equivalent command is:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Current limitations

- The command-line interface is not implemented yet; operations are only
  available through the `TaskManager` Python API.
- There are no due dates, priorities, recurring tasks, graphical interface,
  web API, authentication, or database support.
