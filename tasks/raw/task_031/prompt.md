# Feature: Configuration Dependency and Conditional Rule Enforcement Engine

## Background & Objective
In advanced configuration validation workflows, certain fields depend on the values or presence of other fields in the same record (e.g., if `auth_type` is `"oauth"`, then `oauth_client_id` and `oauth_secret` become required; or if `enable_ssl` is `True`, `ssl_cert_path` must be provided and cannot be empty). 

Your task is to implement a conditional validation feature that extends `src/validator.py` and is re-exported from `src/__init__.py`. This feature enables defining inter-field rules (conditional dependencies and mutual exclusions) on schemas or records without breaking any existing validation rules or public APIs.

## Specifications

### 1. New Abstraction & Error Handling (`src/errors.py` or `src/validator.py`)|
- Use existing `ValidationError(field, message)` when conditional rules fail.

### 2. New Validation Enhancements in `src/validator.py`
Implement support for conditional field rules and schema-level conditional checks. You need to add:
- A new dataclass or extension to `FieldRule` (or a schema-level validator extension) or a new function:
  `def validate_record_conditional(record: Dict[str, Any], schema: Dict[str, FieldRule], conditions: List[Dict[str, Any]], allow_extra: bool = False) -> Dict[str, Any]`
- Or support a `conditional_rules` parameter in `validate_record` / `validate_records` / a dedicated helper function.

Let's define a clean helper and exported functions in `src/validator.py`:
- `ConditionalRule`: A dataclass or specification representing a rule such as:
  - `when_field`: str
  - `equals`: Any (optional value match)
  - `requires`: List[str] (fields that become required when condition holds)
  - `excludes`: List[str] (fields that cannot be present when condition holds)
- `validate_record(record: Dict[str, Any], schema: Dict[str, FieldRule], allow_extra: bool = False, conditional_rules: Optional[Iterable[Any]] = None) -> Dict[str, Any]` (update existing `validate_record` signature or keep backwards-compatible with an optional `conditional_rules: Optional[Iterable[Any]] = None` keyword argument).

Let's formalize `ConditionalRule` in `src/validator.py`:
```python
@dataclass(frozen=True)
class ConditionalRule:
    field: str
    is_equal: Any
    required_fields: Sequence[str] = ()
    forbidden_fields: Sequence[str] = ()
```

When evaluating `validate_record`:
1. If `conditional_rules` are provided, for each `ConditionalRule`:
   - Check if the rule's `field` in the record (after coercion or raw) matches `is_equal`.
   - If matching, ensure all `required_fields` are present in the record (and not None/empty unless allowed) and raise `ValidationError(req_field, "...")` if missing.
   - Ensure all `forbidden_fields` are absent (or None) in the record and raise `ValidationError(forbid_field, "...")` if present.

### 3. Re-export in `src/__init__.py`
Export `ConditionalRule` alongside existing items.

## Files to Modify
1. `src/validator.py`
2. `src/__init__.py`
