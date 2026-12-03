import pytest
from src.manager import TaskManager
from src.models import TodoError
from src.cli import build_parser, main, format_tasks


def test_task_archival_model_and_manager():
    mgr = TaskManager()
    t1 = mgr.add_task("Active Task")
    t2 = mgr.add_task("To Archive")

    assert not t2.archived
    
    archived_task = mgr.archive_task(t2.id)
    assert archived_task.archived is True

    # Default listing should omit archived tasks
    active_list = mgr.list_tasks()
    assert len(active_list) == 1
    assert active_list[0].id == t1.id

    # Listing with archived=True should return only archived tasks
    archived_list = mgr.list_tasks(archived=True)
    assert len(archived_list) == 1
    assert archived_list[0].id == t2.id

    # Listing with archived=None should return all tasks
    all_tasks = mgr.list_tasks(archived=None)
    assert len(all_tasks) == 2

    # Unarchive task
    unarchived = mgr.unarchive_task(t2.id)
    assert unarchived.archived is False
    assert len(mgr.list_tasks()) == 2


def test_archive_nonexistent_task():
    mgr = TaskManager()
    with pytest.raises(TodoError):
        mgr.archive_task(999)
    with pytest.raises(TodoError):
        mgr.unarchive_task(999)


def test_summary_excludes_archived():
    mgr = TaskManager()
    t1 = mgr.add_task("Task 1")
    t2 = mgr.add_task("Task 2")
    mgr.mark_done(t1.id)
    mgr.archive_task(t2.id)

    summary = mgr.summary()
    assert summary["total"] == 1
    assert summary["done"] == 1
    assert summary["open"] == 0


def test_cli_archive_and_unarchive(capsys):
    mgr = TaskManager()
    t = mgr.add_task("CLI Task")

    # Test archive command
    code = main(["archive", str(t.id)], manager=mgr)
    assert code == 0
    captured = capsys.readouterr()
    assert f"Archived #{t.id}" in captured.out
    assert t.archived is True

    # Test unarchive command
    code = main(["unarchive", str(t.id)], manager=mgr)
    assert code == 0
    captured = capsys.readouterr()
    assert f"Unarchived #{t.id}" in captured.out
    assert t.archived is False


def test_cli_list_archived(capsys):
    mgr = TaskManager()
    t1 = mgr.add_task("Active")
    t2 = mgr.add_task("Archived Item")
    mgr.archive_task(t2.id)

    code = main(["list", "--archived"], manager=mgr)
    assert code == 0
    captured = capsys.readouterr()
    assert "Archived Item" in captured.out
    assert "Active" not in captured.out
