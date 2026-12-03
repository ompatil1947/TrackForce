"""AST-based project code inspector for summarizing Python source files."""

from __future__ import annotations

import argparse
import ast
import os
from pathlib import Path
from typing import List, Optional, Union

SKIP_DIRS = frozenset(
    {
        "tests",
        "test",
        "__pycache__",
        ".pytest_cache",
        ".venv",
        "venv",
        "env",
        ".git",
        ".mypy_cache",
        ".ruff_cache",
        "node_modules",
        "build",
        "dist",
    }
)


def _first_docstring_line(node: ast.AST) -> str:
    """Return the first non-empty line of a node's docstring, or empty string."""
    doc = ast.get_docstring(node, clean=True)
    if not doc:
        return ""
    for line in doc.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped
    return ""


def _format_arg(arg: ast.arg, default: Optional[ast.expr]) -> str:
    """Format a single parameter with optional type annotation and default value."""
    text = arg.arg
    if arg.annotation is not None:
        text += f": {ast.unparse(arg.annotation)}"
    if default is not None:
        text += f" = {ast.unparse(default)}"
    return text


def _format_signature(node: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> str:
    """Format a function or method signature string including return annotation."""
    args = node.args
    parts: List[str] = []

    posonly = list(args.posonlyargs)
    regular = list(args.args)
    all_pos = posonly + regular
    num_pos = len(all_pos)
    num_defaults = len(args.defaults)
    defaults_padded: List[Optional[ast.expr]] = [None] * (num_pos - num_defaults) + list(args.defaults)

    for idx, (arg, default) in enumerate(zip(all_pos, defaults_padded)):
        parts.append(_format_arg(arg, default))
        if posonly and idx == len(posonly) - 1:
            parts.append("/")

    if args.vararg is not None:
        parts.append("*" + _format_arg(args.vararg, None))
    elif args.kwonlyargs:
        parts.append("*")

    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        parts.append(_format_arg(arg, default))

    if args.kwarg is not None:
        parts.append("**" + _format_arg(args.kwarg, None))

    prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
    sig = f"{prefix} {node.name}({', '.join(parts)})"
    if node.returns is not None:
        sig += f" -> {ast.unparse(node.returns)}"
    return sig


def _iter_source_files(root: Path) -> List[Path]:
    """Return sorted relative paths of Python source files, skipping tests and caches."""
    py_files: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")
        )
        for filename in sorted(filenames):
            if filename.endswith(".py"):
                py_files.append(Path(dirpath) / filename)
    return sorted(py_files, key=lambda p: p.relative_to(root).as_posix())


def _summarize_file(file_path: Path, root: Path) -> List[str]:
    """Summarize one Python file into plain text lines using AST inspection."""
    rel = file_path.relative_to(root).as_posix()
    source = file_path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source, filename=rel)
    except SyntaxError as exc:
        return [f"File: {rel} (SyntaxError: {exc.msg})"]

    lines = [f"File: {rel}"]
    mod_doc = _first_docstring_line(tree)
    if mod_doc:
        lines.append(f"  Module: {mod_doc}")

    has_symbols = False
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            has_symbols = True
            bases = ", ".join(ast.unparse(b) for b in node.bases)
            header = f"  class {node.name}({bases})" if bases else f"  class {node.name}"
            doc = _first_docstring_line(node)
            lines.append(f"{header}: {doc}" if doc else header)

            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    sig = _format_signature(item)
                    mdoc = _first_docstring_line(item)
                    lines.append(f"    {sig} -- {mdoc}" if mdoc else f"    {sig}")

        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            has_symbols = True
            sig = _format_signature(node)
            fdoc = _first_docstring_line(node)
            lines.append(f"  {sig} -- {fdoc}" if fdoc else f"  {sig}")

    if not has_symbols:
        lines.append("  (no classes or top-level functions)")
    return lines


def summarize(project_dir: Union[str, Path]) -> str:
    """Summarize all Python source files under project_dir into plain text."""
    root = Path(project_dir).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Project directory not found: {project_dir}")

    files = _iter_source_files(root)
    if not files:
        return f"Project: {root.name}\n(no Python source files found)"

    sections: List[str] = [f"Project: {root.name}"]
    for file_path in files:
        sections.append("\n".join(_summarize_file(file_path, root)))
    return "\n\n".join(sections)


def main() -> int:
    """CLI entry point for standalone inspector testing."""
    parser = argparse.ArgumentParser(description="Summarize a Python project's source files.")
    parser.add_argument("project_dir", help="Path to the project directory to inspect")
    args = parser.parse_args()
    print(summarize(args.project_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
