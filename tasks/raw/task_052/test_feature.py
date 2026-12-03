import pytest
from src.manager import TaskManager
from src.models import TodoError
from src.cli import main


def test_manager_max_open_tasks_limit_enforcement():
    mgr = TaskManager(max_open_tasks=2)
    t1 = mgr.add_task("Task 1")
    t2 = mgr.add_task(
        "Task 2"
    )  # Should succeed, 2 open tasks total

    with pytest.raises(TodoError, match="Maximum open tasks limit"):
        mgr.add_task("Task 3")


def test_manager_limit_allows_adding_after_done():
    mgr = TaskManager(max_open_tasks=1)
    t1 = mgr.add_task("Task 1")
    mgr.mark_done(t1.id)
    # Now 0 open tasks, adding should succeed
    t2 = mgr.add_task("Task 2")
    assert t2.title == "Task 2"


def test_manager_set_max_open_tasks_validation():
    mgr = TaskManager()
    with pytest.raises(TodoError):
        mgr.set_max_open_tasks(-5)

    mgr.set_max_open_tasks(1)
    mgr.add_task("Task 1")
    with pytest.raises(TodoError):
        mgr.add_task(
            "Task 2"
        )


def test_cli_limit_command(capsys):
    mgr = TaskManager()
    exit_code = main(["limit", "1"], manager=mgr)
    assert exit_code == 0
    assert mgr.max_open_tasks == 1

    # Add one task
    main(["add", "T1"], manager=mgr)
    # Adding second open task should fail via CLI
    exit_code2 = main(["add", "T2"], manager=mgr)
    assert exit_code2 == 1
    captured = capsys.readouterr()
    assert "Error" in captured.out
