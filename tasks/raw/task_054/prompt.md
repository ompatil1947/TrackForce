# Feature: Task Archival and Unarchival Support

## Background & Objective
Add support for archiving tasks to separate active task management from historical records. Archived tasks should be excluded from standard `list_tasks()` and `summary()` unless explicitly requested or handled. This feature requires updates across `src/models.py`, `src/manager.py`, and `src/cli.py`.

## Requirements

### 1. Model & State Updates (`src/models.py`, `src/manager.py`)
- Add a `archived: bool = False` attribute to the `Task` dataclass.
- Update `TaskManager` methods:
  - `archive_task(self, task_id: int) -> Task`: Mark the given task as archived (`archived = True`) and return it. Raise `TodoError` if the task does not exist.
  - `unarchive_task(self, task_id: int) -> Task`: Mark the given task as unarchived (`archived = False`) and return it. Raise `TodoError` if the task does not exist.
  - Update `list_tasks(self, done: Optional[bool] = None, priority: Optional[str] = None, archived: Optional[bool] = False) -> List[Task]`: By default (`archived = False`), list only non-archived tasks. If `archived=True`, list only archived tasks. If `archived=None`, list all tasks regardless of archival state.
  - Update `summary(self) -> Dict[str, int]`: Exclude archived tasks from total, open, and done counts (counting only non-archived tasks).

### 2. CLI Updates (`src/cli.py`)
- Add new subparsers to `build_parser()`:
  - `archive`: Takes a required `task_id` (int argument).
  - `unarchive`: Takes a required `task_id` (int argument).
- Update the `list` subparser in `build_parser()` to support an `--archived` flag (action="store_true") which lists archived tasks instead of active tasks.
- Update `format_tasks(tasks: List[Task]) -> str` to indicate archival status if tasks are archived (or display normally if listing active tasks).
- Update `main()` to handle `args.command == "archive"` and `args.command == "unarchive"`, printing appropriate success messages, and pass `archived=args.archived` when handling `args.command == "list"`.

### 3. Error Handling
- Raise `TodoError` from `TaskManager` when attempting to archive or unarchive a non-existent task ID.
