"""Tests for configuration deduplication and unique key constraint enforcement."""

import pytest
from src.errors import ValidationError
from src.dedup import find_duplicates, deduplicate_records


def test_find_duplicates_basic():
    records = [
        {"id": 1, "name": "alpha"},
        {"id": 2, "name": "beta"},
        {"id": 1, "name": "gamma"},
    ]
    dups = find_duplicates(records, ["id"])
    assert len(dups) == 1
    key, matches = dups[0]
    assert key == (1,)
    assert len(matches) == 2
    assert matches[0]["name"] == "alpha"
    assert matches[1]["name"] == "gamma"


def test_find_duplicates_composite_key():
    records = [
        {"env": "prod", "region": "us", "val": 10},
        {"env": "prod", "region": "us", "val": 20},
        {"env": "dev", "region": "us", "val": 30},
    ]
    dups = find_duplicates(records, ["env", "region"])
    assert len(dups) == 1
    assert dups[0][0] == ("prod", "us")
    assert len(dups[0][1]) == 2


def test_deduplicate_records_keep_first():
    records = [
        {"code": "A", "value": 100},
        {"code": "B", "value": 200},
        {"code": "A", "value": 300},
    ]
    result = deduplicate_records(records, ["code"], keep="first")
    assert len(result) == 2
    assert result[0] == {"code": "A", "value": 100}
    assert result[1] == {"code": "B", "value": 200}


def test_deduplicate_records_keep_last():
    records = [
        {"code": "A", "value": 100},
        {"code": "B", "value": 200},
        {"code": "A", "value": 300},
    ]
    result = deduplicate_records(records, ["code"], keep="last")
    assert len(result) == 2
    assert result[0] == {"code": "B", "value": 200}
    assert result[1] == {"code": "A", "value": 300}


def test_deduplicate_records_raise():
    records = [
        {"code": "A", "value": 100},
        {"code": "A", "value": 300},
    ]
    with pytest.raises(ValidationError):
        deduplicate_records(records, ["code"], keep="raise")


def test_invalid_keep_strategy():
    with pytest.raises((ValueError, ConfigError)):
        deduplicate_records([], ["code"], keep="middle")
