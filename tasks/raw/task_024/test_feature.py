"""Tests for transactional configuration updates and rollback management."""

import json
import pytest
from pathlib import Path

from src.errors import ConfigError, ValidationError
from src.validator import FieldRule
from src.transaction import ConfigTransaction, apply_transaction


@pytest.fixture
def sample_json_file(tmp_path: Path) -> Path:
    p = tmp_path / "config.json"
    data = [
        {"id": 1, "name": "Alpha", "active": True},
        {"id": 2, "name": "Beta", "active": False},
    ]
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return p


@pytest.fixture
def schema() -> dict:
    return {
        "id": FieldRule(field_type=int, required=True),
        "name": FieldRule(field_type=str, required=True, allow_empty=False),
        "active": FieldRule(field_type=bool, required=True, default=True),
    }


def test_transaction_commit_success(sample_json_file: Path, schema: dict) -> None:
    with ConfigTransaction(sample_json_file, schema=schema) as txn:
        # Modify first record name
        txn.data[0]["name"] = "Gamma"
        # Add new record
        txn.data.append({"id": 3, "name": "Delta", "active": True})

    # Verify disk state updated
    loaded = json.loads(sample_json_file.read_text(encoding="utf-8"))
    assert len(loaded) == 3
    assert loaded[0]["name"] == "Gamma"
    assert loaded[2]["name"] == "Delta"


def test_transaction_rollback_on_exception(sample_json_file: Path, schema: dict) -> None:
    original_content = sample_json_file.read_text(encoding="utf-8")

    with pytest.raises(ValueError, match="Intentional abort"):
        with ConfigTransaction(sample_json_file, schema=schema) as txn:
            txn.data[0]["name"] = "Corrupted"
            raise ValueError("Intentional abort")

    # Verify file content is strictly unchanged
    assert sample_json_file.read_text(encoding="utf-8") == original_content


def test_transaction_validation_error_rollback(sample_json_file: Path, schema: dict) -> None:
    original_content = sample_json_file.read_text(encoding="utf-8")

    with pytest.raises(ValidationError):
        with ConfigTransaction(sample_json_file, schema=schema) as txn:
            # Invalid type for 'id'
            txn.data.append({"id": "not-an-int", "name": "Invalid", "active": True})

    assert sample_json_file.read_text(encoding="utf-8") == original_content


def test_apply_transaction_helper(sample_json_file: Path, schema: dict) -> None:
    new_records = [
        {"id": 1, "name": "AlphaUpdated", "active": False}
    ]
    result = apply_transaction(sample_json_file, new_records, schema=schema)
    assert result[0]["name"] == "AlphaUpdated"
    assert result[0]["active"] is False


def test_transaction_explicit_rollback_method(sample_json_file: Path, schema: dict) -> None:
    txn = ConfigTransaction(sample_json_file, schema=schema)
    txn.data.append({"id": 99, "name": "Temp", "active": True})
    txn.rollback()
    
    # After manual rollback, data should be reset
    assert len(txn.data) == 2
