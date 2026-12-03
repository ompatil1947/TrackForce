"""Tests for tag filtering and search feature in todo_cli."""

import pytest

from src.cli import main
from src.manager import TaskManager
from src.models import TodoError


def test_manager_list_tasks_by_tag() -> None:
    mgr = TaskManager()
    mgr.add_task("Task 1", tags=["work", "urgent"])
    mgr.add_task("Task 2", tags=["home"])
    mgr.add_task("Task 3", tags=["work"])

    work_tasks = mgr.list_tasks(tag="work")
    assert len(work_tasks) == 2
    assert {t.title for t in work_tasks} == {"Task 1", "Task 3"}

    home_tasks = mgr.list_tasks(tag="home")
    assert len(home_tasks) == 1
    assert home_tasks[0].title == "Task 2"

    other_tasks = mgr.list_tasks(tag="missing")
    assert other_tasks == []


def test_manager_search_tasks() -> None:
    mgr = TaskManager()
    mgr.add_task("Write unit tests")
    mgr.add_task("Fix bug in parser")
    mgr.add_task("Review write-up")

    results = mgr.search_tasks("write")
    assert len(results) == 2
    assert {t.title for t in results} == {"Write unit tests", "Review write-up"}

    results_upper = mgr.search_tasks("BUG")
    assert len(results_upper) == 1
    assert results_upper[0].title == "Fix bug in parser"

    assert mgr.search_tasks("nonexistent") == []


def test_manager_search_empty_query() -> None:
    mgr = TaskManager()
    mgr.add_task("Sample task")
    with pytest.raises(TodoError, match="Search query cannot be empty."):
        mgr.search_tasks("   ")


def test_cli_list_with_tag(capsys: pytest.CaptureFixture[str]) -> None:
    mgr = TaskManager()
    mgr.add_task("Alpha", tags=["backend"])
    mgr.add_task("Beta", tags=["frontend"])

    code = main(["list", "--tag", "backend"], manager=mgr)
    assert code == 0
    captured = capsys.readouterr()
    assert "Alpha" in captured.out
    assert "Beta" not in captured.out


def test_cli_search_command(capsys: pytest.CaptureFixture[str]) -> None:
    mgr = TaskManager()
    mgr.add_task("Database migration")
    mgr.add_task("UI styling")

    code = main(["search", "migration"], manager=mgr)
    assert code == 0
    captured = capsys.readouterr()
    assert "Database migration" in captured.out
    assert "UI styling" not in captured.out
