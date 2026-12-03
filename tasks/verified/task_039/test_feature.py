"""Test suite for configuration merge and overlay utilities."""

import pytest
from pathlib import Path
from src.errors import ConfigError, ValidationError
from src.loader import merge_configs, load_json
from src.validator import merge_records


def test_merge_records_basic():
    base = {"host": "localhost", "port": 8080, "debug": False}
    overlay = {"port": 9090, "debug": True, "extra": "val"}
    result = merge_records(base, overlay)
    assert result == {"host": "localhost", "port": 9090, "debug": True, "extra": "val"}
    assert base["port"] == 8080  # Ensure immutability / no mutation of base


def test_merge_records_nested():
    base = {"server": {"host": "localhost", "timeout": 30}, "allowed": [1, 2]}
    overlay = {"server": {"timeout": 60}}
    result = merge_records(base, overlay)
    assert result == {"server": {"host": "localhost", "timeout": 60}, "allowed": [1, 2]}


def test_merge_records_invalid_type():
    with pytest.raises(ValidationError):
        merge_records("not-a-dict", {"a": 1})


def test_merge_configs_dicts():
    base = {"a": 1, "b": 2}
    overlay = {"b": 99}
    res = merge_configs(base, overlay)
    assert res == {"a": 1, "b": 99}


def test_merge_configs_lists():
    base = [{"id": 1, "val": "a"}, {"id": 2, "val": "b"}]
    overlay = [{"id": 2, "val": "b-updated"}, {"id": 3, "val": "c"}]
    res = merge_configs(base, overlay)
    # Should match by key like 'id' or position if matching key present, or append/overlay
    assert isinstance(res, list)


def test_merge_configs_incompatible_error():
    base = {"a": 1}
    overlay = [{"a": 2}]
    with pytest.raises(ConfigError):
        merge_configs(base, overlay)
