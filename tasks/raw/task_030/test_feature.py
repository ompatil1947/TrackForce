"""Tests for the summarize_config feature."""

import pytest
from src.errors import ValidationError
from src.validator import FieldRule, summarize_config


def test_summarize_config_basic() -> None:
    schema = {
        "name": FieldRule(field_type=str, required=True),
        "score": FieldRule(field_type=float, required=False, default=0.0),
    }
    records = [
        {"name": "Alice", "score": 85.5},
        {"name": "Bob", "score": 90.0},
        {"name": "Charlie", "score": 75.0},
    ]
    summary = summarize_config(records, schema)
    assert summary["total_records"] == 3
    assert summary["field_stats"]["name"]["present_count"] == 3
    assert summary["field_stats"]["name"]["unique_values"] == ["Alice", "Bob", "Charlie"]
    assert summary["field_stats"]["score"]["min"] == 75.0
    assert summary["field_stats"]["score"]["max"] == 90.0
    assert summary["field_stats"]["score"]["mean"] == 83.5


def test_summarize_config_with_nulls_and_defaults() -> None:
    schema = {
        "category": FieldRule(field_type=str, choices=["A", "B"], required=False),
        "count": FieldRule(field_type=int, required=False, default=10),
    }
    records = [
        {"category": "A", "count": 5},
        {"category": "B", "count": 15},
        {"category": None, "count": 10},
    ]
    summary = summarize_config(records, schema)
    assert summary["total_records"] == 3
    assert summary["field_stats"]["category"]["present_count"] == 2
    assert summary["field_stats"]["category"]["null_count"] == 1
    assert summary["field_stats"]["category"]["unique_values"] == ["A", "B"]
    assert summary["field_stats"]["count"]["min"] == 5
    assert summary["field_stats"]["count"]["max"] == 15
    assert summary["field_stats"]["count"]["mean"] == 10.0


def test_summarize_config_non_numeric_stats() -> None:
    schema = {
        "name": FieldRule(field_type=str),
    }
    records = [
        {"name": "Zeta"},
        {"name": "Alpha"},
        {"name": "Alpha"},
    ]
    summary = summarize_config(records, schema)
    stats = summary["field_stats"]["name"]
    assert stats["unique_values"] == ["Alpha", "Zeta"]
    assert stats["min"] is None
    assert stats["max"] is None
    assert stats["mean"] is None


def test_summarize_config_empty_records() -> None:
    schema = {
        "val": FieldRule(field_type=int),
    }
    summary = summarize_config([], schema)
    assert summary["total_records"] == 0
    assert summary["field_stats"]["val"]["present_count"] == 0
    assert summary["field_stats"]["val"]["mean"] is None


def test_summarize_config_invalid_record_type() -> None:
    schema = {
        "val": FieldRule(field_type=int),
    }
    with pytest.raises(ValidationError):
        summarize_config(["not a dict"], schema)
