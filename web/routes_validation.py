"""Flask blueprint and API routes for task validation and funnel status."""

from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any, Dict, List

from flask import Blueprint, jsonify, redirect, render_template, request, url_for

import validator

bp = Blueprint("validation", __name__)

ROOT_DIR = Path(__file__).resolve().parent.parent
STATUS_PATH = ROOT_DIR / "results" / "status.json"
FUNNEL_PATH = ROOT_DIR / "results" / "funnel.json"
VALIDATION_DIR = ROOT_DIR / "results" / "validation"
REJECTED_PATH = ROOT_DIR / "tasks" / "rejected.json"
RAW_DIR = ROOT_DIR / "tasks" / "raw"

STAGE_LABELS: Dict[str, str] = {
    "apply_error": "Check (a/d): Repo version & patch apply",
    "old_tests_fail": "Check (b/c): Baseline & existing tests",
    "new_tests_pass_early": "Check (c): New tests must fail before patch",
    "solution_fail": "Check (d/f): Solution tests & AST required functions",
    "flaky": "Check (e): 3x fresh-copy stability",
}

_RUN_LOCK = threading.Lock()
_IS_RUNNING = False


def _read_json(path: Path, default: Any) -> Any:
    """Safely read a JSON file, returning default when missing or invalid."""
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return default


def _current_status() -> Dict[str, Any]:
    """Read current validation/batch status from results/status.json."""
    default = {
        "stage": "idle",
        "done": 0,
        "total": 0,
        "message": "Idle",
        "running": False,
    }
    data = _read_json(STATUS_PATH, default)
    if not isinstance(data, dict):
        return default
    return {
        "stage": str(data.get("stage") or "idle"),
        "done": int(data.get("done") or 0),
        "total": int(data.get("total") or 0),
        "message": str(data.get("message") or ""),
        "running": bool(data.get("running", False)),
    }


def _write_validation_status(*, stage: str, done: int, total: int, message: str, running: bool) -> None:
    """Persist validation progress atomically to results/status.json."""
    validator._atomic_write_json(
        STATUS_PATH,
        {
            "stage": stage,
            "done": done,
            "total": total,
            "message": message,
            "running": running,
        },
    )


def _background_revalidate_all() -> None:
    """Run validator.validate_all(force=True) in a background worker thread."""
    global _IS_RUNNING
    try:
        raw_count = sum(1 for d in RAW_DIR.iterdir() if d.is_dir()) if RAW_DIR.is_dir() else 0
        _write_validation_status(
            stage="validating",
            done=0,
            total=raw_count,
            message=f"Starting re-validation of {raw_count} raw task(s)...",
            running=True,
        )

        def _on_progress(done: int, total: int, message: str) -> None:
            _write_validation_status(
                stage="validating",
                done=done,
                total=total,
                message=message,
                running=True,
            )

        funnel = validator.validate_all(force=True, base_dir=ROOT_DIR, progress_callback=_on_progress)
        _write_validation_status(
            stage="complete",
            done=funnel["generated"],
            total=funnel["generated"],
            message=f"Re-validation finished: {funnel['verified']}/{funnel['generated']} verified.",
            running=False,
        )
    except Exception as exc:
        _write_validation_status(
            stage="error",
            done=0,
            total=0,
            message=f"Re-validation failed: {exc}",
            running=False,
        )
    finally:
        with _RUN_LOCK:
            _IS_RUNNING = False


@bp.route("/validation")
def validation_index():
    """Render the Validation summary, stage breakdown, and rejected tasks table."""
    funnel = _read_json(FUNNEL_PATH, None)
    if not isinstance(funnel, dict):
        funnel = validator.compute_funnel(base_dir=ROOT_DIR)

    generated = int(funnel.get("generated") or 0)
    verified = int(funnel.get("verified") or 0)
    rejected_by_stage = dict(funnel.get("rejected_by_stage") or {})
    rejected_total = sum(int(v) for v in rejected_by_stage.values())
    pass_rate = round((100.0 * verified / generated), 1) if generated > 0 else 0.0

    stage_rows: List[Dict[str, Any]] = []
    for stage in validator.VALID_REJECTION_STAGES:
        count = int(rejected_by_stage.get(stage, 0))
        pct = round((100.0 * count / rejected_total), 1) if rejected_total > 0 else 0.0
        stage_rows.append(
            {
                "stage": stage,
                "label": STAGE_LABELS.get(stage, stage),
                "count": count,
                "share_pct": pct,
            }
        )

    all_rejected = _read_json(REJECTED_PATH, [])
    if not isinstance(all_rejected, list):
        all_rejected = []

    stage_filter = request.args.get("stage", "").strip()
    repo_filter = request.args.get("repo", "").strip()

    filtered_rejected = [
        item
        for item in sorted(all_rejected, key=lambda r: str(r.get("task_id") or ""))
        if (not stage_filter or item.get("stage") == stage_filter)
        and (not repo_filter or item.get("repo") == repo_filter)
    ]

    repos = sorted({str(item.get("repo") or "") for item in all_rejected if item.get("repo")})
    if not repos and (ROOT_DIR / "projects").is_dir():
        repos = sorted(
            p.name for p in (ROOT_DIR / "projects").iterdir() if p.is_dir() and not p.name.startswith(".")
        )

    return render_template(
        "validation.html",
        active_page="validation",
        summary={
            "generated": generated,
            "verified": verified,
            "rejected": rejected_total,
            "pass_rate": pass_rate,
        },
        stage_rows=stage_rows,
        rejected_tasks=filtered_rejected,
        all_rejected_count=len(all_rejected),
        stages=list(validator.VALID_REJECTION_STAGES),
        repos=repos,
        filters={"stage": stage_filter, "repo": repo_filter},
        status=_current_status(),
    )


@bp.route("/validation/run", methods=["POST"])
def validation_run():
    """Start validate_all(force=True) in a background thread."""
    global _IS_RUNNING
    started = False
    with _RUN_LOCK:
        if not _IS_RUNNING:
            _IS_RUNNING = True
            started = True
            thread = threading.Thread(target=_background_revalidate_all, daemon=True)
            thread.start()

    wants_json = (
        request.headers.get("X-Requested-With") == "fetch"
        or request.is_json
        or "application/json" in request.headers.get("Accept", "")
    )
    if wants_json:
        code = 202 if started else 200
        return jsonify({"started": started, "status": _current_status()}), code
    return redirect(url_for("validation.validation_index"), code=303)


@bp.route("/api/validation/status")
def api_validation_status():
    """Return live status JSON for background validation/batch runs."""
    return jsonify(_current_status())


@bp.route("/api/validation/<task_id>")
def api_validation_task(task_id: str):
    """Return the persisted validation JSON report for a single task_id."""
    if not task_id or "/" in task_id or "\\" in task_id or ".." in task_id:
        return jsonify({"error": "Invalid task_id"}), 400
    report_path = VALIDATION_DIR / f"{task_id}.json"
    if not report_path.is_file():
        return jsonify({"error": "Validation report not found", "task_id": task_id}), 404
    data = _read_json(report_path, None)
    if data is None:
        return jsonify({"error": "Corrupt validation report", "task_id": task_id}), 500
    return jsonify(data)


if __name__ == "__main__":
    print(json.dumps(validator.compute_funnel(base_dir=ROOT_DIR), indent=2))
