# Feature: Configuration Environment Variable Overrides and Templating

Implement support for resolving and overriding configuration values using environment variables and template expansion, along with a configuration schema inspection utility.

## Requirements

1. **Environment Variable Expansion & Override in `src/loader.py`**:
   - Add `load_config_with_env(path: PathLike, env_prefix: Optional[str] = None, environ: Optional[Dict[str, str]] = None) -> Union[Dict[str, Any], List[Dict[str, Any]]]`. If `environ` is `None`, default to `os.environ`. If `env_prefix` is provided (e.g., `"MYAPP"`), for any configuration key (or nested dictionary key), check if an environment variable exists matching `${ENV_PREFIX}_${FIELD_NAME}` (case-insensitive or uppercase). Alternatively or additionally, support environment variable substitution inside string values using syntax like `${VAR_NAME}` or `$VAR_NAME` (with optional default value syntax `${VAR_NAME:-default}`).
   - Let's specify the exact rule for template expansion in string values and environment overrides:
     - **String interpolation**: Any string loaded via `load_config`, `load_json`, or `load_csv` (or an explicit helper function `expand_environment_variables(data: Any, environ: Optional[Dict[str, str]] = None) -> Any`) should expand `${VAR}` or `$VAR` using `environ` (or `os.environ`). If a variable is missing and no default is specified (`${VAR:-default}`), it evaluates to empty string or raises `ConfigError` if strict mode is enabled. Let's make `expand_environment_variables(data, environ=None, strict=False)` handle recursive expansion across dictionaries, lists, and strings.
     - **Top-level / Field Environment Overrides**: Add `apply_env_overrides(record: Dict[str, Any], prefix: str, environ: Optional[Dict[str, str]] = None) -> Dict[str, Any]` which checks `environ` for keys starting with `${prefix}_${KEY_UPPER}` and overrides the record values prior to validation.

2. **Schema Inspection Utility in `src/validator.py`**:
   - Add `describe_schema(schema: Dict[str, FieldRule]) -> Dict[str, Dict[str, Any]]` which returns a dictionary describing each field's rules (e.g., `field_type`, `required`, `default`, `min_value`, `max_value`, `choices`, `allow_empty`, `description` if any).

3. **New Loader Function**: Update `src/__init__.py` to export `expand_environment_variables`, `load_config_with_env`, and `describe_schema`.
