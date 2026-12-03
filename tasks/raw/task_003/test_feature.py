"""Tests for custom validators and field transformers in FieldRule."""

import pytest
from src.errors import ValidationError
from src.validator import FieldRule, validate_record


def test_field_rule_transformer_basic():
    schema = {
        "code": FieldRule(
            field_type=str,
            transformer=lambda val: val.strip().upper() if isinstance(val, str) else val,
            choices=["ALPHA", "BETA"],
        )
    }
    record = {"code": "  alpha "}
    normalized = validate_record(record, schema)
    assert normalized["code"] == "ALPHA"


def test_field_rule_custom_validator_success():
    schema = {
        "age": FieldRule(
            field_type=int,
            min_value=0,
            validator=lambda x: x % 2 == 0,  # Must be even
        )
    }
    record = {"age": "42"}
    normalized = validate_record(record, schema)
    assert normalized["age"] == 42


def test_field_rule_custom_validator_failure():
    schema = {
        "age": FieldRule(
            field_type=int,
            min_value=0,
            validator=lambda x: x % 2 == 0,  # Must be even
        )
    }
    record = {"age": "41"}
    with pytest.raises(ValidationError) as exc_info:
        validate_record(record, schema)
    assert exc_info.value.field == "age"


def test_transformer_and_custom_validator_combined():
    # E.g. cleaning currency string '$100.50' -> float 100.50
    schema = {
        "price": FieldRule(
            field_type=float,
            transformer=lambda val: float(val.replace("$", "")) if isinstance(val, str) else val,
            validator=lambda val: val > 0.0,
        )
    }
    record = {"price": "$50.00"}
    normalized = validate_record(record, schema)
    assert normalized["price"] == 50.0


def test_validator_raises_validation_error_directly():
    def strict_validator(val):
        if "bad" in val:
            raise ValidationError("text", "Contains forbidden substring 'bad'")
        return True

    schema = {
        "text": FieldRule(
            field_type=str,
            validator=strict_validator,
        )
    }
    record = {"text": "this is bad input"}
    with pytest.raises(ValidationError) as exc_info:
        validate_record(record, schema)
    assert "Contains forbidden substring" in str(exc_info.value)
