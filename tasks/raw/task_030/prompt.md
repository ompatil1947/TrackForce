# Feature: Configuration Summary and Statistics Generation

## Background
In the `config_parser` repository, users load and validate configuration records from JSON and CSV files. To assist operators in inspecting datasets of configuration records (e.g., after validation or loading), we want to add a utility function `summarize_config` in `src/validator.py` that computes aggregate summary statistics and metadata across a sequence of configuration records given a schema.

## Requirements
1. Add function `summarize_config` to `src/validator.py` with signature:
   ```python
   def summarize_config(records: Iterable[Dict[str, Any]], schema: Dict[str, FieldRule]) -> Dict[str, Any]
   ```
2. The function must return a dictionary containing:
   - `total_records`: integer count of processed records.
   - `field_stats`: a dictionary mapping each field name (from `schema`) to a stats dictionary containing:
     - `present_count`: number of records where the field was present (not `None` or omitted/defaulted due to being missing, distinguishing explicit/coerced values versus missing/defaulted values).
     - `null_count`: number of records where the field value is `None`.
     - `unique_values`: sorted list of unique non-null values observed across all records for that field (converted to standard types/strings or sorted appropriately if comparable; numeric and string values should be sorted).
     - `min`: minimum value observed for numeric fields (`int`, `float`), or `None` if non-numeric or no values present.
     - `max`: maximum value observed for numeric fields (`int`, `float`), or `None` if non-numeric or no values present.
     - `mean`: arithmetic mean for numeric fields (`int`, `float`), or `None` if non-numeric or no values present.
3. Export `summarize_config` in `src/__init__.py` and include it in `__all__`.
4. Raise `ValidationError` if `records` contains non-dictionary items or if invalid inputs are encountered.
