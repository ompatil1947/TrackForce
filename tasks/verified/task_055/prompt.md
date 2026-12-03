# Feature: Configuration Flattening and Unflattening Utility

## Overview
Add configuration flattening and unflattening utility functions to `config_parser` to allow nested configuration dictionaries to be represented as single-level dot-notation dictionaries (useful for environment variables, flat tabular exports, or command-line arguments) and vice-versa.

## Specifications

### 1. File & Location
Implement the new functions in `src/loader.py` (or `src/validator.py`, but `src/loader.py` or a dedicated section is great; let's put them in `src/loader.py` or export them from `src/__init__.py`). Let's add them to `src/loader.py` and export them in `src/__init__.py`.

### 2. Required Functions & Signatures
- `flatten_config(config: Dict[str, Any], separator: str = ".") -> Dict[str, Any]`
  Recursively flattens a nested configuration dictionary, joining keys with `separator`. For example, `{"database": {"host": "localhost", "port": 5432}}` becomes `{"database.host": "localhost", "database.port": 5432}`.
- `unflatten_config(flat_config: Dict[str, Any], separator: str = ".") -> Dict[str, Any]`
  Rebuilds a nested dictionary from a flat dictionary with dot-notation keys. For example, `{"database.host": "localhost"}` becomes `{"database": {"host": "localhost"}}`.

### 3. Edge Cases & Error Handling
- If `flatten_config` receives a non-dictionary or if `unflatten_config` receives invalid keys or conflicting keys (e.g., trying to set both `"a"` as a value and `"a.b"` as a nested dictionary), raise `ConfigError`.
- Preserve existing functions and behavior without modification.
