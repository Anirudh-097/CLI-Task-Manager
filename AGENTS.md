# AGENTS.md --- CLI Task Manager

## Project purpose

Build a small, maintainable command-line task manager in Python. Tasks
must be persisted locally in a JSON file so that they remain available
after the program exits.

This is a learning project. Prefer clear, explicit code and
standard-library solutions over clever abstractions or additional
dependencies.

## Scope

The minimum application must support:

-   Add a task.
-   List all tasks.
-   View a task by ID.
-   Update a task's title and description.
-   Mark a task as completed.
-   Delete a task.
-   Load tasks from JSON at startup and save changes to JSON.
-   Handle expected input and file errors with helpful messages.
-   Include automated unit tests for task operations and persistence.

A task has these fields:

-   `id`: positive integer, unique within the task store.
-   `title`: non-empty string.
-   `description`: string; an empty description is allowed.
-   `status`: `pending` or `completed`.
-   `created_at`: ISO 8601 timestamp.

Do not add due dates, priorities, recurring tasks, a graphical
interface, a web API, authentication, or a database unless explicitly
requested. These are outside the initial scope.

## Technology constraints

-   Use Python 3 and the Python standard library for the application.
-   Use `unittest` from the standard library for the initial test suite.
    Do not add a testing dependency unless explicitly agreed.
-   Store data as JSON.
-   Use `pathlib.Path` for filesystem paths.
-   Use `datetime` for timestamps and store timestamps in ISO 8601
    format.
-   Use type hints for public functions and methods.
-   Do not introduce frameworks, ORMs, databases, Docker, or third-party
    runtime packages for this project.

## Suggested project structure

Keep the structure proportionate to the project:

``` text
cli-task-manager/
├── src/
│   └── task_manager/
│       ├── __init__.py
│       ├── __main__.py
│       ├── models.py
│       ├── storage.py
│       └── manager.py
├── tests/
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_storage.py
│   └── test_manager.py
├── data/
│   └── .gitkeep
├── .gitignore
├── AGENTS.md
└── README.md
```

The application should be runnable from the repository root with:

``` bash
python -m task_manager
```

Configure the import path or packaging approach deliberately so this
command works reliably. Do not rely on the current working directory
accidentally being a particular source folder.

## Design guidance

Separate responsibilities:

-   `models.py`: task representation and task-level validation.
-   `storage.py`: reading and writing JSON; no terminal input or output.
-   `manager.py`: task operations and business rules; no terminal input
    or output.
-   `__main__.py`: command-line interaction and user-facing messages.

Keep business logic independent of the CLI. Functions that add, update,
complete, or delete tasks should be testable without prompting a user or
printing to the terminal.

Avoid unnecessary classes. Use a class where it makes the task model or
manager clearer; otherwise, straightforward functions are acceptable.

## Data and persistence rules

-   Use UTF-8 when reading and writing JSON.
-   Create the data directory when it does not exist.
-   Treat a missing data file as an empty task store on first run.
-   Handle malformed JSON explicitly. Do not silently overwrite
    corrupted data with an empty task list.
-   Validate loaded data before using it.
-   Ensure task IDs are unique and newly created IDs do not collide with
    existing IDs.
-   Write valid JSON with readable indentation.
-   Do not commit personal task data or generated runtime data to Git.
-   Prefer safe writes: write to a temporary file and replace the target
    file after a successful write.

## Error handling

Handle expected errors at the appropriate boundary and provide useful
messages. Examples include:

-   Empty or whitespace-only titles.
-   Unknown task IDs.
-   Invalid menu choices or command arguments.
-   Missing files.
-   Malformed JSON.
-   Permission or filesystem errors.

Do not use broad `except Exception` blocks to hide programming defects.
Catch specific expected exceptions, and allow unexpected errors to
remain visible during development.

## Code quality

-   Use descriptive names and small functions with one clear
    responsibility.
-   Keep formatting consistent with standard Python conventions (PEP 8).
-   Avoid duplicated business logic.
-   Add docstrings where they clarify a public module, class, or
    function.
-   Do not add abstractions solely to make the project look larger.
-   Keep user-facing output concise and understandable.

## Testing requirements

Tests must not depend on the developer's real task data or a particular
machine path.

-   Use temporary directories and files for persistence tests.
-   Test normal cases and edge cases.
-   Test missing-file behaviour.
-   Test malformed JSON behaviour.
-   Test invalid titles and unknown IDs.
-   Test that changes survive saving and reloading.
-   Test that deleting or completing one task does not accidentally
    change another task.

Run the test suite from the repository root. Record the exact test
command in the README.

## Git workflow

-   Keep `master` in a working state.
-   Create a short-lived branch for each meaningful feature, for example
    `feat/task-model` or `feat/json-storage`.
-   Make small commits that describe the change, such as
    `feat: add task model` or `fix: handle malformed JSON`.
-   Do not commit `.venv/`, `__pycache__/`, `.pyc` files, editor
    settings specific to one machine, or local task data.
-   Review `git status` and `git diff` before committing.
-   Do not rewrite shared history or force-push unless explicitly
    requested.
-   Never push code or commits to a remote repository.

## Documentation

The README must explain:

1.  What the application does.
2.  Requirements.
3.  How to clone and run it.
4.  How to use each supported operation.
5.  Where task data is stored.
6.  How to run tests.
7.  Current limitations.

Keep documentation aligned with implemented behaviour. Do not claim a
feature exists until it works.

## Definition of done

The project is complete when:

-   All minimum operations work from the CLI.
-   Tasks persist across application restarts.
-   Invalid input produces helpful feedback.
-   Missing and malformed data files are handled safely.
-   Automated tests cover core operations and persistence.
-   The application runs from the repository root.
-   README instructions have been followed successfully on a clean
    checkout.
-   Git history contains meaningful incremental commits.

## Working agreement for coding assistants

When assisting with this repository:

1.  Read this file before proposing or changing implementation.
2.  Work in small, explainable increments suitable for a learner.
3.  Explain the purpose of a change and the concepts it introduces.
4.  Do not generate the entire application in one step.
5.  Do not silently add dependencies or expand scope.
6.  Before changing files, identify the files that need to change and
    why.
7.  After a change, provide the commands to run and the expected result.
8.  Run or recommend relevant tests; never claim tests passed unless
    they were actually run.
9.  Preserve existing working behaviour unless a change is explicitly
    requested.
10. If a requirement is ambiguous, ask one focused question rather than
    guessing.
11. Never push code or commits to a remote repository.
