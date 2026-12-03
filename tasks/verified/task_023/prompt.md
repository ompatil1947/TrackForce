# Feature: Configuration State Snapshot and Rollback Manager

## Overview
Implement a robust configuration state snapshot and rollback manager in `config_parser`. This feature allows applications to take snapshots of configuration datasets (dicts or lists of dicts), modify or process them, and rollback or compare them against previous snapshots.

## Specifications

### 1. New or Updated Files
- `src/snapshot.py` (New file or integrated, let's implement `src/snapshot.py` and update `src/__init__.py` to export the snapshot API).
- Alternatively, touch `src/loader.py` or `src/validator.py` and `src/__init__.py`. Following MEDIUM difficulty guidelines: Touch exactly 2 source files under `src/` (`src/snapshot.py` and `src/__init__.py`, or `src/loader.py` and `src/snapshot.py`). Let's use `src/snapshot.py` and `src/__init__.py`.

### 2. Classes and Functions to Implement

In `src/snapshot.py`:
- `class ConfigSnapshotManager`:
  - `__init__(self, initial_data: Optional[Union[Dict[str, Any], List[Dict[str, Any]]]] = None) -> None`
  - `snapshot_id(self) -> str` (Returns identifier of current state or last snapshot)
  - `take_snapshot(self, label: Optional[str] = None) -> str` (Saves a deep copy of current data into history, returns snapshot label/id)
  - `rollback(self, label: str) -> Union[Dict[str, Any], List[Dict[str, Any]]]` (Reverts current data to the snapshot matching `label`, returning the restored data. Raises `ConfigError` if label is not found.)
  - `get_history(self) -> List[Dict[str, Any]]` (Returns list of metadata/labels of all snapshots taken)
  - `get_diff(self, label_a: str, label_b: str) -> List[str]` (Compares two snapshots and returns a list of summary change strings or field keys modified).
  - Property or method `data` to get/set current configuration data.

In `src/__init__.py`:
- Export `ConfigSnapshotManager`.

### Error Handling
- Raise `ConfigError` from `src.errors` when attempting to rollback to a non-existent snapshot label or when comparing invalid snapshot labels.
