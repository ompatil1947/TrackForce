import pytest
from src.manager import TaskManager
from src.models import TodoError
from src.cli import main


def test_manager_update_priority_success():
    manager = TaskManager()
    task = manager.add_task("Write tests", priority="low")
    assert task.priority == "low"

    updated = manager.update_priority(task.id, "high")
    assert updated.priority == "high"
    assert manager.get_task(task.id).priority == "high"


def test_manager_update_priority_invalid_id():
    manager = TaskManager()
    with pytest.raises(TodoError, match="Task 999 does not exist."):
        manager.update_priority(999, "high")


def test_manager_update_priority_invalid_priority():
    manager = TaskManager()
    task = manager.add_task("Write tests", priority="medium")
    with pytest.raises(TodoError, match="Invalid priority 'urgent'."):
        manager.update_priority(task.id, "urgent")


def test_cli_priority_command_success(capsys):
    manager = TaskManager()
    task = manager.add_task("Deploy app", priority="low")

    exit_code = main(["priority", str(task.id), "--priority", "high"], manager=manager)
    assert exit_code == 0
    assert task.priority == "high"
    captured = capsys.readouterr()
    assert f"Updated priority for #{task.id} to high" in captured.out


def test_cli_priority_command_invalid_priority(capsys):
    manager = TaskManager()
    task = manager.add_task("Deploy app", priority="low")

    exit_code = main(["priority", str(task.id), "--priority", "invalid"], manager=manager)
    assert exit_code == 2  # argparse validation error for choices
