# Feature: Reopen Completed Task Command

## Background
Currently, users can add, mark tasks as done (`done`), delete tasks (`delete`), and list tasks (`list`). However, there is no way to reopen a task that was previously marked completed, despite `TaskManager.reopen_task` existing in the backend manager.

## Requirements
1. Update `src/cli.py` to add a new CLI sub-command named `reopen` that allows reopening a completed task by its ID.
   - Sub-command name: `reopen`
   - Argument: `task_id` (integer)
   - Help text should be descriptive (e.g., "Reopen a completed task.").
2. Update `src/cli.py`'s `main` function so that when the `reopen` command is parsed, it invokes `manager.reopen_task(args.task_id)` and prints a success message in a format consistent with other commands:
   - Success message: `Reopened #{task.id}: {task.title}`
   - If `TodoError` is raised (e.g., task ID does not exist), catch it, print `Error: {exc}`, and return exit code `1`.
3. Preserve all existing public APIs, behavior, formatting, and tests across `src/cli.py`, `src/manager.py`, `src/models.py`, and `src/__init__.py`.
4. Touch exactly 2 source files under `src/`: `src/cli.py` and `src/__init__.py` (or export it properly if needed; note that `src/__init__.py` re-exports public symbols). Specifically, implement the CLI command in `src/cli.py` and ensure `src/__init__.py` remains consistent.
