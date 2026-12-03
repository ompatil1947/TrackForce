# Feature: Configuration Audit Logging and Change History Tracking

Implement stateful audit logging and change history tracking for configuration records. This feature enables tracking modifications, additions, and deletions over time, maintaining an in-memory or persisted audit log with timestamps, change types, user/actor identifiers, and field-level diffs.

## Requirements

1. Add new exceptions or leverage existing ones (`src/errors.py`). Specifically, raise `AuditError` (inheriting from `ConfigError`) when audit log operations fail (e.g., malformed history records or persistence errors).
2. Implement an `AuditLogger` class in a new or updated module (or inside `src/audit.py`, exposed via `src/__init__.py`) supporting:
   - Tracking record mutations (`record_change(record_id: str, old_record: Optional[Dict[str, Any]], new_record: Optional[Dict[str, Any]], action: str, actor: Optional[str] = None) -> Dict[str, Any]`)
   - Retrieving history (`get_history(record_id: Optional[str] = None, action: Optional[str] = None, actor: Optional[str] = None) -> List[Dict[str, Any]]`)
   - Exporting and importing audit trails (`export_audit_log(path: PathLike) -> None`, `import_audit_log(path: PathLike) -> None`)
   - Clearing audit history (`clear() -> None`)
3. Ensure thread safety or deterministic ordering by timestamp/sequence numbers.
4. Preserve 100% backward compatibility with all existing loader and validator functions.
