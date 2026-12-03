# Feature: Task Due Date Support

Add support for task due dates across `todo_cli`. Users should be able to specify a due date when adding a task, and sort or view tasks accordingly.

### Specifications

1. **`src/models.py`**: Update `Task` dataclass to include an optional `due_date: Optional[str] = None` field. If a due date is provided, validate that it matches the format `YYYY-MM-DD`. Raise `TodoError` if the due date format is invalid.
2. **`src/manager.py`**: Update `TaskManager.add_task` to accept an optional `due_date: Optional[str] = None` argument. Update `TaskManager.list_tasks` to accept an optional `due_date: Optional[str] = None` filter and an optional `sort_by: Optional[str] = None` argument supporting values like `"due_date"` or `"priority"` or `"id"`.
3. **`src/cli.py`**: Update `build_parser` under the `add` subparser to accept a `--due-date` argument. Update the `list` subparser to accept a `--due-date` filter and a `--sort` option. Update `format_tasks` or `main` to output task due dates if present (e.g., `(due: YYYY-MM-DD)`).
