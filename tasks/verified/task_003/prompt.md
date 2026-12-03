# Feature: Custom Field Validation Validators and Field Transformation Transformers

## Overview
Extend the `config_parser` library to support advanced schema validation features: custom validator callables per field rule, and pre-coercion field transformers (e.g., stripping whitespace, lowercasing, or cleaning currency strings before parsing).

## Requirements

1. **`FieldRule` Update (`src/validator.py`)**:
   Add two optional parameters to `FieldRule` dataclass:
   - `validator: Optional[Callable[[Any], bool]] = None` (or raise `ValidationError` with custom message if it returns `False` or raises an exception).
   - `transformer: Optional[Callable[[Any], Any]] = None` (applied to raw input values *before* type coercion or presence checking).
   
   *Note*: Ensure `FieldRule` remains a frozen dataclass with default values so all existing instantiations and positional/keyword arguments continue to work.

2. **Validation and Transformation Flow (`src/validator.py`)**:
   - When validating a record, if a field has a `transformer`, apply `rule.transformer(raw)` first. If the transformer raises an exception or returns a value, use that transformed value for presence check and coercion.
   - If a field rule specifies a custom `validator` callable `rule.validator(value)` (run on the successfully coerced and range/choice-checked value), and it returns `False`, raise `ValidationError(field_name, f"Failed custom validation for field '{field_name}'.")`.
   - If `rule.validator(value)` raises a `ValidationError`, re-raise it directly.

3. **Backward Compatibility**:
   - All existing tests and usages of `load_json`, `load_csv`, `load_config`, `FieldRule`, `validate_record`, and `validate_records` must remain fully intact and unbroken.
