# Feature: Configuration Anonymization and Sensitive Data Redaction

## Overview
Add configuration anonymization and sensitive field redaction capabilities to the `config_parser` package. Users often need to sanitize configuration records (e.g. before logging, exporting, or debugging) by masking or hashing sensitive fields like passwords, API keys, tokens, or PII.

## Requirements

1. Modify `src/validator.py` to add:
   - A new parameter or attribute support or extension to `FieldRule` (or a dedicated helper function `anonymize_record` / `anonymize_records`). Let's implement schema-driven or rule-driven field redaction/anonymization in `src/validator.py` or a new module. Wait, per MEDIUM difficulty rules, we must touch **exactly 2 source files under `src/`**. Let's touch `src/errors.py` (if needed, or `src/validator.py` and `src/loader.py`, or `src/validator.py` and `src/errors.py`). Wait, `src/validator.py` handles schemas and record processing. Let's add redaction settings directly into `FieldRule` (e.g. `redact: bool = False`, `mask_char: str = "*"`) and add `anonymize_record` / `anonymize_records` functions in `src/validator.py`, and expose them in `src/__init__.py`.
   - Wait, let's look at the files: `src/validator.py` and `src/__init__.py`? Or `src/validator.py` and `src/errors.py`? Let's check: touching `src/validator.py` and `src/__init__.py` touches 2 source files under `src/`!

2. Detailed Specifications:
   - Update `FieldRule` dataclass in `src/validator.py` to include:
     - `redact: bool = False` (whether the field should be masked/redacted during anonymization)
     - `mask_value: Optional[Any] = None` (custom replacement value for redaction, e.g. `"[REDACTED]"`; defaults to `"*****"` for strings or appropriate type-safe defaults if `redact=True`).
   - Implement `anonymize_record(record: Dict[str, Any], schema: Dict[str, FieldRule]) -> Dict[str, Any]`:
     - Takes a validated or raw record dictionary and a schema dictionary.
     - Returns a new dictionary where any field marked with `FieldRule(redact=True)` has its value replaced by its `mask_value` (or `"*****"` if `mask_value is None`).
     - If `allow_extra` or unmapped fields exist, they are preserved or handled safely without raising errors.
     - Raises `ValidationError` if `record` is not a dict or if schema processing encounters issues.
   - Implement `anonymize_records(records: Iterable[Dict[str, Any]], schema: Dict[str, FieldRule]) -> List[Dict[str, Any]]:`
     - Applies `anonymize_record` across a sequence of records.
   - Export `anonymize_record` and `anonymize_records` in `src/__init__.py`.

3. Error Handling:
   - Raise `ValidationError` if inputs are invalid (e.g., non-dictionary record passed to `anonymize_record`).
