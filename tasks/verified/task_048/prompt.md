# Feature: Configuration Batch Rate-Limiting and Quota Enforcement Engine

## Overview
Implement a robust quota enforcement and rate-limiting inspection utility for configuration records. This feature evaluates groups of configuration records (or loaded configuration files) against aggregate global and scoped resource quotas (such as maximum count limits, sum limits on numeric fields, frequency caps, or restricted tag combinations), raising `ValidationError` or a specialized configuration error when limits are exceeded.

## Requirements

1. **New Module `src/quotas.py`**: Create a new module containing quota definition structures and enforcement functions:
   - `@dataclass(frozen=True) class QuotaRule`: Specifies limits for records.
     - `field: Optional[str] = None`: Target field for aggregate sum/average checks (if `None`, counts records).
     - `max_count: Optional[int] = None`: Maximum number of records matching the scope.
     - `max_sum: Optional[float] = None`: Maximum sum of values in `field` across matching records.
     - `max_mean: Optional[float] = None`: Maximum mean value in `field` across matching records.
     - `scope_field: Optional[str] = None`: Field name to group records by (e.g. category, region).
     - `scope_value: Optional[Any] = None`: Restrict quota to records where `scope_field == scope_value`.
     - `message: Optional[str] = None`: Custom error message when quota is violated.
   - `def enforce_quotas(records: Iterable[Dict[str, Any]], quotas: Iterable[QuotaRule]) -> List[Dict[str, Any]]`: Evaluates records against a sequence of `QuotaRule` objects. If any quota rule is violated, raises `ValidationError` (using the quota's field or `"<quota>"` and the failure message). If valid, returns the input records unchanged (or normalized as a list).
   - `def load_and_enforce(path: PathLike, quotas: Iterable[QuotaRule], schema: Optional[Dict[str, FieldRule]] = None, allow_extra: bool = False) -> Union[Dict[str, Any], List[Dict[str, Any]]]:` Loads a configuration file via `load_config`, optionally validates records against `schema`, enforces `quotas`, and returns the resulting records.

2. **Expose in `src/__init__.py`**:
   - Export `QuotaRule`, `enforce_quotas`, and `load_and_enforce` in `__all__` and import them in `src/__init__.py`.

3. **Error Handling & Edge Cases**:
   - If records are empty when evaluating a count/sum quota, handle gracefully (0 records, 0 sum).
   - Scoped quotas only evaluate records matching `scope_field == scope_value` (if `scope_field` is specified and present in the record).
   - Raise `ValidationError` with descriptive details when quotas are breached.
