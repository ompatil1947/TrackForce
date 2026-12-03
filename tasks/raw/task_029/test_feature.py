"""Tests for batch task deletion feature."""

import pytest
from src.manager import TaskManager
from src.models import TodoError
from src.cli import main


def test_delete_tasks_success():
    manager = TaskManager()
    t1 = manager.add_task("Task 1")
    t2 = manager.add_task("Task 2")
    t3 = manager.add_task(
        "Task 3"
    )

    deleted = manager.delete_tasks([t1.id, t3.id])
    assert len(deleted) == 2
    assert deleted[0].id == t1.id
    assert deleted[1].id == t3.id

    assert len(manager.list_tasks()) == 1
    assert manager.list_tasks()[0].id == t2.id


def test_delete_tasks_atomic_failure():
    manager = TaskManager()
    t1 = manager.add_task("Task 1")
    
    with pytest.raises(TodoError):
        manager.delete_tasks([t1.id, 999])

    # Ensure t1 was not deleted due to atomic failure
    assert len(manager.list_tasks()) == 1
    assert manager.get_task(t1.id) is not None


def test_delete_tasks_empty_iterable():
    manager = TaskManager()
    manager.add_task("Task 1")

    deleted = manager.delete_tasks([])
    assert deleted == []
    assert len(manager.list_tasks()) == 1


def test_cli_delete_batch_success(capsys):
    manager = TaskManager()
    t1 = manager.add_task("First")
    t2 = manager.add_task("Second")

    code = main(["delete-batch", str(t1.id), str(t2.id)], manager=manager)
    assert code == 0
    assert len(manager.list_tasks()) == 0
    captured = capsys.readouterr()
    assert f"Deleted #{t1.id}" in captured.out
    assert f"Deleted #{t2.id}" in captured.out


def test_cli_delete_batch_error(capsys):
    manager = TaskManager()
    t1 = manager.add_task("First")

    code = main(["delete-batch", str(t1.id), "999"], manager=manager)
    assert code == 1
    assert len(manager.list_tasks()) == 1
    captured = capsys.readouterr()
    assert "Error:" in captured.out
