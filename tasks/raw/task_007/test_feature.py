import os
from pathlib import Path
import pytest

from src.errors import ConfigError, ValidationError
from src.validator import FieldRule, describe_schema
from src.loader import expand_environment_variables, load_config_with_env


def test_expand_environment_variables_basic(monkeypatch):
    monkeypatch.setenv("TEST_HOST", "localhost")
    monkeypatch.setenv("TEST_PORT", "8080")
    data = {
        "host": "$TEST_HOST",
        "port": "${TEST_PORT}",
        "url": "http://${TEST_HOST}:${TEST_PORT}/api",
        "missing": "${NON_EXISTENT:-default_val}"
    }
    expanded = expand_environment_variables(data)
    assert expanded["host"] == "localhost"
    assert expanded["port"] == "8080"
    assert expanded["url"] == "http://localhost:8080/api"
    assert expanded["missing"] == "default_val"


def test_expand_environment_variables_nested():
    environ = {"APP_ENV": "production", "DB_USER": "admin"}
    data = {
        "environment": "$APP_ENV",
        "database": {
            "user": "$DB_USER",
            "pass": "${DB_PASS:-secret}"
        },
        "tags": ["$APP_ENV", "static"]
    }
    expanded = expand_environment_variables(data, environ=environ)
    assert expanded["environment"] == "production"
    assert expanded["database"]["user"] == "admin"
    assert expanded["database"]["pass"] == "secret"
    assert expanded["tags"] == ["production", "static"]


def test_expand_environment_variables_strict():
    data = {"val": "${STRICT_MISSING}"}
    with pytest.raises(ConfigError):
        expand_environment_variables(data, environ={}, strict=True)


def test_load_config_with_env_json(tmp_path, monkeypatch):
    p = tmp_path / "config.json"
    p.write_text('{"host": "$CFG_HOST", "timeout": 30}', encoding="utf-8")
    monkeypatch.setenv("CFG_HOST", "127.0.0.1")
    
    res = load_config_with_env(p)
    assert res["host"] == "127.0.0.1"
    assert res["timeout"] == 30


def test_describe_schema():
    schema = {
        "age": FieldRule(field_type=int, required=True, min_value=0, max_value=120),
        "name": FieldRule(field_type=str, default="Anonymous", allow_empty=False),
    }
    desc = describe_schema(schema)
    assert "age" in desc
    assert desc["age"]["field_type"] == "int"
    assert desc["age"]["required"] is True
    assert desc["age"]["min_value"] == 0
    assert desc["name"]["default"] == "Anonymous"
