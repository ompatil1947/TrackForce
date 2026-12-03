""Test suite for configuration filtering utility."""

import pytest
from src.errors import ValidationError
from src.validator import FieldRule, filter_records, validate_records


@pytest.fixture
py_schema():
    return {
        "id": FieldRule(field_type=int, required=True),
        "name": FieldRule(field_type=str, required=True),
        "score": FieldRule(field_type=float, required=True),
        "active": FieldRule(field_type=bool, required=True, default=True),
    }


@pytest.fixture
sample_records(py_schema):
    raw = [
        {"id": "1", "name": "Alice", "score": "85.5", "active": "true"},
        {"id": "2", "name": "Bob", "score": "92.0", "active": "false"},
        {"id": "3", "name": "Charlie", "score": "78.0", "active": "yes"},
        {"id": "4", "name": "Diana", "score": "95.5", "active": "1"},
    ]
    return validate_records(raw, py_schema)


def test_filter_exact_match(sample_records):
    results = filter_records(sample_records, {"active": False})
    assert len(results) == 1
    assert results[0]["name"] == "Bob"


def test_filter_range_match(sample_records):
    results = filter_records(sample_records, {"score": (80.0, 95.0)})
    assert len(results) == 2
    names = {r["name"] for r in results}
    assert names == {"Alice", "Bob"}


def test_filter_callable_match(sample_records):
    results = filter_records(sample_records, {"score": lambda x: x > 90.0})
    assert len(results) == 2
    names = {r["name"] for r in results}
    assert names == {"Bob", "Diana"}


def test_filter_multiple_criteria(sample_records):
    results = filter_records(sample_records, {"active": True, "score": lambda x: x > 80.0})
    assert len(results) == 2
    names = {r["name"] for r in results}
    assert names == {"Alice", "Diana"}


def test_filter_missing_field(sample_records):
    results = filter_records(sample_records, {"nonexistent": "value"})
    assert len(results) == 0
