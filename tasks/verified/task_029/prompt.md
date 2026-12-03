# Feature: Batch Delete Tasks Command and Method

Implement batch task deletion capability in `todo_cli` across `TaskManager`, the CLI argument parser, and CLI execution flow.

## Requirements

1. **`TaskManager` (`src/manager.py`)**: 
   - Add method `delete_tasks(self, task_ids: Iterable[int]) -> List[Task]`: Delete multiple tasks specified by an iterable of IDs. Return the list of successfully deleted `Task` objects in the order of their IDs. If any task ID in `task_ids` does not exist, raise `TodoError` and ensure **none** of the tasks are deleted (atomic/transactional batch operation rollback or validation check beforehand).

2. **CLI Parser (`src/cli.py`)**: 
   - Add a new subparser command `delete-batch` (or `batch-delete`) that accepts one or more integer task IDs as positional arguments (e.g., `todo delete-batch 1 2 3`).

3. **CLI Execution (`src/cli.py`)**: 
   - In `main()`, handle the `delete-batch` command by calling `manager.delete_tasks(...)`, printing confirmation for each deleted task or a summary confirmation (e.g. `Deleted tasks: #1, #2`), and returning exit code `0` on success or `1` on `TodoError` (printing `Error: ...`).

4. **Exports (`src/__init__.py`)**: 
   - Ensure all public APIs remain intact and export any necessary helpers if applicable.
