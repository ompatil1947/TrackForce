"""Tests for task due date support feature."""

import pytest

from src.manager import TaskManager
from src.models import TodoError
from src.cli import main, format_tasks


def:
    mgr = TaskManager()
    task = mgr.add_task("Buy milk", due_date="2023-12-31")
    assert task.due_date == "2023-12-31"

    task2 = mgr.add_task("No due date")
    assert task2.due_date is None


def test_invalid_due_date_format():
    mgr = TaskManager()
    with pytest.raises(TodoError):
        mgr.add_task("Invalid date", due_date="12-31-2023")

    with pytest.raises(TodoError):
        mgr.add_task("Invalid date format", due_date="2023/12/31")


def test_list_tasks_filtered_by_due_date():
    mgr = TaskManager()
    mgr.add_task("Task 1", due_date="2023-10-01")
    mgr.add_task("Task 2", due_date="2023-10-02")
    mgr.add_task("Task 3", due_date="2023-10-01")

    filtered = mgr.list_tasks(due_date="2023-10-01")
    assert len(filtered) == 2
    assert {t.title for t in filtered} == {"Task 1", "Task 3"}


def test_list_tasks_sorted_by_due_date():
    mgr = TaskManager()
    mgr.add_task("Later", due_date="2023-12-01")
    mgr.add_task("Sooner", due_date="2023-10-01")
    mgr.add_task("No date")

    sorted_tasks = mgr.list_tasks(sort_by="due_date")
    # Tasks with None due_date can sort last or first consistently; let's check non-None order
    dates = [t.due_date for t in sorted_tasks if t.due_date is not None]
    assert dates == ["2023-10-01", "2023-12-01"]


def test_cli_add_and_list_due_date(capsys):
    mgr = TaskManager()
    code = main(["add", "Tax return", "--due-date", "2023-04-15"], manager=mgr)
    assert code == 0
    captured = capsys.readouterr()
    assert "Added #1: Tax return (medium)" in captured.out

    code = main(["list"], manager=mgr)
    assert code == 0
    captured = capsys.readouterr()
    assert "2023-04-15" in captured.out
