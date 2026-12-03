# Feature: Configuration Profile Tagging and Metadata Annotation Engine

## Background & Objective
Add a configuration tagging and metadata annotation feature to the `config_parser` repository. This feature allows tagging configuration records or entire parsed configuration collections with custom metadata tags, metadata labels, or profile categories based on field values or matching conditions, making it easier to route, group, or inspect configurations downstream.

## Requirements & Specifications
1. Modify `src/validator.py` (or introduce functionality within it, while preserving existing APIs) to add metadata tagging capabilities:
   - Introduce a function `annotate_record(record: Dict[str, Any], tags: Dict[str, str], prefix: str = "_meta_") -> Dict[str, Any]` that injects metadata key-value pairs into a validated record dictionary. If a key already exists, prefix or handle accordingly (or overwrite/attach with the specified prefix).
   - Introduce a function `annotate_records(records: Iterable[Dict[str, Any]], tags_provider: Union[Dict[str, str], Callable[[Dict[str, Any]], Dict[str, str]]], prefix: str = "_meta_") -> List[Dict[str, Any]]` that annotates a sequence of records. If `tags_provider` is a callable, it receives each record and returns a dictionary of tags to apply.
   - Raise `ValidationError` if inputs are malformed (e.g., non-dictionary records or invalid provider callables).
2. Modify `src/loader.py` (or another appropriate module if needed, keeping total touched source files to exactly 2: `src/validator.py` and `src/loader.py`) to support tag filtering or profile tagging on loaded config collections:
   - Introduce `load_and_tag_config(path: PathLike, tags: Dict[str, str], prefix: str = "_meta_") -> Union[Dict[str, Any], List[Dict[str, Any]]]` which loads a config via `load_config` and applies the annotation tags.
3. Preserve all existing public APIs in `src/validator.py`, `src/loader.py`, and `src/__init__.py` (optionally exporting the new functions if appropriate).
