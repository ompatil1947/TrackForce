"""Tests for the reopen feature in todo_cli."""

import pytest

from src.cli import main
from src.manager import TaskManager
from src.models import TodoError


def test_reopen_task_success() -> None:
    mgr = TaskManager()
    task = mgr.add_task("Finish report", priority="high")
    mgr.mark_done(task.id)
    assert mgr.get_task(task.id).done is True

    # Reopen via manager directly
    reopened = mgr.reopen_task(task.id)
    assert reopened.done is False


def test_cli_reopen_command(capsys: pytest.CaptureFixture[str]) -> None:
    mgr = TaskManager()
    task = mgr.add_task("Buy groceries", priority="low")
    mgr.mark_done(task.id)
    assert mgr.get_task(task.id).done is True

    exit_code = main(["reopen", str(task.id)], manager=mgr)
    assert exit_code == 0
    assert mgr.get_task(task.id).done is False

    captured = capsys.readouterr()
    assert f"Reopened #{task.id}: Buy groceries" in captured.out


def test_cli_reopen_nonexistent_task(capsys: pytest.CaptureFixture[str]) -> None:
    mgr = TaskManager()
    exit_code = main(["reopen", "999"], manager=mgr)
    assert exit_code == 1

    captured = capsys.readouterr()
    assert "Error: Task 999 does not exist." in captured.out


def test_reopen_already_open_task() -> None:
    mgr = TaskManager()
    task = mgr.add_task("Stay open")
    assert task.done is False

    reopened = mgr.reopen_task(task.id)
    assert reopened.done is False


def test_cli_help_includes_reopen() -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["reopen", "--help"])
    assert exc_info.value.code == 0
