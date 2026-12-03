# Feature: Task Diff and Workspace Sync Comparison Utility

## Overview
Implement a task diff/comparison feature in `todo_cli` that allows comparing two distinct sets of tasks or comparing the current `TaskManager` state against a sequence of imported tasks (or another task collection) to identify added, modified, or missing/removed tasks.

## Specifications

1. **Model / Manager Methods (`src/manager.py`)**:
   - Add method `diff_tasks(self, other_tasks: Iterable[Task]) -> Dict[str, List[Task]]` to `TaskManager`.
   - Compare tasks by `title` (case-insensitive and whitespace-stripped normalized comparison or exact matching, but let's define equality/matching primarily on normalized `title`). Specifically, tasks match if their `title.strip().lower()` is identical.
   - Return a dictionary with three keys:
     - `"added"`: Tasks present in `other_tasks` whose titles are not present in the current manager.
     - `"removed"`: Tasks present in the current manager whose titles are not present in `other_tasks`.
     - `"common"`: Tasks present in both, but where attributes (`priority`, `done`, or `tags`) differ (or any matching title pair). Let's define `common` as tasks present in both sets whose attributes differ (or all overlapping tasks, but standard diff considers modified vs identical). Let's refine:
       - `"added"`: in `other_tasks` but not in manager (by normalized title).
       - `"removed"`: in manager but not in `other_tasks` (by normalized title).
       - `"modified"`: in both manager and `other_tasks` (by normalized title) but where at least one attribute (`priority`, `done`, or `tags` set) differs.
       - `"identical"`: in both manager and `other_tasks` with all attributes matching.
       - Wait, let's keep the return dict strictly keys: `"added"`, `"removed"`, `"modified"`, `"identical"` (or just `"added"`, `"removed"`, `"modified"`). Let's use `"added"`, `"removed"`, `"modified"`, `"identical"` as list of `Task` objects (representing the state from `other_tasks` or manager as appropriate, or return tuples/Tasks).
       - Let's specify exact return format for `diff_tasks(self, other_tasks: Iterable[Task]) -> Dict[str, List[Task]]`:
         - `"added"`: `List[Task]` (tasks from `other_tasks` not in `self._tasks`).
         - `"removed"`: `List[Task]` (tasks from `self` not in `other_tasks`).
         - `"modified"`: `List[Task]` (tasks from `other_tasks` whose normalized title matches a task in `self`, but at least one of `priority`, `done`, or `tags` differs).
         - `"identical"`: `List[Task]` (tasks from `other_tasks` matching both title and all attributes).

2. **CLI Integration (`src/cli.py`)**:
   - Add a new subparser command `diff` to the CLI parser:
     - `todo diff <file_or_titles...>` or `todo diff` taking a list of task titles / JSON file or positional arguments. To keep it robust and self-contained without requiring external file parsing unless specified, let's allow `todo diff` to take positional string arguments representing titles of other tasks to compare against, OR add a `--title` repeatable argument, or accept arguments as titles. Wait, let's look at how `add` works: `add_p.add_argument("title", ...)`.
     - Let's add a `diff` command: `diff_p = subparsers.add_parser("diff", help="Compare current tasks with another set of task titles.")`
     - `diff_p.add_argument("titles", nargs="*", help="Titles of tasks to compare against")`
     - `diff_p.add_argument("--priority", default="medium", help="Priority to assign when parsing quick CLI title arguments")`
     - Alternatively, format the diff output cleanly via `format_diff(diff_result: Dict[str, List[Task]]) -> str`.

3. **Formatting Function (`src/cli.py`)**:
   - Add `format_diff(diff_dict: Dict[str, List[Task]]) -> str` which formats the diff dictionary into readable terminal lines, e.g.:
     - `Added: ...`
     - `Removed: ...`
     - `Modified: ...`
     - If no differences are found, return `"No differences found."`.

4. **Exceptions & Validation**:
   - Raise `TodoError` if invalid inputs are passed.
