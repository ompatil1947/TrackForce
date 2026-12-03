# Feature: Task JSON Export Method and Command

Add support for exporting tasks as a JSON formatted string, including a new `export_json` method on `TaskManager` and an `export` CLI command.

## Requirements

1. Add `export_json(self, done: Optional[bool] = None, priority: Optional[str] = None) -> str` method to `TaskManager` in `src/manager.py`:
   - It should filter tasks using the exact same logic as `list_tasks(done=done, priority=priority)`.
   - It should serialize the matching list of `Task` objects into a valid JSON string (using standard `json` module).
   - Each task representation in the JSON output should include keys corresponding to task attributes: `id`, `title`, `priority`, `done`, and `tags` (as a list or tuple).
   - Ensure indentation (e.g., `indent=2`) is used for readability.

2. Add an `export` subcommand to the CLI in `src/cli.py`:
   - Argument parser should accept optional `--done` / `--open` mutually exclusive flags and optional `--priority` choices matching the `list` command.
   - When executed, it calls `manager.export_json(done=..., priority=...)` and prints the resulting JSON string to stdout.
   - In `src/__init__.py`, update exports if necessary (TaskManager and build_parser already expose the needed APIs, but ensure seamless integration).

3. Edge Cases:
   - If no tasks match the filter criteria, export an empty JSON list `[]` as a string.
   - Invalid priority filters passed to `export_json` must raise `TodoError` (just like `list_tasks`).
