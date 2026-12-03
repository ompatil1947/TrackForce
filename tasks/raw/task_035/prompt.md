# Feature: Task Due Date Setting and Filtering Command

## Background & Requirements
Extend `todo_cli` to support setting an optional due date on tasks and filtering tasks by due date or overdue status.

### 1. Model & Manager Updates (`src/models.py` & `src/manager.py`)
- Update `Task` dataclass in `src/models.py` to accept an optional `due_date: Optional[str] = None` (format: `YYYY-MM-DD`). In `__post_init__`, validate that if `due_date` is provided, it matches the `YYYY-MM-DD` format (using `datetime.strptime(due_date, "%Y-%m-%d")`). Raise `TodoError` if invalid.
- Update `TaskManager.add_task` to accept `due_date: Optional[str] = None` and pass it to `Task`.
- Update `TaskManager.list_tasks` to accept `due_date: Optional[str] = None` and `overdue: Optional[bool] = None` (where `overdue=True` filters for open tasks whose `due_date` is strictly before the current date, using `datetime.now().date()` as reference). Raise `TodoError` if `due_date` format is invalid when filtering.

### 2. CLI Updates (`src/cli.py` & `src/cli.format_tasks`)
- Update `build_parser`:
  - Add `--due` optional argument to the `add` subparser.
  - Add `--due` filter and `--overdue` mutually exclusive status flag to the `list` subparser.
- Update `format_tasks` to display due dates when present (e.g., `(due: 2023-12-31)`).
- Update `main` to handle the new arguments and pass them to the task manager.
