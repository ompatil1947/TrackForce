# Feature: Configuration Query and Filtering Utility

## Overview
Add a configuration query and filtering utility to `src/validator.py` (and export it in `src/__init__.py`) that allows filtering a sequence of validated configuration records based on flexible criteria (such as exact matches, ranges, or custom predicate functions).

## Requirements

1. Add `filter_records` function to `src/validator.py`:
   ```python
   def filter_records(
       records: Iterable[Dict[str, Any]],
       criteria: Dict[str, Any],
   ) -> List[Dict[str, Any]]:
   ```
   - `records`: An iterable of dictionaries (typically validated configuration records).
   - `criteria`: A dictionary mapping field names to filter conditions.
     - If a criterion value is a callable (e.g. `lambda x: x > 10`), include the record if `criterion(record[field])` returns truthy.
     - If a criterion value is a tuple/list of two elements `(min_val, max_val)`, include the record if `min_val <= record[field] <= max_val`.
     - Otherwise, perform an exact equality match (`record[field] == criterion_value`).
   - If a record does not contain the specified field, it should be excluded without raising an error.
   - Returns a list of matching records preserving their original order.

2. Export `filter_records` in `src/__init__.py`.

3. Add robust validation and type handling. If `criteria` is not a dictionary, raise `ValidationError` or appropriate error.
