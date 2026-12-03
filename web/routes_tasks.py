"""Flask blueprint for browsing generated tasks and task details."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from flask import Blueprint, abort, render_template, request

bp = Blueprint("tasks", __name__)

ROOT_DIR = Path(__file__).resolve().parent.parent
TASKS_RAW_DIR = ROOT_DIR / "tasks" / "raw"
TASKS_VERIFIED_DIR = ROOT_DIR / "tasks" / "verified"


def _extract_prompt_title(prompt_path: Path) -> str:
    """Return the first non-empty heading line from prompt.md."""
    if not prompt_path.is_file():
        return ""
    for line in prompt_path.read_text(encoding="utf-8").splitlines():
        cleaned = line.strip().lstrip("#").strip()
        if cleaned:
            return cleaned
    return ""


def _read_task_dir(task_dir: Path, status: str) -> Optional[Dict[str, Any]]:
    """Load one task's metadata.json and derived UI fields."""
    meta_path = task_dir / "metadata.json"
    if not meta_path.is_file():
        return None
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None

    task_id = str(meta.get("task_id") or task_dir.name)
    repo_version = str(meta.get("repo_version") or "")
    return {
        "task_id": task_id,
        "repo": str(meta.get("repo") or ""),
        "repo_version": repo_version,
        "repo_version_short": repo_version[:10] if repo_version else "",
        "difficulty": str(meta.get("difficulty") or ""),
        "seed": meta.get("seed"),
        "generator_model": str(meta.get("generator_model") or ""),
        "required_functions": list(meta.get("required_functions") or []),
        "test_file_target": str(meta.get("test_file_target") or "tests/test_feature.py"),
        "status": status,
        "title": _extract_prompt_title(task_dir / "prompt.md"),
        "task_dir": str(task_dir),
    }


def load_all_tasks() -> List[Dict[str, Any]]:
    """Load metadata and status for every task in tasks/raw and tasks/verified."""
    tasks_by_id: Dict[str, Dict[str, Any]] = {}

    for status, base_dir in (("raw", TASKS_RAW_DIR), ("verified", TASKS_VERIFIED_DIR)):
        if not base_dir.is_dir():
            continue
        for entry in sorted(base_dir.iterdir()):
            if not entry.is_dir():
                continue
            record = _read_task_dir(entry, status=status)
            if record is not None:
                tasks_by_id[record["task_id"]] = record

    return sorted(tasks_by_id.values(), key=lambda item: item["task_id"])


@bp.route("/tasks")
def tasks_index():
    """List all raw and verified tasks with repo, difficulty, status, and search filters."""
    all_tasks = load_all_tasks()
    repo_filter = request.args.get("repo", "").strip()
    diff_filter = request.args.get("difficulty", "").strip()
    status_filter = request.args.get("status", "").strip()
    search_query = request.args.get("q", "").strip().lower()

    filtered = []
    for task in all_tasks:
        if repo_filter and task["repo"] != repo_filter:
            continue
        if diff_filter and task["difficulty"] != diff_filter:
            continue
        if status_filter and task["status"] != status_filter:
            continue
        if search_query:
            haystack = " ".join(
                [
                    task["task_id"],
                    task["repo"],
                    task["title"],
                    " ".join(task["required_functions"]),
                ]
            ).lower()
            if search_query not in haystack:
                continue
        filtered.append(task)

    repos = sorted({t["repo"] for t in all_tasks if t["repo"]})
    counts = {
        "total": len(all_tasks),
        "verified": sum(1 for t in all_tasks if t["status"] == "verified"),
        "raw": sum(1 for t in all_tasks if t["status"] == "raw"),
    }

    return render_template(
        "tasks.html",
        active_page="tasks",
        tasks=filtered,
        repos=repos,
        counts=counts,
        filters={
            "repo": repo_filter,
            "difficulty": diff_filter,
            "status": status_filter,
            "q": request.args.get("q", ""),
        },
    )


@bp.route("/tasks/<task_id>")
def task_detail(task_id: str):
    """Display prompt, tests, solution patch, metadata, and validation slot for one task."""
    tasks = {t["task_id"]: t for t in load_all_tasks()}
    task = tasks.get(task_id)
    if task is None:
        abort(404)

    task_dir = Path(task["task_dir"])
    prompt_text = (
        (task_dir / "prompt.md").read_text(encoding="utf-8")
        if (task_dir / "prompt.md").is_file()
        else ""
    )
    test_text = (
        (task_dir / "test_feature.py").read_text(encoding="utf-8")
        if (task_dir / "test_feature.py").is_file()
        else ""
    )
    patch_text = (
        (task_dir / "solution.patch").read_text(encoding="utf-8")
        if (task_dir / "solution.patch").is_file()
        else ""
    )

    return render_template(
        "task_detail.html",
        active_page="tasks",
        task=task,
        prompt_text=prompt_text,
        test_text=test_text,
        test_lines=test_text.splitlines() if test_text else [""],
        patch_text=patch_text,
        patch_lines=patch_text.splitlines() if patch_text else [""],
    )


if __name__ == "__main__":
    print(f"Found {len(load_all_tasks())} task(s).")
