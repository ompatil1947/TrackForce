# Feature: Task Priority Bulk Update Command

Add a feature to `todo_cli` that allows users to update the priority of multiple tasks at once by their IDs, along with supporting manager logic.

## Requirements

1. **Manager Method (`src/manager.py`)**:
   - Add method `bulk_update_priority(self, task_ids: Iterable[int], priority: str) -> List[Task]` to `TaskManager`.
   - Validates that `priority` is one of `VALID_PRIORITIES`. If invalid, raise `TodoError`.
   - For each ID in `task_ids`, updates the task's priority. If any specified `task_id` does not exist in the manager, raise `TodoError` (consistent with `get_task`).
   - Returns the list of updated `Task` objects in the order of their IDs.
   - Edge case: If `task_ids` is empty, return an empty list (or raise if appropriate, but updating zero tasks successfully with no error or raising is fine; let's say updating successfully returns `[]`). If any ID is missing, raise `TodoError` and ensure no partial updates occur (or perform lookup validation first).

2. **CLI Command & Formatting (`src/cli.py`)**:
   - Add a new subparser `priority` or `bulk-priority` (let's use `priority` or `update-priority`) under `build_parser()`. Let's name the subcommand `update-priority`.
   - `update-priority` takes one or more task IDs (`task_ids`, `nargs="+"`, `type=int`) and a `--priority` argument with choices `VALID_PRIORITIES` (defaulting to medium or required).
   - In `main`, handle `args.command == "update-priority"`, call `mgr.bulk_update_priority(args.task_ids, priority=args.priority)`, and print a confirmation message listing updated task IDs.
   - Ensure all existing commands and tests remain fully functional.
