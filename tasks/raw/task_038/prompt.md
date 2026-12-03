# Feature: Configuration Deduplication Utility

## Overview
Implement a deduplication utility in `src/validator.py` called `deduplicate_records` that removes duplicate configuration records based on a specified subset of unique keys (or all keys if none are specified), preserving the order of first occurrence.

## Specifications

Add the following function to `src/validator.py` and export it in `src/__init__.py`:

```python
def deduplicate_records(
    records: Iterable[Dict[str, Any]],
    unique_keys: Optional[Sequence[str]] = None,
) -> List[Dict[str, Any]]:
    """Deduplicate a sequence of configuration dictionaries.

    If unique_keys is provided, records sharing the same values for all specified keys
    are considered duplicates, and only the first occurrence is kept.
    If unique_keys is None or empty, records that are identical across all keys
    are considered duplicates.
    """
```

### Detailed Requirements
1. **Order Preservation**: Retain the original relative order of records as they first appear in the input iterable.
2. **Key Matching**: 
   - When `unique_keys` is specified (e.g., `['id']`), two records are duplicates if their values for each key in `unique_keys` compare equal. Missing keys in records should be treated as `None` or handled robustly (comparing `record.get(k)`).
   - When `unique_keys` is not provided or empty (`None` or `[]`), two records are duplicates if they have the exact same set of keys and corresponding values across all keys in the records.
3. **Type Safety / Hashability**: Values within the comparison keys might be strings, ints, floats, booleans, or `None`. Ensure values are hashable or compared in a way that avoids unhashable type errors (e.g., converting dictionaries/lists if present, or using tuple projections of values).
4. **Exports**: Export `deduplicate_records` in `src/__init__.py` and include it in `__all__`.
