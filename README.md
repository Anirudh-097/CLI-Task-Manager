# CLI Task Manager

A small command-line task manager written in Python. It is intended as a
learning project for practicing clear separation between models, JSON
persistence, business logic, and command-line interaction.

This repository was built incrementally. The validated task model, JSON
persistence, task operations, and an interactive command-line interface are
now available.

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
├── test_manager.py
└── test_cli.py
data/
└── .gitkeep          # Runtime task data will live here
```

## Running the application

From the repository root, with the editable install described in
[Setup](#setup):

```bash
python -m task_manager
```

Without installing, use the source directory directly:

```bash
PYTHONPATH=src python -m task_manager
```

The application prints a numbered menu and repeats it after each action until
you choose `7` or close the input stream (`Ctrl+D` on Linux/macOS,
`Ctrl+Z` then Enter on Windows).

## Supported operations

Choose an option by number:

1. **Add a task** — prompts for a title and an optional description. A blank
   or whitespace-only title is rejected.
2. **List tasks** — prints one line per task, for example
   `#1 [pending] Read - Finish the book`.
3. **View a task** — prompts for an ID and prints the title, status, creation
   timestamp, and description.
4. **Update a task** — prompts for an ID, then a new title and description.
   Leave an answer blank to keep the current value; enter `-` to clear the
   description.
5. **Mark a task as completed** — prompts for an ID. Completing an already
   completed task is harmless.
6. **Delete a task** — prompts for an ID and asks for confirmation. Anything
   other than `y` cancels.
7. **Quit** — exits the application.

Unknown IDs, non-numeric IDs, invalid titles, unreadable data, and invalid menu
choices print an `Error: ...` message and return to the menu instead of
crashing. Every change is written to the data file immediately.

The same operations are available from Python through `TaskManager`, for
example `TaskManager().add_task("Read", "Finish the book")`.

## Task data

Tasks are stored as UTF-8 JSON in `data/tasks.json`, relative to the directory
you run the command from. Running from the repository root uses the tracked
`data/` folder. Runtime task data is intentionally excluded from version
control.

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

- A completed task cannot be changed back to pending, and there is no way to
  edit the creation timestamp.
- Tasks are always listed in storage order; there is no sorting, filtering, or
  search.
- There are no due dates, priorities, recurring tasks, graphical interface,
  web API, authentication, or database support.
