import csv
import json
from pathlib import Path
import pytest

from src.errors import ConfigError
from src.loader import export_csv, export_json, load_csv, load_json


def test_export_and_load_json_single(tmp_path: Path) -> None:
    file_path = tmp_path / "config.json"
    data = {"host": "localhost", "port": 8080, "debug": True}
    export_json(data, file_path, indent=4)
    assert file_path.is_file()

    loaded = load_json(file_path)
    assert loaded == data


def test_export_and_load_json_list(tmp_path: Path) -> None:
    file_path = tmp_path / "configs.json"
    data = [
        {"name": "service_a", "timeout": 30},
        {"name": "service_b", "timeout": 60},
    ]
    export_json(data, file_path)

    loaded = load_json(file_path)
    assert loaded == data


def test_export_and_load_csv_list(tmp_path: Path) -> None:
    file_path = tmp_path / "configs.csv"
    data = [
        {"id": "1", "role": "admin", "active": "true"},
        {"id": "2", "role": "user", "active": "false"},
    ]
    export_csv(data, file_path)
    assert file_path.is_file()

    loaded = load_csv(file_path)
    assert loaded == data


def test_export_csv_single_dict(tmp_path: Path) -> None:
    file_path = tmp_path / "single.csv"
    data = {"key1": "val1", "key2": "val2"}
    export_csv(data, file_path)

    loaded = load_csv(file_path)
    assert len(loaded) == 1
    assert loaded[0] == data


def test_export_csv_varying_keys(tmp_path: Path) -> None:
    file_path = tmp_path / "varying.csv"
    data = [
        {"a": "1", "b": "2"},
        {"b": "3", "c": "4"},
    ]
    export_csv(data, file_path)
    loaded = load_csv(file_path)
    assert len(loaded) == 2
    assert loaded[0]["a"] == "1"
    assert loaded[0]["b"] == "2"
    assert loaded[1]["c"] == "4"


def test_export_json_error(tmp_path: Path) -> None:
    bad_path = tmp_path / "nonexistent_dir" / "file.json"
    with pytest.raises(ConfigError):
        export_json({"a": 1}, bad_path)


def test_export_csv_error(tmp_path: Path) -> None:
    bad_path = tmp_path / "nonexistent_dir" / "file.csv"
    with pytest.raises(ConfigError):
        export_csv([{"a": 1}], bad_path)
