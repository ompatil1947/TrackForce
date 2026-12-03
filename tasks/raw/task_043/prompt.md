# Feature: Task Deduplication Utility Method

## Overview
Add a task deduplication utility method `deduplicate_tasks` to `TaskManager` in `src/manager.py` that identifies and removes duplicate tasks based on their title (case-insensitive and whitespace-stripped comparison). When duplicates are found, keep the oldest task (the one with the lowest ID) and remove the newer duplicates from the manager, returning a list of the removed duplicate Task instances.

## Specifications

### 1. File & Method Modification
- File: `src/manager.py`
- Class: `TaskManager`
- Method signature:
  ```python
  def deduplicate_tasks(self) -> List[Task]:
      """Remove tasks with duplicate titles (case-insensitive), keeping the oldest ID and returning removed tasks."""
  ```

### 2. Behavior Details
- Compare task titles after stripping whitespace and converting to lowercase (`title.strip().lower()`).
- If multiple tasks share the same normalized title, the task with the smallest `id` is retained, and all subsequent tasks with that title are deleted from `self._tasks`.
- Return a `List[Task]` containing the removed duplicate tasks in ascending order of their IDs.
- If there are no duplicates, return an empty list `[]` and leave tasks unchanged.
