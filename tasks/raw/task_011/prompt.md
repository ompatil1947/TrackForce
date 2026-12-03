# Feature: Export Tasks to CSV

Add a method `export_csv(self) -> str` to `TaskManager` in `src/manager.py` that generates and returns a CSV-formatted string representing all tasks currently managed by the task manager.

## Specifications

### Method Signature
- File: `src/manager.py`
- Class: `TaskManager`
- Method: `export_csv(self) -> str`

### Behavior & Requirements
1. The exported CSV string must include a header row: `id,title,priority,done,tags`.
2. Each task in the manager must be rendered on its own line after the header.
3. The fields for each task are:
   - `id`: integer task ID.
   - `title`: string task title (if the title contains commas or quotes, standard CSV quoting should be handled or it should be output cleanly).
   - `priority`: string priority (`low`, `medium`, `high`).
   - `done`: boolean as `True` or `False` (or `true`/`false`, but Python's standard `csv` module `True`/`False` or integer `1`/`0` is fine; let's use standard Python `csv` module with `id,title,priority,done,tags` where tags are joined by a semicolon or comma, or use Python's built-in `csv` module).
   - `tags`: tags joined by a semicolon `;` (e.g., `work;urgent`), or empty string if no tags.
4. If there are no tasks, return only the header row (`id,title,priority,done,tags\n` or matching newline convention).
5. Use Python's built-in `csv` module with `io.StringIO` to ensure robust CSV formatting and proper escaping of commas/quotes.
