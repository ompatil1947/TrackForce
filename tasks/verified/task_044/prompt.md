# Feature: Task Deduplication Command and Method

Add a task deduplication feature to `todo_cli` that identifies and removes duplicate tasks (tasks with identical titles, case-insensitive or stripped) while keeping the earliest added instance (lowest ID) of each unique task.

## Specifications

1. **Modify `src/manager.py`**: Add a method `deduplicate_tasks(self) -> List[Task]` to `TaskManager`.
   - Signature: `def deduplicate_tasks(self) -> List[Task] -> List[Task]`
   - Behavior: Identifies tasks that have matching titles (case-insensitive, whitespace-stripped). Keeps the task with the lowest ID (first added) and deletes any subsequent duplicate tasks from `self._tasks`.
   - Returns: A list of the deleted duplicate `Task` instances in the order they were removed (or empty list if no duplicates found).

2. **Modify `src/cli.py`**: Add a `dedup` subcommand to the CLI parser and handle it in `main`.
   - Subparser name: `dedup` with help message "Remove duplicate tasks with identical titles." (or similar).
   - Execution: Calls `manager.deduplicate_tasks()`.
   - Output:
     - If duplicates were removed, print each deleted duplicate (e.g. `"Removed duplicate #{task.id}: {task.title}"`) or a summary.
     - If no duplicates were found, print a message like `"No duplicate tasks found."`.
