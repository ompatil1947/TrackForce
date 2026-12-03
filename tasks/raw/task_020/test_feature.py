""Test suite for Task Priority Bulk Update feature."""

import pytest

from src.manager import TaskManager
from src.models import TodoError
from src.cli import main


def test_bulk_update_priority_success() -> None:
    mgr = TaskManager()
    t1 = mgr.add_task("Task One", priority="low")
    t2 = mgr.add_task("Task Two", priority="medium")
    t3 = mgr.add_task("Task Three", priority="low")

    updated = mgr.bulk_update_priority([t1.id, t3.id], priority="high")
    assert len(updated) == 2
    assert updated[0].priority == "high"
    assert updated[1].priority == "high"
    assert mgr.get_task(t1.id).priority == "high"
    assert mgr.get_task(t2.id).priority == "medium"
    assert mgr.get_task(t3.id).priority == "high"


def test_bulk_update_priority_invalid_priority() -> None:
    mgr = TaskManager()
    t1 = mgr.add_task("Task One")
    with pytest.raises(TodoError) as exc_info:
        mgr.bulk_update_priority([t1.id], priority="urgent")
    assert "Invalid priority" in str(exc_info.value)


def test_bulk_update_priority_missing_task() -> None:
    mgr = TaskManager()
    t1 = mgr.add_task("Task One")
    with pytest.raises(TodoError) as exc_info:
        mgr.bulk_update_priority([t1.id, 999], priority="low")
    assert "999 does not exist" in str(exc_info.value)
    # Ensure atomicity or non-update on missing task
    assert mgr.get_task(t1.id).priority == "medium"


def test_cli_update_priority_command(capsys) -> None:
    mgr = TaskManager()
    t1 = mgr.add_task("Alpha", priority="low")
    t2 = mgr.add_task("Beta", priority="low")

    exit_code = main(["update-priority", str(t1.id), str(t2.id), "--priority", "high"], manager=mgr)
    assert exit_code == 0
    assert mgr.get_task(t1.id).priority == "high"
    assert mgr.get_task(t2.id).priority == "high"
    captured = capsys.readouterr()
    assert "Updated priority to high" in captured.out


def test_cli_update_priority_invalid_args(capsys) -> None:
    mgr = TaskManager()
    t1 = mgr.add_task("Alpha")
    exit_code = main(["update-priority", str(t1.id), "--priority", "invalid"], manager=mgr)
    assert exit_code == 2 or exit_code == 1
