# Feature: Configuration Deduplication and Unique Key Constraint Enforcement

## Overview
Implement a robust deduplication and unique key enforcement utility for configuration records and lists loaded through `config_parser`. This feature allows developers to detect, report, and filter duplicate configuration records based on a composite primary key or unique fields, with options to keep the first, last, or raise a `ValidationError` / `ConfigError` upon collision.

## Requirements & Specifications

1. Add a new module `src/dedup.py` with the following public functions:
   - `find_duplicates(records: Iterable[Dict[str, Any]], unique_keys: Sequence[str]) -> List[Tuple[Any, List[Dict[str, Any]]]]`
     Identifies groups of records that share duplicate values across all specified `unique_keys`. Returns a list of tuples `(key_tuple, matching_records)` for every group containing more than one record. If `unique_keys` is empty, raises `ValueError` (or `ValidationError`).
   
   - `deduplicate_records(records: Iterable[Dict[str, Any]], unique_keys: Sequence[str], keep: str = "first") -> List[Dict[str, Any]]`
     Deduplicates a sequence of records based on `unique_keys`.
     - `keep="first"`: Retains the first occurrence encountered.
     - `keep="last"`: Retains the last occurrence encountered.
     - `keep="raise"`: Raises a `ValidationError` (specifying the conflicting key/field) if any duplicates are found.
     - Raises `ConfigError` or `ValueError` if `keep` is an unsupported strategy.

2. Export `find_duplicates` and `deduplicate_records` in `src/__init__.py` and add them to `__all__`.

3. Ensure full backward compatibility with all existing loaders, validators, and exception classes.
