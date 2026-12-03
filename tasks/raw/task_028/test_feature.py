import pytest
from src.manager import TaskManager
from src.cli import main


def:
    manager = TaskManager()
    task1 = manager.add_task("Task 1")
    task2 = manager.add_task("Task 2")
    task3 = manager.add_task("Task 3")
    manager.mark_done(task1.id)
    manager.mark_done(task3.id)

    cleared = manager.clear_completed()
    assert len(cleared) == 2
    assert {t.id for t in cleared} == {1, 3}
    
    remaining = manager.list_tasks()
    assert len(remaining) == 1
    assert remaining[0].id == 2


def test_clear_completed_none():
    manager = TaskManager()
    manager.add_task("Open task")
    cleared = manager.clear_completed()
    assert cleared == []
    assert len(manager.list_tasks()) == 1


def test_cli_clear_done_command(capsys):
    manager = TaskManager()
    t1 = manager.add_task("Done task")
    manager.mark_done(t1.id)
    manager.add_task("Open task")

    exit_code = main(["clear-done"], manager=manager)
    assert exit_code == 0
    captured = capsys.readouterr()
    assert "Cleared" in captured.out
    assert len(manager.list_tasks()) == 1
    assert manager.list_tasks()[0].title == "Open task"


def test_cli_clear_done_empty(capsys):
    manager = TaskManager()
    exit_code = main(["clear-done"], manager=manager)
    assert exit_code == 0
    captured = capsys.readouterr()
    assert "No completed tasks" in captured.out
