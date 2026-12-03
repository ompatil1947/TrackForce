# Feature: Clear Completed Tasks Command and Method

Add functionality to `todo_cli` to clear (delete) all completed tasks in a single operation.

## Requirements

1. **`TaskManager` (`src/manager.py`)**:
   - Add method `clear_completed(self) -> List[Task]`: Deletes all tasks where `done` is `True` from the manager and returns a list of the deleted `Task` objects (in any order or sorted by ID). If no completed tasks exist, it should do nothing and return an empty list `[]`.

2. **CLI (`src/cli.py`)**:
   - Add a new subparser command `clear-done` (with help text like "Clear all completed tasks.").
   - In `main`, when `args.command == "clear-done"`, call `mgr.clear_completed()`. Print a success message showing how many tasks were cleared (e.g. `Cleared 2 completed task(s).` or `No completed tasks to clear.`).

3. **Package Export (`src/__init__.py`)**:
   - Ensure `clear_completed` is not necessarily required to be exported at package root unless needed, but maintain all existing exports.
