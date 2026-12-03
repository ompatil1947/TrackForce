# Feature: Configuration Diff and Dry-Run Patching Utilities

## Overview
Add configuration diffing and dry-run patching capabilities to help developers compare two sets of configuration records (or a raw record against an existing configuration) and generate structured change reports.

## Requirements
1. Modify `src/validator.py` (or a related updated file) and `src/loader.py` (or another appropriate file, exactly 2 source files under `src/` must be touched) to implement: 
   - `diff_records(base_records: Iterable[Dict[str, Any]], target_records: Iterable[Dict[str, Any]], key_field: Optional[str] = None) -> List[Dict[str, Any]]`: Compares two sequences of configuration records. If `key_field` is provided, records are matched by their values under `key_field`. If `key_field` is omitted, records are compared positionally. Returns a list of change dictionaries representing additions, deletions, and modifications.
   - `patch_record(record: Dict[str, Any], patch: Dict[str, Any]) -> Dict[str, Any]`: Applies a patch dictionary to a base record, returning a new updated record dictionary without mutating the original input.
2. Both functions must use existing error handling (raising `ValidationError` or `ConfigError` where appropriate, e.g. when record structures are malformed or keys are missing during matching).
3. Keep all existing public APIs (`load_config`, `load_json`, `load_csv`, `validate_record`, `validate_records`, `FieldRule`, `ConfigError`, `ValidationError`) fully intact and working.
