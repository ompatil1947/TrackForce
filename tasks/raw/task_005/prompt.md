# Feature: Configuration Exporting to JSON and CSV

## Overview
Add configuration exporting capabilities to <code>src/loader.py</code> allowing validated configuration records (dictionaries or lists of dictionaries) to be serialized and written out to JSON or CSV files.

## Requirements

Add two new functions to <code>src/loader.py</code>:

1. <code>export_json(data: Union[Dict[str, Any], List[Dict[str, Any]]], path: PathLike, indent: int = 2) -> None</code>
   - Serializes the given configuration <code>data</code> into formatted JSON text and writes it to <code>path</code> (using UTF-8 encoding).
   - Raises <code>ConfigError</code> if writing fails (e.g. <code>OSError</code>).

2. <code>export_csv(data: Union[Dict[str, Any], List[Dict[str, Any]]], path: PathLike) -> None</code>
   - Serializes configuration data into a CSV file with a header row.
   - If <code>data</code> is a single dictionary, it should be written as a single data row under the dictionary keys as headers.
   - If <code>data</code> is a list of dictionaries, all unique keys across all records should be collected to form the header row (or written using the keys of the first item combined with any extra keys), ensuring consistent columns across rows. Missing keys in any row should be written as empty strings.
   - Raises <code>ConfigError</code> if writing fails or if the data structure cannot be formatted as a flat table (e.g. non-dict items or nested objects/lists that cannot be cast to strings).

Exported functions must also be exposed in <code>src/__init__.py</code> and included in <code>__all__</code>.

## Error Handling & Edge Cases
- Ensure parent directories are handled or standard file write errors are caught and wrapped in <code>ConfigError</code>.
- Empty lists or invalid data structures passed to <code>export_csv</code> should raise <code>ConfigError</code>.
