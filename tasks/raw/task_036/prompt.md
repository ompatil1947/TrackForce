# Feature: Task Priority Update Command and Method

Add support for updating an existing task's priority via both the `TaskManager` class and the CLI interface.

## Specifications

### 1. `src/manager.py`
Update `TaskManager` to add the following method:
- `update_priority(self, task_id: int, priority: str) -> Task`
  - Retrieves the task by `task_id` (raising `TodoError` if the task does not exist).
  - Validates that `priority` is in `VALID_PRIORITIES` (raising `TodoError` if invalid).
  - Updates the task's priority, saves it, and returns the updated `Task` instance.

### 2. `src/cli.py`
Add a new subparser command `priority` to `build_parser()` and handle it in `main()`:
- Subparser name: `priority`
- Arguments:
  - `task_id`: `int` (ID of task to update)
  - `--priority`: `choices=VALID_PRIORITIES`, `required=True` (New priority value)
- CLI output on success:
  - Prints: `Updated priority for #{task.id} to {task.priority}` and returns exit code `0`.
- Error handling:
  - If `TodoError` is raised (e.g., invalid ID or priority), prints `Error: <message>` and returns exit code `1`.

### 3. `src/__init__.py`
Ensure `build_parser`, `main`, `TaskManager`, `Task`, `TodoError`, and `VALID_PRIORITIES` remain properly exported in `__all__`.
