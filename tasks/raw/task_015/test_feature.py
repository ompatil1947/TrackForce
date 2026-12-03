""Test suite for configuration indexing and grouping utilities."""

import pytest

from src.errors import ValidationError
from src.validator import FieldRule, group_records, index_records, validate_records


def test_index_records_success() -> None:
    records = [
        {"id": 1, "name": "alpha", "val": 10},
        {"id": 2, "name": "beta", "val": 20},
    ]
    indexed = index_records(records, "id")
    assert indexed == {
        1: {"id": 1, "name": "alpha", "val": 10},
        2: {"id": 2, "name": "beta", "val": 20},
    }


def test_index_records_duplicate_key_error() -> None:
    records = [
        {"id": 1, "name": "alpha"},
        {"id": 1, "name": "duplicate"},
    ]
    with pytest.raises(ValidationError) as exc_info:
        index_records(records, "id")
    assert exc_info.value.field == "id"
    assert "Duplicate" in exc_info.value.message


def test_index_records_missing_key_error() -> None:
    records = [
        {"name": "alpha"},
    ]
    with pytest.raises(ValidationError) as exc_info:
        index_records(records, "id")
    assert exc_info.value.field == "id"
    assert "Missing" in exc_info.value.message


def test_group_records_success() -> None:
    records = [
        {"category": "fruit", "name": "apple"},
        {"category": "veg", "name": "carrot"},
        {"category": "fruit", "name": "banana"},
    ]
    grouped = group_records(records, "category")
    assert grouped == {
        "fruit": [
            {"category": "fruit", "name": "apple"},
            {"category": "fruit", "name": "banana"},
        ],
        "veg": [
            {"category": "veg", "name": "carrot"},
        ],
    }


def test_group_records_missing_key_error() -> None:
    records = [
        {"name": "banana"},
    ]
    with pytest.raises(ValidationError) as exc_info:
        group_records(records, "category")
    assert exc_info.value.field == "category"
    assert "Missing" in exc_info.value.message
