# CLI Task Manager

A small command-line task manager written in Python. It is intended as a
learning project for practicing clear separation between models, JSON
persistence, business logic, and command-line interaction.

This repository currently contains the initial project scaffold. The task
operations are placeholders and will be implemented incrementally.

## Requirements

- Python 3.10 or newer
- Python's standard library only

No third-party runtime or testing dependencies are required.

## Project structure

```text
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

The command-line application is not implemented yet. Once the package is
complete, it will be run from the repository root with:

```bash
python -m task_manager
```

During development, the `src` directory may be placed on `PYTHONPATH` if the
project has not yet been installed:

```bash
PYTHONPATH=src python -m task_manager
```

## Supported operations

The planned operations are:

- Add a task with a title and optional description.
- List all tasks.
- View a task by its ID.
- Update a task's title and description.
- Mark a task as completed.
- Delete a task.

These operations are not available in the current scaffold.

## Task data

Task data will be stored as UTF-8 JSON under `data/`. Runtime task data is
intentionally excluded from version control. A missing data file will
represent an empty task store, while malformed JSON will be reported as an
error rather than silently discarded.

## Running tests

The initial test files are placeholders. Once tests are implemented, run the
standard-library test suite from the repository root with:

```bash
python -m unittest discover -s tests -v
```

## Current limitations

- The command-line interface is not implemented yet.
- Task models, JSON persistence, manager operations, and automated tests are
  placeholders.
- There are no due dates, priorities, recurring tasks, graphical interface,
  web API, authentication, or database support.
