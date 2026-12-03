import pytest
from src.errors import ValidationError
from src.validator import FieldRule, anonymize_record, anonymize_records


def test_anonymize_record_basic():
    schema = {
        "username": FieldRule(field_type=str, required=True),
        "password": FieldRule(field_type=str, required=True, redact=True),
        "api_key": FieldRule(field_type=str, required=False, redact=True, mask_value="SECRET"),
        "age": FieldRule(field_type=int, required=True),
    }
    record = {
        "username": "alice",
        "password": "super_secret_123",
        "api_key": "key_abc123",
        "age": 30,
    }
    result = anonymize_record(record, schema)
    assert result["username"] == "alice"
    assert result["password"] == "*****"
    assert result["api_key"] == "SECRET"
    assert result["age"] == 30


def test_anonymize_records_sequence():
    schema = {
        "email": FieldRule(field_type=str, required=True, redact=True, mask_value="***@***.com"),
        "score": FieldRule(field_type=float, required=True),
    }
    records = [
        {"email": "alice@example.com", "score": 95.5},
        {"email": "bob@example.com", "score": 88.0},
    ]
    result = anonymize_records(records, schema)
    assert result[0] == {"email": "***@***.com", "score": 95.5}
    assert result[1] == {"email": "***@***.com", "score": 88.0}


def test_anonymize_record_extra_fields():
    schema = {
        "name": FieldRule(field_type=str, required=True),
    }
    record = {"name": "Test", "extra_token": "secret_token"}
    # Extra fields without schema rules are preserved as-is unless configured otherwise
    result = anonymize_record(record, schema)
    assert result["name"] == "Test"
    assert result["extra_token"] == "secret_token"


def test_anonymize_record_invalid_type():
    schema = {"name": FieldRule(field_type=str, required=True)}
    with pytest.raises(ValidationError):
        anonymize_record("not-a-dict", schema)  # type: ignore


def test_anonymize_record_missing_field_graceful():
    schema = {
        "secret": FieldRule(field_type=str, required=False, redact=True),
    }
    record = {}
    result = anonymize_record(record, schema)
    assert "secret" not in result or result["secret"] is None
