import pytest
from src.manager import TaskManager
from src.cli import main


def test_deduplicate_tasks_manager_basic():
    manager = TaskManager()
    t1 = manager.add_task("Buy groceries")
    t2 = manager.add_task("buy groceries")
    t3 = manager.add_task("Clean house")
    t4 = manager.add_task("  BUY GROCERIES  ")

    removed = manager.deduplicate_tasks()
    assert len(removed) == 2
    assert t2 in removed
    assert t4 in removed
    assert t1 in manager._tasks.values()
    assert t3 in manager._tasks.values()
    assert len(manager._tasks) == 2


def test_deduplicate_tasks_manager_no_duplicates():
    manager = TaskManager()
    manager.add_task("Task A")
    manager.add_task("Task B")

    removed = manager.deduplicate_tasks()
    assert removed == []
    assert len(manager._tasks) == 2


def test_deduplicate_cli_success(capsys):
    manager = TaskManager()
    manager.add_task("Write report")
    manager.add_task("write report")

    exit_code = main(["dedup"], manager=manager)
    assert exit_code == 0
    captured = capsys.readouterr().out
    assert "Removed duplicate" in captured
    assert len(manager.list_tasks()) == 1


def test_deduplicate_cli_none_found(capsys):
    manager = TaskManager()
    manager.add_task("Unique task")

    exit_code = main(["dedup"], manager=manager)
    assert exit_code == 0
    captured = capsys.readouterr().out
    assert "No duplicate tasks found." in captured
