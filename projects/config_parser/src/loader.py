"""Load configuration records from JSON and CSV files."""

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Union

from src.errors import ConfigError

PathLike = Union[str, Path]


def load_json(path: PathLike) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
    """Read and parse a JSON file containing an object or a list of objects."""
    file_path = Path(path)
    if not file_path.is_file():
        raise ConfigError(f"Configuration file not found: {file_path}")
    try:
        raw = file_path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Failed to parse JSON file '{file_path}': {exc}") from exc

    if isinstance(data, dict):
        return data
    if isinstance(data, list) and all(isinstance(item, dict) for item in data):
        return data
    raise ConfigError(f"JSON file '{file_path}' must contain an object or list of objects.")


def load_csv(path: PathLike) -> List[Dict[str, str]]:
    """Read a CSV file with a header row and return a list of row dicts."""
    file_path = Path(path)
    if not file_path.is_file():
        raise ConfigError(f"Configuration file not found: {file_path}")
    try:
        with file_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None or any(not name.strip() for name in reader.fieldnames):
                raise ConfigError(f"CSV file '{file_path}' is missing a valid header row.")
            rows: List[Dict[str, str]] = []
            for row in reader:
                if None in row:
                    raise ConfigError(f"CSV file '{file_path}' contains malformed row columns.")
                rows.append(dict(row))
            return rows
    except OSError as exc:
        raise ConfigError(f"Failed to read CSV file '{file_path}': {exc}") from exc


def load_config(path: PathLike) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
    """Dispatch configuration loading by file extension (.json or .csv)."""
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    if suffix == ".json":
        return load_json(file_path)
    if suffix == ".csv":
        return load_csv(file_path)
    raise ConfigError(f"Unsupported config format '{suffix}'. Expected .json or .csv.")
