"""Tests for configuration flattening and unflattening features."""

import pytest
from src.errors import ConfigError
from src.loader import flatten_config, unflatten_config


def test_flatten_config_basic() -> None:
    nested = {
        "server": {
            "host": "127.0.0.1",
            "port": 8080,
        },
        "debug": True,
    }
    flat = flatten_config(nested)
    assert flat == {
        "server.host": "127.0.0.1",
        "server.port": 8080,
        "debug": True,
    }


def test_unflatten_config_basic() -> None:
    flat = {
        "server.host": "127.0.0.1",
        "server.port": 8080,
        "debug": True,
    }
    nested = unflatten_config(flat)
    assert nested == {
        "server": {
            "host": "127.0.0.1",
            "port": 8080,
        },
        "debug": True,
    }


def test_flatten_custom_separator() -> None:
    nested = {"db": {"name": "test"}}
    assert flatten_config(nested, separator="__") == {"db__name": "test"}
    assert unflatten_config({"db__name": "test"}, separator="__") == nested


def test_flatten_invalid_input() -> None:
    with pytest.raises(ConfigError):
        flatten_config([1, 2, 3])  # type: ignore


def test_unflatten_conflict_raises_error() -> None:
    flat = {
        "a": 1,
        "a.b": 2,
    }
    with pytest.raises(ConfigError):
        unflatten_config(flat)
