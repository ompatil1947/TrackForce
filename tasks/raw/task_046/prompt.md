# Feature: Configuration Threshold Alerts and Limits Enforcement Utility

## Overview
Add a new utility function `check_threshold_alerts(records: Union[Dict[str, Any], List[Dict[str, Any]]], alerts: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]` in `src/validator.py` (and export it in `src/__init__.py`) that evaluates numeric configuration records against specified warning and critical threshold rules. If any configured threshold is breached, the function can either collect/return alert reports or raise a `ValidationError` / `ConfigError` depending on options, or return a structured list of triggered alert dictionaries.

## Specification
Add `check_threshold_alerts` to `src/validator.py` with signature:
```python
def check_threshold_alerts(
    records: Union[Dict[str, Any], List[Dict[str, Any]]],
    thresholds: Dict[str, Dict[str, Union[float, int]]],
    raise_on_critical: bool = False,
) -> List[Dict[str, Any]]:
```

### Parameters
- `records`: A single configuration dictionary or list of configuration dictionaries (already validated or raw).
- `thresholds`: A dictionary mapping field names to threshold rules. Each threshold rule is a dictionary that may contain:
  - `"min_warning"`: float/int
  - `"max_warning"`: float/int
  - `"min_critical"`: float/int
  - `"max_critical"`: float/int
- `raise_on_critical`: If `True`, encountering any critical threshold breach must raise a `ValidationError` (or `ConfigError`). If `False`, critical breaches are included in the returned alert list.

### Return Value
Returns a list of alert dictionaries, each containing:
- `"field"`: `str` (the field name)
- `"level"`: `str` (`"warning"` or `"critical"`)
- `"value"`: `Any` (the offending value)
- `"message"`: `str` (descriptive message)
- `"record_index"`: `int` (index of the record in the list, or `0` if single dict)

### Edge Cases & Errors
- If `raise_on_critical=True` and a critical threshold is breached, raise `ValidationError` with the field name and message.
- If a field specified in `thresholds` is missing or `None` in a record, skip threshold checking for that field.
- If values cannot be interpreted as numbers when checking thresholds, raise `ValidationError`.
