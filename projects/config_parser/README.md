# config_parser

A dependency-free JSON and CSV configuration file loader and schema validator.

## Structure

- `src/errors.py`: `ConfigError` and `ValidationError` exceptions.
- `src/loader.py`: `load_json`, `load_csv`, and `load_config` file readers.
- `src/validator.py`: `FieldRule` schema rules, `validate_record`, and `validate_records`.
- `tests/test_config_parser.py`: Unit tests covering file loading, error handling, and schema validation.

## Running Tests

```bash
pytest
```
