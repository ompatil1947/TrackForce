import pytest
from src.manager import TaskManager


def test_export_csv_empty():
    manager = TaskManager()
    csv_data = manager.export_csv()
    lines = [line.strip() for line in csv_data.strip().splitlines()]
    assert lines == ["id,title,priority,done,tags"]


def test_export_csv_single_task():
    manager = TaskManager()
    manager.add_task("Buy groceries", priority="high", tags=["home", "errands"])
    csv_data = manager.export_csv()
    lines = [line.strip() for line in csv_data.strip().splitlines()]
    assert lines[0] == "id,title,priority,done,tags"
    assert "1" in lines[1]
    assert "Buy groceries" in lines[1]
    assert "high" in lines[1]
    assert "False" in lines[1]
    assert "home;errands" in lines[1]


def test_export_csv_multiple_tasks_and_completion():
    manager = TaskManager()
    t1 = manager.add_task("Task One", priority="low")
    t2 = manager.add_task("Task Two, with comma", priority="medium", tags=["work"])
    manager.mark_done(t1.id)

    csv_data = manager.export_csv()
    lines = csv_data.strip().splitlines()
    assert len(lines) == 3
    assert lines[0] == "id,title,priority,done,tags"
    assert "Task One" in lines[1]
    assert "True" in lines[1]
    assert '"Task Two, with comma"' in lines[2] or "Task Two, with comma" in lines[2]
    assert "False" in lines[2]
    assert "work" in lines[2]


def test_export_csv_reopen_and_tags():
    manager = TaskManager()
    t = manager.add_task("Review PR", priority="high", tags=["dev"])>
    csv_data = manager.export_csv()
    assert "dev" in csv_data
    assert "False" in csv_data


def test_export_csv_returns_str():
    manager = TaskManager()
    manager.add_task("Test")
    result = manager.export_csv()
    assert isinstance(result, str)
    assert len(result) > 0
