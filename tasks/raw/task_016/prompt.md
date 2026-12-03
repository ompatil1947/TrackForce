# Feature: Configuration Query and Filtering Engine

Implement a robust configuration query and filtering engine in `src/query.py` and integrate it into package exports in `src/__init__.py`. This engine allows filtering, sorting, selecting, and aggregating validated configuration records (or raw configuration dictionaries/lists) using declarative query descriptors or fluent query builders.

## Requirements

1. Create `src/query.py` providing:
   - **`ConfigQuery`**: A class that wraps a list of configuration records (dicts) and supports method chaining (fluent API) as well as direct evaluation.
     - `__init__(self, records: Union[Dict[str, Any], Iterable[Dict[str, Any]]])` (Accepts either a single record dict or an iterable/list of records, normalizing internally to a list of dicts).
     - `filter_by(self, **criteria: Any) -> 'ConfigQuery'`: Filters records where `record.get(key) == value` for each provided keyword argument. Supports exact matches and dot notation or simple field access.
     - `filter_expr(self, predicate: Callable[[Dict[str, Any]], bool]) -> 'ConfigQuery'`: Filters records using a custom callable predicate.
     - `sort_by(self, field: str, descending: bool = False) -> 'ConfigQuery'`: Sorts records by the specified field. Handles missing fields gracefully (sorting them last or first consistently).
     - `limit(self, count: int) -> 'ConfigQuery'`: Restricts the number of records to at most `count`.
     - `offset(self, start: int) -> 'ConfigQuery'`: Skips the first `start` records.
     - `select(self, *fields: str) -> 'ConfigQuery'`: Projects records to include only the specified fields.
     - `all(self) -> List[Dict[str, Any]]`: Returns the resulting list of record dictionaries.
     - `first(self) -> Optional[Dict[str, Any]]`: Returns the first matching record dictionary or `None` if empty.
     - `aggregate(self, field: str, func: str) -> Any`: Computes an aggregation over a numeric field (`'sum'`, `'avg'`, `'min'`, `'max'`, `'count'`). Raises `ConfigError` or `ValueError` if the field cannot be aggregated or is unknown.
   - **`query_records(records: Union[Dict[str, Any], Iterable[Dict[str, Any]]], **criteria: Any) -> List[Dict[str, Any]]`**: Convenience function to filter records matching criteria directly.

2. Update `src/__init__.py` to export `ConfigQuery` and `query_records` in `__all__` and module namespace.

3. Ensure complete backward compatibility with all existing loaders, validators, and exception classes.
