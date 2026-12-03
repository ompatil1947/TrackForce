"""Tests for conditional configuration rule validation."""

import pytest

from src.errors import ValidationError
from src.validator import FieldRule, ConditionalRule, validate_record, validate_records


def test_conditional_rule_required_success():
    schema = {
        "auth_type": FieldRule(field_type=str, required=True),
        "api_key": FieldRule(field_type=str, required=False, default=None),
        "oauth_secret": FieldRule(field_type=str, required=False, default=None),
    }
    conditional_rules = [
        ConditionalRule(
            field="auth_type",
            is_equal="oauth",
            required_fields=("oauth_secret",),
        )
    ]
    record = {"auth_type": "oauth", "oauth_secret": "secret123"}
    res = validate_record(record, schema, allow_extra=False, conditional_rules=conditional_rules)
    assert res["auth_type"] == "oauth"
    assert res["oauth_secret"] == "secret123"


def test_conditional_rule_required_missing_raises():
    schema = {
        "auth_type": FieldRule(field_type=str, required=True),
        "oauth_secret": FieldRule(field_type=str, required=False, default=None),
    }
    conditional_rules = [
        ConditionalRule(
            field="auth_type",
            is_equal="oauth",
            required_fields=("oauth_secret",),
        )
    ]
    record = {"auth_type": "oauth"}
    with pytest.raises(ValidationError) as exc_info:
        validate_record(record, schema, allow_extra=False, conditional_rules=conditional_rules)
    assert exc_info.value.field == "oauth_secret"


def test_conditional_rule_forbidden_success():
    schema = {
        "mode": FieldRule(field_type=str, required=True),
        "debug_port": FieldRule(field_type=int, required=False, default=None),
    }
    conditional_rules = [
        ConditionalRule(
            field="mode",
            is_equal="production",
            forbidden_fields=("debug_port",),
        )
    ]
    record = {"mode": "production", "debug_port": None}
    res = validate_record(record, schema, allow_extra=False, conditional_rules=conditional_rules)
    assert res["mode"] == "production"


def test_conditional_rule_forbidden_present_raises():
    schema = {
        "mode": FieldRule(field_type=str, required=True),
        "debug_port": FieldRule(field_type=int, required=False, default=None),
    }
    conditional_rules = [
        ConditionalRule(
            field="mode",
            is_equal="production",
            forbidden_fields=("debug_port",),
        )
    ]
    record = {"mode": "production", "debug_port": 8080}
    with pytest.raises(ValidationError) as exc_info:
        validate_record(record, schema, allow_extra=False, conditional_rules=conditional_rules)
    assert exc_info.value.field == "debug_port"


def test_validate_records_with_conditionals():
    schema = {
        "type": FieldRule(field_type=str, required=True),
        "value": FieldRule(field_type=int, required=False, default=0),
    }
    conditional_rules = [
        ConditionalRule(
            field="type",
            is_equal="special",
            required_fields=("value",),
        )
    ]
    records = [
        {"type": "normal", "value": None},
        {"type": "special", "value": 42},
    ]
    validated = validate_records(records, schema, allow_extra=False, conditional_rules=conditional_rules)
    assert len(validated) == 2
    assert validated[0]["type"] == "normal"
    assert validated[1]["value"] == 42
