# Feature: Task Capacity Limit / Enforcement

Add a task capacity limit feature to `TaskManager` and the CLI to restrict the maximum number of active (open) tasks allowed at once.

## Requirements

1. **TaskManager Updates (`src/manager.py`)**:
   - Add an optional `max_open_tasks: Optional[int] = None` parameter to `TaskManager.__init__(self, max_open_tasks: Optional[int] = None)`. If specified, it must be a non-negative integer (raise `TodoError` if negative).
   - Add a `max_open_tasks` property (or attribute) and a method `set_max_open_tasks(self, limit: Optional[int]) -> None` to update or clear the limit (validating that any new limit is `>= 0`, or raising `TodoError`).
   - In `add_task`, if `max_open_tasks` is set, check whether the current number of open (i.e. `done=False`) tasks has reached or exceeded `max_open_tasks`. If adding a new open task would exceed the capacity, raise `TodoError` with a clear error message.

2. **CLI Updates (`src/cli.py`)**:
   - Add a new subcommand `limit` to `build_parser()` that takes an optional integer argument `max_tasks` (or allows clearing it if a flag/value is provided, e.g., supporting a command or option to set the limit).
   - Alternatively, add `--max-open` or a `limit` command. Let's implement a sub-parser for `limit`: `todo limit [COUNT]` where `COUNT` is an integer specifying the maximum open tasks limit (or if omitted/cleared, removes the limit).
   - In `main()`, handle `args.command == "limit"` by calling a manager method or setting the limit, printing a success message.
