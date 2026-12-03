"""Tests for configuration metadata annotation and profile tagging feature."""

import pytest
from pathlib import Path
from src.errors import ValidationError, ConfigError
from src.validator import FieldRule, validate_record, annotate_record, annotate_records
from src.loader import load_and_tag_config


def test_annotate_record_basic():
    record = {"name": "prod-db", "port": 5432}
    tags = {"env": "production", "tier": "backend"}
    annotated = annotate_record(record, tags, prefix="_tag_")
    assert annotated["name"] == "prod-db"
    assert annotated["port"] == 5432
    assert annotated["_tag_env"] == "production"
    assert annotated["_tag_tier"] == "backend"


def test_annotate_record_custom_prefix():
    record = {"service": "auth"}
    tags = {"region": "us-west"}
    annotated = annotate_record(record, tags, prefix="meta:")
    assert annotated["meta:region"] == "us-west"


def test_annotate_record_validation_error():
    with pytest.raises(ValidationError):
        annotate_record(["not", "a", "dict"], {"a": "b"})


def test_annotate_records_with_callable():
    records = [
        {"name": "service-a", "load": 120},
        {"name": "service-b", "load": 45},
    ]

    def tag_generator(rec):
        if rec["load"] > 100:
            return {"status": "heavy"}
        return {"status": "normal"}

    annotated_list = annotate_records(records, tag_generator, prefix="meta_")
    assert annotated_list[0]["meta_status"] == "heavy"
    assert annotated_list[1]["meta_status"] == "normal"


def test_load_and_tag_config_json(tmp_path: Path):
    p = tmp_path / "config.json"
    p.write_text('{"host": "localhost", "port": 8080}', encoding="utf-8")

    result = load_and_tag_config(p, {"source": "file"}, prefix="tag_")
    assert isinstance(result, dict)
    assert result["host"] == "localhost"
    assert result["tag_source"] == "file"


def test_load_and_tag_config_not_found(tmp_path: Path):
    missing = tmp_path / "nonexistent.json"
    with pytest.raises(ConfigError):
        load_and_tag_config(missing, {"a": "1"})
