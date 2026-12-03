"""Tests for configuration snapshot and rollback manager."""

import pytest
from src.errors import ConfigError
from src.snapshot import ConfigSnapshotManager


def test_snapshot_manager_basic() -> None:
    manager = ConfigSnapshotManager({"host": "localhost", "port": 8080})
    assert manager.data == {"host": "localhost", "port": 8080}

    snap_id = manager.take_snapshot("v1")
    assert snap_id == "v1"

    manager.data = {"host": "production", "port": 443}
    assert manager.data["host"] == "production"

    restored = manager.rollback("v1")
    assert restored == {"host": "localhost", "port": 8080}
    assert manager.data == {"host": "localhost", "port": 8080}


def test_snapshot_history_and_invalid_rollback() -> None:
    manager = ConfigSnapshotManager([{"id": 1}, {"id": 2}])
    manager.take_snapshot("start")
    
    history = manager.get_history()
    assert len(history) == 1
    assert history[0]["label"] == "start"

    with pytest.raises(ConfigError):
        manager.rollback("non_existent")


def test_snapshot_auto_label() -> None:
    manager = ConfigSnapshotManager({"a": 1})
    s1 = manager.take_snapshot()
    s2 = manager.take_snapshot()
    assert s1 != s2
    assert len(manager.get_history()) == 2


def test_snapshot_diff() -> None:
    manager = ConfigSnapshotManager({"a": 1, "b": 2})
    manager.take_snapshot("snap1")
    
    manager.data = {"a": 1, "b": 99, "c": 3}
    manager.take_snapshot("snap2")

    diff = manager.get_diff("snap1", "snap2")
    assert "b" in diff
    assert "c" in diff
    assert "a" not in diff


def test_snapshot_diff_invalid_labels() -> None:
    manager = ConfigSnapshotManager({"a": 1})
    manager.take_snapshot("s1")
    with pytest.raises(ConfigError):
        manager.get_diff("s1", "invalid")
