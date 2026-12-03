# todo_cli

An in-memory task manager library with an `argparse` command-line interface.

## Structure

- `src/models.py`: `Task` dataclass, `VALID_PRIORITIES`, and `TodoError` exception.
- `src/manager.py`: `TaskManager` with add, mark done, reopen, delete, list/filter, and summary operations.
- `src/cli.py`: `argparse` CLI (`add`, `done`, `list`, `delete`) and formatting helpers.
- `tests/test_todo_cli.py`: Unit and CLI tests.

## Running Tests

```bash
pytest
```
