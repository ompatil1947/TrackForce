# Feature: Task Maximum Open Limit Enforcement

## Background & Objective
In high-volume workflows, users want to prevent task accumulation fatigue by limiting the number of simultaneously open tasks allowed in the `TaskManager`. If a user attempts to add a new task when the number of currently open tasks has reached a configured or default maximum limit, the operation should be rejected with a `TodoError`.

## Requirements
1. Update `src/manager.py` to support an optional maximum open task limit (`max_open_limit: Optional[int] = None`) on `TaskManager.__init__`. If `max_open_limit` is provided, it must be a positive integer (`> 0`), otherwise raise `TodoError`.
2. Add a `max_open_limit` property or attribute and a method `set_max_open_limit(self, limit: Optional[int]) -> None` to update or clear the limit dynamically with validation (`TodoError` if invalid).
3. In `TaskManager.add_task(...)`, check if `max_open_limit` is set. If the number of open tasks (`len(self.list_tasks(done=False))`) is already equal to or greater than `max_open_limit`, raise a `TodoError` preventing task creation.
4. Update `src/cli.py` to support setting a max open limit via command-line configuration or a new subcommand/argument (e.g., adding a `--max-open-limit` global or config option, or a `config` sub-parser, OR adding a `--max-open-limit` option to `add` or a separate `limit` subcommand). To keep things clean and non-invasive, add a `limit` subcommand or an argument to `add` / a `config` command. Let's provide a new subcommand `limit` in `src/cli.py` that sets the limit on the manager when interacting via CLI, or allow setting it through a new CLI command `limit <number>` or `--max-open-limit` option on `TaskManager` / `main`. Specifically, add a subcommand `limit` to `build_parser()` that takes `max_limit` (integer or `none` / `--clear`) and calls a manager method or updates configuration.

Let's refine the CLI requirement: Add `set_max_open_limit` method on `TaskManager` and add a `limit` subcommand in `src/cli.py` that allows setting or clearing the maximum open tasks limit.
