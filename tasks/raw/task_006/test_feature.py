"""Test suite for configuration diffing and patching features."""

import pytest
from src.errors import ValidationError, ConfigError
from src.validator import FieldRule, diff_records, patch_record


def test_patch_record_basic():
    base = {"host": "localhost", "port": 80, "debug": False}
    patch = {"port": 443, "debug": True}
    result = patch_record(base, patch)
    assert result == {"host": "localhost", "port": 443, "debug": True}
    assert base["port"] == 80  # Ensure immutability


def test_patch_record_extra_keys():
    base = {"a": 1}
    patch = {"b": 2}
    result = patch_record(base, patch)
    assert result == {"a": 1, "b": 2}


def test_diff_records_positional():
    base = [{"name": "app1", "val": 10}, {"name": "app2", "val": 20}]
    target = [{"name": "app1", "val": 15}, {"name": "app3", "val": 30}]
    diffs = diff_records(base, target)
    assert len(diffs) > 0
    # Check structure of diff result
    assert any(d["type"] == "modified" for d in diffs)


def test_diff_records_keyed():
    base = [{"id": "1", "value": "foo"}, {"id": "2", "value": "bar"}]
    target = [{"id": "2", "value": "baz"}, {"id": "3", "value": "qux"}]
    diffs = diff_records(base, target, key_field="id")
    
    actions = {d["id"]: d["type"] for d in diffs}
    assert actions.get("1") == "removed"
    assert actions.get("2") == "modified"
    assert actions.get("3") == "added"


def test_diff_records_invalid_type():
    with pytest.raises(ValidationError):
        diff_records("not-a-list", [])
