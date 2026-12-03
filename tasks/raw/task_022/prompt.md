# Feature: Configuration Schema Migration and Version Upgrader

Add a configuration migration utility function to `src/validator.py` (and export it in `src/__init__.py`) that allows upgrading a configuration record or a sequence of configuration records from an older schema version format to a newer schema version format via a dictionary of field renames, default injections, and transformation/mapping functions.

### Specifications

Add the following function in `src/validator.py`:

```python
def migrate_record(
    record: Dict[str, Any],
    migrations: Dict[str, Any],
    allow_extra: bool = True
) -> Dict[str, Any]:
    """Migrate a configuration record given a migration specification dict."""
```

And:

```python
def migrate_records(
    records: Iterable[Dict[str, Any]],
    migrations: Dict[str, Any],
    allow_extra: bool = True
) -> List[Dict[str, Any]]:
    """Migrate a sequence of configuration records given a migration specification dict."""
```

### Migration Specification Format (`migrations`)
The `migrations` dictionary supports the following keys/specifications:
1. `"renames"`: `Dict[str, str]` mapping old field names to new field names. If an old key exists in the record, its value is moved to the new key name.
2. `"defaults"`: `Dict[str, Any]` specifying default values to inject if a field is missing or its value is `None` in the record.
3. `"transforms"`: `Dict[str, Callable[[Any], Any]]` mapping field names to unary callable functions that transform the field value.
4. `"drop"`: `Sequence[str]` specifying field names to remove from the record during migration.

### Behavior & Error Handling
- If `record` is not a `dict`, raise `ValidationError("<record>", "Record must be a dictionary.")`.
- If a transform function raises an exception or fails, or if migration encounters issues, raise `ValidationError` with appropriate field and message.
- Export `migrate_record` and `migrate_records` in `src/__init__.py` and `__all__`.
