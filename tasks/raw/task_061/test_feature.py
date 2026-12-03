"""Tests for Task JSON export feature."""

import json
import pytest

from src.cli import main
from src.manager import TaskManager
from src.models import TodoError


def test_export_json_empty() -> None:
    mgr = TaskManager()
    result = mgr.export_json()
    data = json.loads(result)
    assert data == []


def test_export_json_all_tasks() -> None:
    mgr = TaskManager()
    mgr.add_task("Buy milk", priority="low", tags=["grocery"]) 
    mgr.add_task("Write docs", priority="high")
    result = mgr.export_json()
    data = json.loads(result)
    assert len(data) == 2
    assert data[0]["title"] == "Buy milk"
    assert data[0]["priority"] == "low"
    assert data[0]["done"] is False
    assert data[0]["tags"] == ["grocery"]
    assert data[1]["title"] == "Write docs"
    assert data[1]["priority"] == "high"


def test_export_json_filters() -> None:
    mgr = TaskManager()
    t1 = mgr.add_task("Task 1", priority="medium")
    t2 = mgr.add_task("Task 2", priority="high")
    mgr.mark_done(t1.id)

    # Test done filter
    done_json = mgr.export_json(done=True)
    done_data = json.loads(done_json)
    assert len(done_data) == 1
    assert done_data[0]["id"] == t1.id

    # Test priority filter
    high_json = mgr.export_json(priority="high")
    high_data = json.loads(high_json)
    assert len(high_data) == 1
    assert high_data[0]["id"] == t2.id


def test_export_json_invalid_priority() -> None:
    mgr = TaskManager()
    with pytest.raises(TodoError):
        mgr.export_json(priority="urgent")


def test_cli_export_command(capsys) -> None:
    mgr = TaskManager()
    mgr.add_task("CLI Task", priority="medium")
    code = main(["export"], manager=mgr)
    assert code == 0
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert len(data) == 1
    assert data[0]["title"] == "CLI Task"
