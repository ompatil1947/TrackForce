# Feature: Tag-based Search and Filtering Command

## Background & Requirements
Currently, `todo_cli` supports listing tasks filtered by completion status (`--done`, `--open`) and priority (`--priority`). However, users cannot filter tasks by specific tags or search task titles and tags by keyword.

This feature requires adding robust tag filtering and substring search capabilities to both the `TaskManager` backend and the CLI.

### 1. `TaskManager` Updates (`src/manager.py`)>
Extend `TaskManager.list_tasks` to accept two new optional parameters:
- `tag: Optional[str] = None`: When provided, only return tasks that contain the given tag (case-insensitive matching or exact matching? Exact case-sensitive or case-insensitive? Let's use case-insensitive matching for tags to improve usability, matching cleaned stored tags).
- `search: Optional[str] = None`: When provided, only return tasks whose title contains the substring `search` (case-insensitive substring match).

Signature update for `TaskManager.list_tasks`:
```python
def list_tasks(
    self,
    done: Optional[bool] = None,
    priority: Optional[str] = None,
    tag: Optional[str] = None,
    search: Optional[str] = None,
) -> List[Task]:
```

### 2. CLI Updates (`src/cli.py`)
Update `build_parser()` for the `list` subcommand to support:
- `--tag TAG`: Filter tasks by a specific tag.
- `--search QUERY`: Filter tasks whose title contains the given query string (case-insensitive).

Update `main()` to forward `args.tag` and `args.search` when calling `mgr.list_tasks(...)`.

### Edge Cases & Validation
- If both `--tag` and `--search` (along with `--done`/`--open` and `--priority`) are supplied, they must act as an intersection (logical AND).
- Ensure invalid arguments or filtering on non-existent tags correctly returns an empty list rather than raising an error (unless priority is invalid, which already raises `TodoError`).
- Preserve all existing functionality and signatures for backward compatibility.
