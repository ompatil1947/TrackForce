"""Tests for the tag-rename feature in todo_cli."""

import pytest

from src.cli import main
from src.manager import TaskManager
from src.models import TodoError


def test_rename_tag_success() -> None:
    mgr = TaskManager()
    mgr.add_task("Task 1", tags=["work", "urgent"])
    mgr.add_task("Task 2", tags=["work"])
    mgr.add_task("Task 3", tags=["home"])

    count = mgr.rename_tag("work", "job")
    assert count == 2

    t1 = mgr.get_task(1)
    t2 = mgr.get_task(2)
    t3 = mgr.get_task(3)

    assert set(t1.tags) == {"job", "urgent"}
    assert set(t2.tags) == {"job"}
    assert set(t3.tags) == {"home"}


def test_rename_tag_deduplication() -> None:
    mgr = TaskManager()
    mgr.add_task("Task 1", tags=["work", "urgent"])

    # Renaming 'work' to 'urgent' when task already has 'urgent'
    count = mgr.rename_tag("work", "urgent")
    assert count == 1

    t1 = mgr.get_task(1)
    assert t1.tags == ("urgent",)


def test_rename_tag_validation_errors() -> None:
    mgr = TaskManager()
    mgr.add_task("Task 1", tags=["work"])

    with pytest.raises(TodoError):
        mgr.rename_tag("", "job")

    with pytest.raises(TodoError):
        mgr.rename_tag("work", "   ")


def test_cli_tag_rename(capsys: pytest.CaptureFixture[str]) -> None:
    mgr = TaskManager()
    mgr.add_task("Task 1", tags=["bug"])

    code = main(["tag-rename", "bug", "feature"], manager=mgr)
    assert code == 0
    captured = capsys.readouterr()
    assert "Renamed tag 'bug' to 'feature' in 1 task(s)" in captured.out

    t1 = mgr.get_task(1)
    assert t1.tags == ("feature",)


def test_cli_tag_rename_error(capsys: pytest.CaptureFixture[str]) -> None:
    mgr = TaskManager()
    code = main(["tag-rename", "", "feature"], manager=mgr)
    assert code == 1
    captured = capsys.readouterr()
    assert "Error:" in captured.out
