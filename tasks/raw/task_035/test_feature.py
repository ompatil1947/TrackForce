"""Tests for due date task features."""

from datetime import date, timedelta
import pytest

from src.cli import format_tasks, main
from src.manager import TaskManager
from src.models import Task, TodoError


def test_add_task_with_valid_due_date() -> None:
    mgr = TaskManager()
    task = mgr.add_task("File taxes", due_date="2025-04-15")
    assert task.due_date == "2025-04-15"


def test_add_task_with_invalid_due_date() -> None:
    mgr = TaskManager()
    with pytest.raises(TodoError):
        mgr.add_task("Bad date", due_date="2025/04/15")


def test_list_tasks_filtered_by_due_date() -> None:
    mgr = TaskManager()
    t1 = mgr.add_task("Task 1", due_date="2025-06-01")
    t2 = mgr.add_task("Task 2", due_date="2025-06-02")
    
    filtered = mgr.list_tasks(due_date="2025-06-01")
    assert len(filtered) == 1
    assert filtered[0].id == t1.id


def test_list_tasks_overdue() -> None:
    mgr = TaskManager()
    past_date = (date.today() - timedelta(days=5)).strftime("%Y-%m-%d")
    future_date = (date.today() + timedelta(days=5)).strftime("%Y-%m-%d")
    
    t_overdue = mgr.add_task("Old task", due_date=past_date)
    t_future = mgr.add_task("Future task", due_date=future_date)
    
    overdue_tasks = mgr.list_tasks(overdue=True)
    assert len(overdue_tasks) == 1
    assert overdue_tasks[0].id == t_overdue.id


def test_format_tasks_displays_due_date() -> None:
    task = Task(id=1, title="Test", priority="medium", done=False, due_date="2025-12-31")
    output = format_tasks([task])
    assert "due: 2025-12-31" in output


def test_cli_add_and_list_due_date(capsys: pytest.CaptureFixture[str]) -> None:
    mgr = TaskManager()
    assert main(["add", "Pay rent", "--due", "2025-10-01"], manager=mgr) == 0
    assert main(["list", "--overdue"], manager=mgr) == 0
    captured = capsys.readouterr()
    assert "Pay rent" in captured.out
