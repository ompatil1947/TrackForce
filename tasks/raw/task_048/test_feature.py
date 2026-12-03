"""Tests for configuration quota enforcement feature."""

from pathlib import Path
import pytest

from src.errors import ValidationError, ConfigError
from src.validator import FieldRule
from src.quotas import QuotaRule, enforce_quotas, load_and_enforce


def test_quota_max_count_success():
    records = [
        {"service": "api", "cost": 10},
        {"service": "db", "cost": 20},
    ]
    quotas = [QuotaRule(max_count=5, message="Too many services")]
    res = enforce_quotas(records, quotas)
    assert len(res) == 2


def test_quota_max_count_exceeded():
    records = [
        {"service": "api", "cost": 10},
        {"service": "db", "cost": 20},
        {"service": "cache", "cost": 5},
    ]
    quotas = [QuotaRule(max_count=2, message="Max 2 services allowed")]
    with pytest.raises(ValidationError) as excinfo:
        enforce_quotas(records, quotas)
    assert "Max 2 services allowed" in str(excinfo.value)


def test_quota_max_sum():
    records = [
        {"item": "a", "memory_mb": 500},
        {"item": "b", "memory_mb": 700},
    ]
    # Max sum memory allowed is 1000
    quotas = [QuotaRule(field="memory_mb", max_sum=1000.0, message="Memory quota exceeded")]
    with pytest.raises(ValidationError) as excinfo:
        enforce_quotas(records, quotas)
    assert "Memory quota exceeded" in str(excinfo.value)


def test_quota_scoped_rule():
    records = [
        {"region": "us-east", "bandwidth": 80},
        {"region": "us-east", "bandwidth": 30},
        {"region": "eu-west", "bandwidth": 500},
    ]
    # US-East bandwidth sum limit is 100
    quotas = [
        QuotaRule(
            field="bandwidth",
            max_sum=100.0,
            scope_field="region",
            scope_value="us-east",
            message="US-East bandwidth limit reached",
        )
    ]
    with pytest.raises(ValidationError) as excinfo:
        enforce_quotas(records, quotas)
    assert "US-East bandwidth limit reached" in str(excinfo.value)


def test_load_and_enforce_json(tmp_path: Path):
    p = tmp_path / "config.json"
    p.write_text('[{"name": "job1", "weight": 10}, {"name": "job2", "weight": 15}]', encoding="utf-8")
    
    quotas = [QuotaRule(field="weight", max_sum=50.0)]
    schema = {"name": FieldRule(str), "weight": FieldRule(int, min_value=0)}
    
    res = load_and_enforce(p, quotas, schema=schema)
    assert len(res) == 2
    assert res[0]["weight"] == 10
