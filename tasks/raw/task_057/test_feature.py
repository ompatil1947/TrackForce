""Test suite for configuration audit logging and change history tracking."""

from pathlib import Path
import pytest

from src.errors import AuditError, ConfigError
from src.audit import AuditLogger


def test_audit_logger_basic_tracking():
    logger = AuditLogger()
    entry = logger.record_change(
        record_id="server_1",
        old_record=None,
        new_record={"host": "localhost", "port": 8080},
        action="CREATE",
        actor="admin"
    )
    assert entry["record_id"] == "server_1"
    assert entry["action"] == "CREATE"
    assert entry["actor"] == "admin"
    assert entry["new_values"] == {"host": "localhost", "port": 8080}

    history = logger.get_history(record_id="server_1")
    assert len(history) == 1
    assert history[0]["action"] == "CREATE"


def test_audit_logger_update_and_delete():
    logger = AuditLogger()
    logger.record_change(
        record_id="db_1",
        old_record=None,
        new_record={"connections": 10},
        action="CREATE",
        actor="system"
    )
    logger.record_change(
        record_id="db_1",
        old_record={"connections": 10},
        new_record={"connections": 20},
        action="UPDATE",
        actor="dba"
    )
    logger.record_change(
        record_id="db_1",
        old_record={"connections": 20},
        new_record=None,
        action="DELETE",
        actor="admin"
    )

    history = logger.get_history(record_id="db_1")
    assert len(history) == 3
    assert history[0]["action"] == "CREATE"
    assert history[1]["action"] == "UPDATE"
    assert history[2]["action"] == "DELETE"


def test_audit_logger_filtering():
    logger = AuditLogger()
    logger.record_change("r1", None, {"v": 1}, "CREATE", actor="alice")
    logger.record_change("r2", None, {"v": 2}, "CREATE", actor="bob")
    logger.record_change("r1", {"v": 1}, {"v": 3}, "UPDATE", actor="alice")

    alice_history = logger.get_history(actor="alice")
    assert len(alice_history) == 2

    update_history = logger.get_history(action="UPDATE")
    assert len(update_history) == 1
    assert update_history[0]["record_id"] == "r1"


def test_audit_logger_export_import(tmp_path: Path):
    logger = AuditLogger()
    logger.record_change("r1", None, {"val": 42}, "CREATE", actor="tester")
    
    file_path = tmp_path / "audit.json"
    logger.export_audit_log(file_path)
    assert file_path.is_file()

    logger2 = AuditLogger()
    logger2.import_audit_log(file_path)
    history = logger2.get_history(record_id="r1")
    assert len(history) == 1
    assert history[0]["actor"] == "tester"
    assert history[0]["new_values"] == {"val": 42}


def test_audit_logger_errors(tmp_path: Path):
    logger = AuditLogger()
    with pytest.raises(AuditError):
        logger.import_audit_log(tmp_path / "nonexistent.json")
