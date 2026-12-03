""Test suite for task maximum open limit feature."""

import pytest

from src.manager import TaskManager
from src.models import TodoError
from src.cli import main


def test_task_manager_max_open_limit_init():
    mgr = TaskManager(max_open_limit=2)
    assert mgr.max_open_limit == 2

    with pytest.raises(TodoError):
        TaskManager(max_open_limit=0)

    with pytest.raises(TodoError):
        TaskManager(max_open_limit=-5)


def test_task_manager_enforces_max_open_limit():
    mgr = TaskManager(max_open_limit=2)
    t1 = mgr.add_task("Task 1")
    t2 = mgr.add_task("Task 2")

    with pytest.raises(TodoError) as exc_info:
        mgr.add_task("Task 3")
    assert "maximum open limit" in str(exc_info.value).lower()

    # Completing a task should allow adding a new one
    mgr.mark_done(t1.id)
    t3 = mgr.add_task("Task 3")
    assert t3.id == 3


def test_task_manager_set_limit_validation():
    mgr = TaskManager()
    mgr.set_max_open_limit(1)
    assert mgr.max_open_limit == 1

    mgr.add_task("Task 1")
    with pytest.raises(TodoError):
        mgr.add_task("Task 2")

    mgr.set_max_open_limit(None)
    mgr.add_task("Task 2")
    assert len(mgr.list_tasks(done=False)) == 2


def test_cli_limit_command(capsys):
    mgr = TaskManager()
    exit_code = main(["limit", "1"], manager=mgr)
    assert exit_code == 0
    assert mgr.max_open_limit == 1

    # Adding via CLI exceeding limit
    code1 = main(["add", "First"], manager=mgr)
    assert code1 == 0

    code2 = main(["add", "Second"], manager=mgr)
    assert code2 == 1
    captured = capsys.readouterr()
    assert "Error" in captured.out


def test_cli_limit_invalid(capsys):
    mgr = TaskManager()
    exit_code = main(["limit", "0"], manager=mgr)
    assert exit_code == 1
    captured = capsys.readouterr()
    assert "Error" in captured.out
