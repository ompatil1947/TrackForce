# Feature: Tag Filtering and Task Search Command

## Overview
Implement tag filtering in `TaskManager.list_tasks`, add a new `search` query command in `TaskManager`, and update `src/cli.py` to support listing tasks filtered by one or more tags (`--tag`) and searching task titles by a query string (`search` subcommand).

## Specification

### 1. `TaskManager.list_tasks` Updates
- Add an optional parameter `tag: Optional[str] = None` (or tags support) to `list_tasks`. Specifically, `tag: Optional[str] = None` should filter tasks to include only those whose `tags` tuple contains the specified `tag`. If `tag` is provided and not present on a task, that task is excluded.
- Signature:
  ```python
  def list_tasks(
      self,
      done: Optional[bool] = None,
      priority: Optional[str] = None,
      tag: Optional[str] = None,
  ) -> List[Task]:
  ```

### 2. `TaskManager.search_tasks`
- Add a new method `search_tasks(self, query: str) -> List[Task]` to `TaskManager`.
- It should perform a case-insensitive substring search on task titles (e.g., if `query` is "report", match tasks whose title contains "report", "Reporting", etc.).
- If `query` is empty or whitespace-only, raise `TodoError("Search query cannot be empty.")`.
- Signature:
  ```python
  def search_tasks(self, query: str) -> List[Task]:
  ```

### 3. CLI Updates (`src/cli.py`)
- Update the `list` subparser to accept an optional `--tag TAG` argument.
- Add a new `search` subparser taking a required positional argument `query`.
- In `main()`, handle `args.command == "search"` by calling `mgr.search_tasks(args.query)` and printing the formatted tasks using `format_tasks()`.

## Edge Cases
- `list_tasks` with invalid or non-matching tags returns an empty list.
- `search_tasks` with no matching titles returns an empty list.
- `search_tasks` with empty/whitespace query raises `TodoError`.
