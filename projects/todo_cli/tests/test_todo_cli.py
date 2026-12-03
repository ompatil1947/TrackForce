"""Unit and CLI tests for todo_cli."""

import pytest

from src.cli import format_tasks, main
from src.manager import TaskManager
from src.models import Task, TodoError


def test_add_task_assigns_incremental_ids():
    mgr = TaskManager()
    t1 = mgr.add_task("Write tests")
    t2 = mgr.add_task("Ship release", priority="high", tags=["work", "release"])

    assert t1.id == 1
    assert t2.id == 2
    assert t2.priority == "high"
    assert t2.tags == ("work", "release")
    assert t1.done is False


def test_task_validation_rejects_empty_title_and_bad_priority():
    with pytest.raises(TodoError):
        Task(id=1, title="   ")
    with pytest.raises(TodoError):
        Task(id=1, title="Valid", priority="urgent")


def test_mark_done_and_reopen_task():
    mgr = TaskManager()
    t = mgr.add_task("Review PR")
    mgr.mark_done(t.id)
    assert mgr.get_task(t.id).done is True

    mgr.reopen_task(t.id)
    assert mgr.get_task(t.id).done is False


def test_missing_task_raises_todo_error():
    mgr = TaskManager()
    with pytest.raises(TodoError):
        mgr.get_task(99)
    with pytest.raises(TodoError):
        mgr.mark_done(99)
    with pytest.raises(TodoError):
        mgr.delete_task(99)


def test_delete_task_and_summary():
    mgr = TaskManager()
    t1 = mgr.add_task("One")
    t2 = mgr.add_task("Two")
    mgr.mark_done(t1.id)

    assert mgr.summary() == {"total": 2, "done": 1, "open": 1}
    removed = mgr.delete_task(t2.id)
    assert removed.title == "Two"
    assert mgr.summary() == {"total": 1, "done": 1, "open": 0}


def test_list_tasks_filters_by_done_and_priority():
    mgr = TaskManager()
    t1 = mgr.add_task("Low open", priority="low")
    t2 = mgr.add_task("High open", priority="high")
    t3 = mgr.add_task("High done", priority="high")
    mgr.mark_done(t3.id)

    assert [t.id for t in mgr.list_tasks(done=False)] == [t1.id, t2.id]
    assert [t.id for t in mgr.list_tasks(done=True)] == [t3.id]
    assert [t.id for t in mgr.list_tasks(priority="high")] == [t2.id, t3.id]
    assert [t.id for t in mgr.list_tasks(done=False, priority="high")] == [t2.id]


def test_list_tasks_invalid_priority_filter_raises():
    mgr = TaskManager()
    with pytest.raises(TodoError):
        mgr.list_tasks(priority="critical")


def test_format_tasks_output():
    assert format_tasks([]) == "No tasks found."
    mgr = TaskManager()
    t = mgr.add_task("Buy milk", priority="low", tags=["errands"])
    mgr.mark_done(t.id)
    rendered = format_tasks([t])
    assert rendered == "[x] #1 (low) Buy milk [errands]"


def test_cli_add_done_list_delete(capsys):
    mgr = TaskManager()
    assert main(["add", "Deploy app", "--priority", "high", "--tag", "ops"], manager=mgr) == 0
    assert main(["add", "Update docs"], manager=mgr) == 0
    assert main(["done", "1"], manager=mgr) == 0
    assert main(["list", "--open"], manager=mgr) == 0
    out = capsys.readouterr().out
    assert "Added #1: Deploy app (high)" in out
    assert "Completed #1: Deploy app" in out
    assert "[ ] #2 (medium) Update docs" in out
    assert "Deploy app" not in out.splitlines()[-1]

    assert main(["delete", "2"], manager=mgr) == 0
    assert mgr.summary() == {"total": 1, "done": 1, "open": 0}


def test_cli_error_returns_nonzero(capsys):
    mgr = TaskManager()
    code = main(["done", "404"], manager=mgr)
    assert code == 1
    assert "Error: Task 404 does not exist." in capsys.readouterr().out
