"""Unit tests for config_parser."""

import json

import pytest

from src.errors import ConfigError, ValidationError
from src.loader import load_config, load_csv, load_json
from src.validator import FieldRule, validate_record, validate_records


def test_load_json_object_and_list(tmp_path):
    obj_file = tmp_path / "settings.json"
    obj_file.write_text(json.dumps({"host": "localhost", "port": 8080}), encoding="utf-8")
    assert load_json(obj_file) == {"host": "localhost", "port": 8080}

    list_file = tmp_path / "items.json"
    list_file.write_text(json.dumps([{"name": "a"}, {"name": "b"}]), encoding="utf-8")
    assert len(load_config(list_file)) == 2


def test_load_json_errors(tmp_path):
    with pytest.raises(ConfigError):
        load_json(tmp_path / "missing.json")

    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{not valid json", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_json(bad_json)

    scalar_json = tmp_path / "scalar.json"
    scalar_json.write_text("42", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_json(scalar_json)


def test_load_csv_success_and_errors(tmp_path):
    csv_file = tmp_path / "services.csv"
    csv_file.write_text("name,port,enabled\napi,8000,true\nworker,9000,false\n", encoding="utf-8")
    rows = load_config(csv_file)
    assert rows == [
        {"name": "api", "port": "8000", "enabled": "true"},
        {"name": "worker", "port": "9000", "enabled": "false"},
    ]

    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_csv(empty_csv)


def test_load_config_unsupported_extension(tmp_path):
    txt_file = tmp_path / "config.yaml"
    txt_file.write_text("host: localhost", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(txt_file)


def test_validate_record_coerces_types_and_applies_defaults():
    schema = {
        "name": FieldRule(field_type=str, required=True),
        "port": FieldRule(field_type=int, min_value=1, max_value=65535),
        "debug": FieldRule(field_type=bool, required=False, default=False),
        "env": FieldRule(field_type=str, choices=("dev", "staging", "prod"), default="dev"),
    }
    cleaned = validate_record({"name": "web", "port": "8080"}, schema)
    assert cleaned == {"name": "web", "port": 8080, "debug": False, "env": "dev"}

    cleaned_bool = validate_record(
        {"name": "web", "port": "443", "debug": "YES", "env": "prod"}, schema
    )
    assert cleaned_bool["debug"] is True
    assert cleaned_bool["env"] == "prod"


def test_validate_record_missing_required_raises():
    schema = {"api_key": FieldRule(field_type=str, required=True)}
    with pytest.raises(ValidationError) as exc_info:
        validate_record({}, schema)
    assert exc_info.value.field == "api_key"


def test_validate_record_range_and_choices_errors():
    schema = {
        "workers": FieldRule(field_type=int, min_value=1, max_value=16),
        "mode": FieldRule(field_type=str, choices=("fast", "safe")),
    }
    with pytest.raises(ValidationError) as low_err:
        validate_record({"workers": 0, "mode": "fast"}, schema)
    assert low_err.value.field == "workers"

    with pytest.raises(ValidationError) as choice_err:
        validate_record({"workers": 4, "mode": "turbo"}, schema)
    assert choice_err.value.field == "mode"


def test_validate_record_rejects_extra_fields_by_default():
    schema = {"host": FieldRule(field_type=str)}
    with pytest.raises(ValidationError) as exc_info:
        validate_record({"host": "localhost", "unknown": 1}, schema)
    assert exc_info.value.field == "unknown"

    allowed = validate_record({"host": "localhost", "unknown": 1}, schema, allow_extra=True)
    assert allowed == {"host": "localhost", "unknown": 1}


def test_validate_record_rejects_bool_for_int():
    schema = {"count": FieldRule(field_type=int)}
    with pytest.raises(ValidationError):
        validate_record({"count": True}, schema)


def test_validate_records_from_csv(tmp_path):
    csv_file = tmp_path / "jobs.csv"
    csv_file.write_text("name,retries,ratio\nsync,3,0.5\nbackup,0,0.25\n", encoding="utf-8")
    rows = load_csv(csv_file)
    schema = {
        "name": FieldRule(field_type=str),
        "retries": FieldRule(field_type=int, min_value=0),
        "ratio": FieldRule(field_type=float, min_value=0.0, max_value=1.0),
    }
    validated = validate_records(rows, schema)
    assert validated == [
        {"name": "sync", "retries": 3, "ratio": 0.5},
        {"name": "backup", "retries": 0, "ratio": 0.25},
    ]
