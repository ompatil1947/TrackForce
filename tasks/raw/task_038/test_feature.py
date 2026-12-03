"""Tests for configuration deduplication feature."""

import pytest

from src.errors import ValidationError
from src.validator import FieldRule, deduplicate_records, validate_records


def test_deduplicate_records_all_keys():
    records = [
        {"name": "host1", "port": 80},
        {"name": "host2", "port": 443},
        {"name": "host1", "port": 80},
    ]
    result = deduplicate_records(records)
    assert len(result) == 2
    assert result[0] == {"name": "host1", "port": 80}
    assert result[1] == {"name": "host2", "port": 443}


def test_deduplicate_records_unique_keys():
    records = [
        {"id": 1, "env": "prod", "val": 10},
        {"id": 1, "env": "staging", "val": 20},
        {"id": 2, "env": "prod", "val": 30},
        {"id": 1, "env": "qa", "val": 40},
    ]
    # Deduplicate strictly by 'id'
    result = deduplicate_records(records, unique_keys=["id"])
    assert len(result) == 2
    assert result[0] == {"id": 1, "env": "prod", "val": 10}
    assert result[1] == {"id": 2, "env": "prod", "val": 30}


def test_deduplicate_records_multiple_unique_keys():
    records = [
        {"cluster": "us-east", "role": "web", "ip": "10.0.0.1"},
        {"cluster": "us-east", "role": "web", "ip": "10.0.0.9"},
        {"cluster": "us-west", "role": "web", "ip": "10.0.0.1"},
    }
    result = deduplicate_records(records, unique_keys=["cluster", "role"])
    assert len(result) == 2
    assert result[0]["ip"] == "10.0.0.1"
    assert result[1]["cluster"] == "us-west"


def test_deduplicate_records_empty_and_none():
    assert deduplicate_records([]) == []
    assert deduplicate_records([], unique_keys=["id"]) == []


def test_deduplicate_records_with_validation_flow():
    schema = {
        "id": FieldRule(field_type=int),
        "name": FieldRule(field_type=str),
    }
    raw_records = [
        {"id": "1", "name": "alpha"},
        {"id": "1", "name": "alpha"},
        {"id": "2", "name": "beta"},
    ]
    validated = validate_records(raw_records, schema)
    deduped = deduplicate_records(validated, unique_keys=["id"])
    assert len(deduped) == 2
    assert deduped[0] == {"id": 1, "name": "alpha"}
    assert deduped[1] == {"id": 2, "name": "beta"}
