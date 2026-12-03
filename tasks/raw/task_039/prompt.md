# Feature: Configuration Merge and Overlay Utility

## Overview
Implement a configuration merging and overlay feature in `config_parser` to allow deep-merging or overriding multiple configuration records or files (e.g., combining a default base configuration file with an environment-specific overlay file or dictionary).

## Specification
Touch exactly two source files:
1. `src/loader.py`: Add a new public function `merge_configs(base: Union[Dict[str, Any], List[Dict[str, Any]]], overlay: Union[Dict[str, Any], List[Dict[str, Any]]]) -> Union[Dict[str, Any], List[Dict[str, Any]]]` (and export it in `src/__init__.py`).
2. `src/validator.py`: Add validation or helper logic if needed, or implement the merge mechanics cleanly across `src/loader.py` and `src/validator.py` (or alternatively implement record-level key patching/merging). Let's implement `merge_records(base_record: Dict[str, Any], overlay_record: Dict[str, Any]) -> Dict[str, Any]` in `src/validator.py` and `merge_configs` in `src/loader.py`.

### Function Signatures & Requirements
- In `src/validator.py`:
  ```python
  def merge_records(base_record: Dict[str, Any], overlay_record: Dict[str, Any]) -> Dict[str, Any]:
      """Deep-merge overlay_record into base_record, returning a new dictionary."""
  ```
  Raise `ValidationError` (with appropriate field/message) if inputs are not dictionaries.

- In `src/loader.py`:
  ```python
  def merge_configs(
      base: Union[Dict[str, Any], List[Dict[str, Any]]],
      overlay: Union[Dict[str, Any], List[Dict[str, Any]]],
  ) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
      """Merge base and overlay configurations (dicts or lists of dicts)."""
  ```
  Raise `ConfigError` if incompatible structures are merged (e.g. merging a dict with a list, or if inputs are invalid).

Also update `src/__init__.py` to export `merge_configs` and `merge_records`.
