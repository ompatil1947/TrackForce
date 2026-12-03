# Feature: Configuration Transactional Batch Updater with Rollback Support

Implement a transactional configuration update manager that allows modifying, adding, or deleting configuration records or entries with atomic commit and rollback capabilities, backed by an in-memory state snapshot journal.

## Requirements

1. Create a new module `src/transaction.py` (and expose its public API in `src/__init__.py` if appropriate, or ensure it is fully accessible via `src.transaction`).
2. Implement a `ConfigTransaction` class (or context manager / helper manager) that tracks modifications to configuration files or active configuration data states.
3. Functions/Classes to add:
   - `ConfigTransaction`: A class managing transactions. When used as a context manager (`with ConfigTransaction(target_path) as txn:`), it loads the current configuration (JSON or CSV via `load_config`), provides methods to update/add/delete records, and on successful block exit writes the updated configuration back to disk atomically (or raises `ConfigError` / `ValidationError` on failure and rolls back the file state). If an exception occurs inside the `with` block, the file on disk remains completely unchanged.
   - Explicit transaction methods:
     - `txn.update(records: Union[Dict[str, Any], List[Dict[str, Any]]], schema: Optional[Dict[str, FieldRule]] = None, allow_extra: bool = False)`: Validates and updates/appends configuration records in the transactional working set.
     - `txn.commit()`: Explicitly validates and writes changes to disk.
     - `txn.rollback()`: Discards working changes and restores original state.
   - Standalone batch transactional function:
     - `apply_transaction(path: PathLike, updates: Union[Dict[str, Any], List[Dict[str, Any]]], schema: Optional[Dict[str, FieldRule]] = None, allow_extra: bool = False) -> Union[Dict[str, Any], List[Dict[str, Any]]]`
4. Robust error handling:
   - If validation fails during a transaction update, raise `ValidationError` and keep transaction state intact or abort without writing to disk.
   - If file writing fails or path is invalid, raise `ConfigError`.
   - Ensure thread safety or re-entrancy safety where applicable.
