"""Schema validation and type coercion for configuration records."""

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Sequence, Type

from src.errors import ValidationError


@dataclass(frozen=True)
class FieldRule:
    """Validation specification for a single configuration field."""

    field_type: Type[Any] = str
    required: bool = True
    default: Any = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    choices: Optional[Sequence[Any]] = None
    allow_empty: bool = False


def _coerce_value(field: str, raw: Any, target_type: Type[Any]) -> Any:
    """Coerce a raw value (typically from JSON or CSV) into target_type."""
    if target_type is bool:
        if isinstance(raw, bool):
            return raw
        if isinstance(raw, str):
            lowered = raw.strip().lower()
            if lowered in {"true", "1", "yes", "on"}:
                return True
            if lowered in {"false", "0", "no", "off"}:
                return False
        raise ValidationError(field, f"Cannot interpret '{raw}' as bool.")

    if target_type is int:
        if isinstance(raw, bool):
            raise ValidationError(field, "Boolean is not a valid int.")
        try:
            return int(raw)
        except (TypeError, ValueError) as exc:
            raise ValidationError(field, f"Cannot interpret '{raw}' as int.") from exc

    if target_type is float:
        if isinstance(raw, bool):
            raise ValidationError(field, "Boolean is not a valid float.")
        try:
            return float(raw)
        except (TypeError, ValueError) as exc:
            raise ValidationError(field, f"Cannot interpret '{raw}' as float.") from exc

    if target_type is str:
        return str(raw)

    if not isinstance(raw, target_type):
        raise ValidationError(field, f"Expected {target_type.__name__}, got {type(raw).__name__}.")
    return raw


def validate_record(
    record: Dict[str, Any],
    schema: Dict[str, FieldRule],
    allow_extra: bool = False,
) -> Dict[str, Any]:
    """Validate and normalize a single configuration dictionary against schema."""
    if not isinstance(record, dict):
        raise ValidationError("<record>", "Record must be a dictionary.")

    if not allow_extra:
        extra_keys = sorted(set(record.keys()) - set(schema.keys()))
        if extra_keys:
            raise ValidationError(extra_keys[0], f"Unexpected field '{extra_keys[0]}'.")

    normalized: Dict[str, Any] = {}
    if allow_extra:
        for key, value in record.items():
            if key not in schema:
                normalized[key] = value

    for field_name, rule in schema.items():
        present = field_name in record and record[field_name] is not None
        if present and isinstance(record[field_name], str) and record[field_name] == "":
            if not rule.allow_empty:
                present = False

        if not present:
            if rule.default is not None:
                normalized[field_name] = rule.default
                continue
            if rule.required:
                raise ValidationError(field_name, "Missing required field.")
            normalized[field_name] = None
            continue

        value = _coerce_value(field_name, record[field_name], rule.field_type)
        if rule.field_type is str and not rule.allow_empty and not value.strip():
            raise ValidationError(field_name, "String value cannot be blank.")

        if rule.min_value is not None and value < rule.min_value:
            raise ValidationError(field_name, f"Value {value} is below minimum {rule.min_value}.")
        if rule.max_value is not None and value > rule.max_value:
            raise ValidationError(field_name, f"Value {value} exceeds maximum {rule.max_value}.")
        if rule.choices is not None and value not in rule.choices:
            raise ValidationError(
                field_name, f"Value '{value}' must be one of {list(rule.choices)}."
            )
        normalized[field_name] = value

    return normalized


def validate_records(
    records: Iterable[Dict[str, Any]],
    schema: Dict[str, FieldRule],
    allow_extra: bool = False,
) -> List[Dict[str, Any]]:
    """Validate and normalize a sequence of configuration dictionaries."""
    return [validate_record(rec, schema, allow_extra=allow_extra) for rec in records]
