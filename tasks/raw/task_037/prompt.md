# Feature: Task Category/Label Renaming and Policy Update

Implement support for renaming tags across all tasks in `TaskManager` and add a corresponding `tag-rename` command to the CLI in `src/cli.py`.

## Requirements

### 1. `TaskManager` (`src/manager.py`) -
Add method:
```python
def rename_tag(self, old_tag: str, new_tag: str) -> int:
    """Rename old_tag to new_tag across all existing tasks.
    Returns the count of tasks that were updated.
    Raises TodoError if old_tag is empty or whitespace, or if new_tag is empty or whitespace.
    """
```
- `old_tag` and `new_tag` must be stripped and validated (non-empty string). If either is empty/invalid, raise `TodoError`.
- If a task contains `old_tag`, replace it with `new_tag`. If the task already contains `new_tag`, avoid duplicate tags (ensure uniqueness within task tags while preserving relative order or sorting appropriately, and maintaining tuple type).
- Returns the exact number of tasks modified.

### 2. CLI Command (`src/cli.py`) -
Add a subparser for `tag-rename`:
- Subcommand name: `tag-rename`
- Arguments:
  - `old_tag` (positional string): The tag to be replaced
  - `new_tag` (positional string): The new tag name
- Execution logic:
  - Calls `manager.rename_tag(args.old_tag, args.new_tag)`
  - Prints a message like: `Renamed tag '{old_tag}' to '{new_tag}' in N task(s).`
  - Handles `TodoError` by printing error and exiting with code `1`.
