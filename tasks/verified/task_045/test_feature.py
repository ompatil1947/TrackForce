import pytest
from src.manager import TaskManager
from src.models import TodoError
from src.cli import build_parser, format_diff, main


def test_task_manager_diff_basic():
    manager = TaskManager()
    t1 = manager.add_add_task_if_needed = manager.add_task("Buy milk", priority="low")
    t2 = manager.add_task("Write docs", priority="high")

    # Create another set of tasks
    other_manager = TaskManager()
    other_manager.add_task("Buy milk", priority="medium")  # modified priority
    other_manager.add_task("Write docs", priority="high")  # identical
    other_manager.add_task("Deploy app", priority="low")   # added
    # Note: "Write docs" is identical, "Buy milk" is modified, and old task manager had nothing else? Wait, manager had "Buy milk" and "Write docs". What about removed?

    diff = manager.diff_tasks(other_manager._tasks.values())
    
    assert len(diff["added"]) == 1
    assert diff["added"][0].title == "Deploy app"
    
    assert len(diff["removed"]) == 0
    
    assert len(diff["modified"]) == 1
    assert diff["modified"][0].title == "Buy milk"
    
    assert len(diff["identical"]) == 1
    assert diff["identical"][0].title == "Write docs"


def test_task_manager_diff_removed():
    manager = TaskManager()
    manager.add_task("Task A")
    manager.add_task("Task B")

    other_manager = TaskManager()
    other_manager.add_task("Task A")

    diff = manager.diff_tasks(other_manager._tasks.values())
    assert len(diff["removed"]) == 1
    assert diff["removed"][0].title == "Task B"
    assert len(diff["added"]) == 0


def test_format_diff_no_changes():
    diff_res = {"added": [], "removed": [], "modified": [], "identical": []}
    assert format_diff(diff_res) == "No differences found."


def test_format_diff_with_content():
    manager = TaskManager()
    t = manager.add_task("Test task")
    diff_res = {"added": [t], "removed": [], "modified": [], "identical": []}
    output = format_diff(diff_res)
    assert "Added:" in output
    assert "Test task" in output


def test_cli_diff_command():
    manager = TaskManager()
    manager.add_task("Existing Task")
    
    # Test running main with diff command
    exit_code = main(["diff", "New Task"], manager=manager)
    assert exit_code == 0
