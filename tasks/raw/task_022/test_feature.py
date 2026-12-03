"""Tests for configuration schema migration features."""

import pytest
from src.errors import ValidationError
from src.validator import FieldRule, migrate_record, migrate_records


def test_migrate_record_renames_and_defaults():
    record = {"old_name": "test_val", "keep_me": 10}
    migrations = {
        "renames": {"old_name": "new_name"},
        "defaults": {"missing_field": "default_val", "keep_me": 20},
    }
    migrated = migrate_record(record, migrations)
    assert migrated == {
        "new_name": "test_val",
        "keep_me": 10,
        "missing_field": "default_val",
    }


def test_migrate_record_transforms_and_drops():
    record = {"count": "5", "temp_flag": True, "password": "secret"}
    migrations = {
        "transforms": {"count": int},
        "drop": ["password"],
    }
    migrated = migrate_record(record, migrations)
    assert migrated == {"count": 5, "temp_flag": True}


def test_migrate_record_invalid_input():
    with pytest.raises(ValidationError) as exc_info:
        migrate_record(["not", "a", "dict"], {})
    assert exc_info.value.field == "<record>"


def test_migrate_records_batch():
    records = [
        {"id": "1", "status": "active"},
        {"id": "2", "status": "inactive"},
    ]
    migrations = {
        "renames": {"id": "user_id"},
        "transforms": {"user_id": int},
    }
    migrated = migrate_records(records, migrations)
    assert migrated == [
        {"user_id": 1, "status": "active"},
        {"user_id": 2, "status": "inactive"},
    ]


def test_migrate_record_with_none_values_and_defaults():
    record = {"val": None}
    migrations = {
        "defaults": {"val": 42, "other": 100},
    }
    migrated = migrate_record(record, migrations)
    assert migrated == {"val": 42, "other": 100}
