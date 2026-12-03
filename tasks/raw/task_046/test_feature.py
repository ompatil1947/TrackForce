"""Tests for configuration threshold alerts and limits enforcement."""

import pytest
from src.errors import ValidationError
from src.validator import FieldRule, check_threshold_alerts, validate_record


def test_check_threshold_alerts_warning() -> None:
    records = [
        {"cpu_usage": 75, "memory_usage": 60},
        {"cpu_usage": 92, "memory_usage": 85},
    ]
    thresholds = {
        "cpu_usage": {"min_warning": 70, "max_warning": 90, "max_critical": 95},
        "memory_usage": {"max_warning": 80, "max_critical": 90},
    }
    alerts = check_threshold_alerts(records, thresholds, raise_on_critical=False}
    assert len(alerts) == 2
    assert alerts[0]["field"] == "cpu_usage"
    assert alerts[0]["level"] == "warning"
    assert alerts[0]["record_index"] == 0
    assert alerts[1]["field"] == "cpu_usage"
    assert alerts[1]["level"] == "warning"
    assert alerts[1]["record_index"] == 1


def test_check_threshold_alerts_critical() -> None:
    record = {"temperature": 105.5}
    thresholds = {
        "temperature": {"max_warning": 90.0, "max_critical": 100.0}
    }
    alerts = check_threshold_alerts(record, thresholds, raise_on_critical=False)
    assert len(alerts) == 1
    assert alerts[0]["field"] == "temperature"
    assert alerts[0]["level"] == "critical"
    assert alerts[0]["value"] == 105.5


def test_check_threshold_alerts_raise_on_critical() -> None:
    record = {"disk_usage": 99}
    thresholds = {
        "disk_usage": {"max_critical": 95}
    }
    with pytest.raises(ValidationError) as exc_info:
        check_threshold_alerts(record, thresholds, raise_on_critical=True)
    assert exc_info.value.field == "disk_usage"
    assert "critical" in exc_info.value.message.lower()


def test_check_threshold_alerts_single_dict() -> None:
    record = {"connections": 500}
    thresholds = {
        "connections": {"min_warning": 100, "max_warning": 400}
    }
    alerts = check_threshold_alerts(record, thresholds)
    assert len(alerts) == 1
    assert alerts[0]["record_index"] == 0
    assert alerts[0]["level"] == "warning"


def test_check_threshold_alerts_missing_field() -> None:
    record = {"other": 10}
    thresholds = {
        "absent_field": {"max_critical": 50}
    }
    alerts = check_threshold_alerts(record, thresholds)
    assert alerts == []
