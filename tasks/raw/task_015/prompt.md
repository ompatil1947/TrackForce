# Feature: Configuration Schema Indexing and Grouping Utilities

Add configuration indexing and grouping utilities to `config_parser` to allow querying and organizing validated configuration records (or raw configuration dicts/lists) by key attributes.

## Requirements

1. Modify `src/validator.py` (or a suitable module, but keep changes to exactly 2 files: `src/validator.py` and `src/__init__.py`) to add two new functions:
   - `index_records(records: Iterable[Dict[str, Any]], key_field: str) -> Dict[Any, Dict[str, Any]]`: Takes an iterable of records (dicts) and indexes them by the unique values of `key_field`. If a duplicate key is encountered, raise `ConfigError` or `ValidationError` (or `ValueError` subclass as appropriate; let's use `ValidationError` or `ConfigError`). Specifically, raise `ValidationError(key_field, f"Duplicate key value '{val}' found.")` if duplicate keys exist. If `key_field` is missing from a record, raise `ValidationError(key_field, "Missing key field for indexing.")`.
   - `group_records(records: Iterable[Dict[str, Any]], key_field: str) -> Dict[Any, List[Dict[str, Any]]]` : Takes an iterable of records and groups them by the values of `key_field`. If `key_field` is missing from a record, raise `ValidationError(key_field, "Missing key field for grouping.")`.

2. Update `src/__init__.py` to export both `index_records` and `group_records` in `__all__` and import them from `src.validator`.

3. Ensure all existing functionality and public APIs remain 100% backward compatible.
