# Feature: Task Summary and Reporting Command

## Overview
Implement a new `summary` command in `todo_cli` that prints or returns task statistics (total, open, and done task counts) using `TaskManager.summary()`, and wire it into the command-line interface via `argparse`.

## Specifications

### 1. `src/manager.py` (Verify or ensure summary implementation)
Ensure `TaskManager` has a working `summary(self) -> Dict[str, int]` method that returns a dictionary containing:
- `"total"`: total number of tasks in the manager
- `"done"`: number of completed tasks
- `"open"`: number of uncompleted tasks

### 2. `src/cli.py`
- Update `build_parser()` to add a `summary` subparser under the main argument parser with an appropriate help message.
- Update `main()` to handle the `summary` command: call `manager.summary()`, format the output clearly (e.g., `"Total tasks: X\nOpen: Y\nDone: Z"`), print it to stdout, and return exit code `0`.

### 3. `src/__init__.py`
Preserve all existing exports. No changes are strictly required unless exporting additional helper functions.
