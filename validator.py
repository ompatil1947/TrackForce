"""Auto-Checker and reusable test-execution helpers for Coding Task Factory."""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple, Union

import generator
import inspector

BASE_DIR = Path(__file__).resolve().parent
PROJECTS_DIR = BASE_DIR / "projects"
TASKS_RAW_DIR = BASE_DIR / "tasks" / "raw"
TASKS_VERIFIED_DIR = BASE_DIR / "tasks" / "verified"
REJECTED_PATH = BASE_DIR / "tasks" / "rejected.json"
RESULTS_DIR = BASE_DIR / "results"
VALIDATION_RESULTS_DIR = RESULTS_DIR / "validation"
FUNNEL_PATH = RESULTS_DIR / "funnel.json"

VALID_REJECTION_STAGES: Tuple[str, ...] = (
    "old_tests_fail",
    "new_tests_pass_early",
    "solution_fail",
    "flaky",
    "apply_error",
)

TASK_PACKAGE_FILES: Tuple[str, ...] = (
    "prompt.md",
    "test_feature.py",
    "solution.patch",
    "metadata.json",
)

COPY_IGNORE = shutil.ignore_patterns(
    "__pycache__",
    ".pytest_cache",
    ".venv",
    "venv",
    "env",
    ".git",
    ".mypy_cache",
    "*.pyc",
    "*.pyo",
    ".DS_Store",
)

VALIDATED_MARKER = ".validated"


def _atomic_write_text(path: Path, text: str) -> None:
    """Write text atomically to path using a temp file in the same directory."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def _atomic_write_json(path: Path, data: Any) -> None:
    """Serialize data as formatted JSON and write it atomically."""
    _atomic_write_text(path, json.dumps(data, indent=2) + "\n")


def _safe_rel_path(rel_path: str) -> Path:
    """Validate a relative path so it cannot escape the target directory."""
    raw = rel_path.strip().replace("\\", "/")
    if raw.startswith("./"):
        raw = raw[2:]
    candidate = Path(raw)
    if not raw or candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError(f"Unsafe relative path: '{rel_path}'")
    return candidate


def copy_project(repo: str, *, projects_dir: Optional[Path] = None) -> Path:
    """Create and return a fresh temporary copy of projects/<repo>."""
    root = Path(projects_dir) if projects_dir is not None else PROJECTS_DIR
    src_dir = root / repo
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Unknown repo '{repo}' (expected at {src_dir})")

    tmp_dir = Path(tempfile.mkdtemp(prefix=f"ctf_{repo}_"))
    shutil.copytree(src_dir, tmp_dir, dirs_exist_ok=True, ignore=COPY_IGNORE)
    return tmp_dir


def apply_patch(tmp_dir: Union[str, Path], patch_path: Union[str, Path]) -> bool:
    """Apply a unified diff patch to tmp_dir using git apply. Return True on success."""
    work_dir = Path(tmp_dir)
    patch_file = Path(patch_path).resolve()
    if not work_dir.is_dir() or not patch_file.is_file():
        return False
    if not patch_file.read_text(encoding="utf-8", errors="replace").strip():
        return False

    check_proc = subprocess.run(
        ["git", "apply", "--check", str(patch_file)],
        cwd=work_dir,
        capture_output=True,
        text=True,
        timeout=30,
    )
    if check_proc.returncode != 0:
        return False

    apply_proc = subprocess.run(
        ["git", "apply", str(patch_file)],
        cwd=work_dir,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return apply_proc.returncode == 0


def apply_files(tmp_dir: Union[str, Path], files: Dict[str, str]) -> None:
    """Write a mapping of {relative_path: content} into tmp_dir safely."""
    work_dir = Path(tmp_dir)
    for rel_str, content in files.items():
        rel = _safe_rel_path(rel_str)
        target = work_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


def _parse_junit_xml(xml_path: Path) -> Optional[Tuple[int, int, int, List[str]]]:
    """Parse pytest JUnit XML into (passed, failed, errors, failed_tests)."""
    if not xml_path.is_file() or xml_path.stat().st_size == 0:
        return None
    try:
        root = ET.parse(xml_path).getroot()
    except ET.ParseError:
        return None

    suites = root.findall("testsuite") if root.tag == "testsuites" else [root]
    passed = 0
    failed = 0
    errors = 0
    failed_tests: List[str] = []

    for suite in suites:
        for case in suite.findall("testcase"):
            classname = (case.attrib.get("classname") or "").strip()
            name = (case.attrib.get("name") or "").strip()
            full_name = f"{classname}::{name}" if classname and name else (name or classname or "<unknown>")

            if case.find("failure") is not None:
                failed += 1
                failed_tests.append(full_name)
            elif case.find("error") is not None:
                errors += 1
                failed_tests.append(full_name)
            elif case.find("skipped") is not None:
                continue
            else:
                passed += 1

    return passed, failed, errors, failed_tests


def _parse_pytest_text_fallback(output: str, returncode: int) -> Tuple[int, int, int, List[str]]:
    """Fallback parser for pytest output when JUnit XML is unavailable."""
    passed = 0
    failed = 0
    errors = 0
    failed_tests: List[str] = []

    for match in re.finditer(r"(\d+)\s+(passed|failed|errors?)", output):
        count = int(match.group(1))
        label = match.group(2)
        if label == "passed":
            passed = count
        elif label == "failed":
            failed = count
        elif label.startswith("error"):
            errors = count

    for line in output.splitlines():
        m = re.match(r"^(?:FAILED|ERROR)\s+([^\s-]+)", line.strip())
        if m:
            failed_tests.append(m.group(1))

    if returncode not in (0, 5) and failed == 0 and errors == 0:
        errors = 1
        if not failed_tests:
            failed_tests.append("<pytest_error>")

    return passed, failed, errors, failed_tests


def _ensure_docker_available() -> None:
    """Verify docker CLI and daemon availability, raising RuntimeError otherwise."""
    if shutil.which("docker") is None:
        raise RuntimeError("Docker was requested (--docker) but 'docker' binary is not installed.")
    probe = subprocess.run(
        ["docker", "info"],
        capture_output=True,
        text=True,
        timeout=15,
    )
    if probe.returncode != 0:
        detail = (probe.stderr or probe.stdout).strip()
        raise RuntimeError(f"Docker daemon is not available: {detail}")


def _run_pytest_subprocess(
    work_dir: Path,
    timeout: int,
    extra_args: Sequence[str],
    docker: bool,
) -> Tuple[int, str, Optional[Tuple[int, int, int, List[str]]]]:
    """Execute pytest either directly in work_dir or inside an isolated Docker container."""
    with tempfile.TemporaryDirectory(prefix="ctf_junit_") as xml_dir:
        xml_path = Path(xml_dir) / "junit.xml"
        if docker:
            _ensure_docker_available()
            image = os.environ.get("CTF_DOCKER_IMAGE", "python:3.11-slim")
            cmd = [
                "docker",
                "run",
                "--rm",
                "--network",
                "none",
                "-v",
                f"{work_dir.resolve()}:/workspace",
                "-v",
                f"{Path(xml_dir).resolve()}:/junit",
                "-w",
                "/workspace",
                image,
                "python",
                "-m",
                "pytest",
                "-v",
                "--tb=short",
                "--junitxml=/junit/junit.xml",
                *extra_args,
            ]
        else:
            cmd = [
                sys.executable,
                "-m",
                "pytest",
                "-v",
                "--tb=short",
                f"--junitxml={xml_path}",
                *extra_args,
            ]

        proc = subprocess.run(
            cmd,
            cwd=work_dir,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        output = (proc.stdout or "") + (("\n" + proc.stderr) if proc.stderr else "")
        parsed = _parse_junit_xml(xml_path)
        return proc.returncode, output.strip(), parsed


def run_pytest(
    tmp_dir: Union[str, Path],
    timeout: int = 60,
    *,
    extra_args: Optional[Sequence[str]] = None,
    docker: bool = False,
) -> Dict[str, Any]:
    """Run pytest in tmp_dir and return structured counts, failed test names, rc, and output."""
    work_dir = Path(tmp_dir)
    args = list(extra_args or ())
    try:
        rc, output, parsed = _run_pytest_subprocess(work_dir, timeout, args, docker)
    except subprocess.TimeoutExpired as exc:
        partial = ""
        if exc.stdout:
            partial += exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else exc.stdout
        if exc.stderr:
            partial += "\n" + (exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else exc.stderr)
        return {
            "passed": 0,
            "failed": 0,
            "errors": 1,
            "failed_tests": ["<timeout>"],
            "returncode": -1,
            "output": f"pytest timed out after {timeout}s.\n{partial}".strip(),
        }

    if parsed is not None:
        passed, failed, errors, failed_tests = parsed
        # If pytest returned a non-zero exit code without recording failures/errors (e.g. rc=5 empty or rc=2 usage)
        if rc not in (0, 5) and failed == 0 and errors == 0:
            errors = 1
            failed_tests = failed_tests or ["<pytest_error>"]
    else:
        passed, failed, errors, failed_tests = _parse_pytest_text_fallback(output, rc)

    return {
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "failed_tests": failed_tests,
        "returncode": rc,
        "output": output,
    }


def _collect_ast_symbols(project_dir: Path) -> Tuple[Set[str], Set[str]]:
    """Collect unqualified and qualified symbol names from solved project source files."""
    unqualified: Set[str] = set()
    qualified: Set[str] = set()

    for py_file in inspector._iter_source_files(project_dir):
        rel = py_file.relative_to(project_dir).with_suffix("")
        mod_parts = list(rel.parts)
        mod_prefix = ".".join(mod_parts)
        short_mod = mod_parts[-1] if mod_parts else ""

        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue

        def _visit_body(nodes: Sequence[ast.stmt], class_chain: List[str]) -> None:
            for node in nodes:
                if isinstance(node, ast.ClassDef):
                    unqualified.add(node.name)
                    chain = [*class_chain, node.name]
                    cls_qual = ".".join(chain)
                    qualified.add(cls_qual)
                    if mod_prefix:
                        qualified.add(f"{mod_prefix}.{cls_qual}")
                    if short_mod:
                        qualified.add(f"{short_mod}.{cls_qual}")
                    _visit_body(node.body, chain)
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    unqualified.add(node.name)
                    if class_chain:
                        meth_qual = ".".join([*class_chain, node.name])
                        qualified.add(meth_qual)
                        if mod_prefix:
                            qualified.add(f"{mod_prefix}.{meth_qual}")
                        if short_mod:
                            qualified.add(f"{short_mod}.{meth_qual}")
                    else:
                        if mod_prefix:
                            qualified.add(f"{mod_prefix}.{node.name}")
                        if short_mod:
                            qualified.add(f"{short_mod}.{node.name}")

        _visit_body(tree.body, [])

    return unqualified, qualified


def _find_missing_required_functions(
    project_dir: Path, required_functions: Sequence[str]
) -> List[str]:
    """Return any required_functions entries missing from the project's AST."""
    unqualified, qualified = _collect_ast_symbols(project_dir)
    missing: List[str] = []
    for raw_name in required_functions:
        name = raw_name.strip()
        if not name:
            continue
        if "." in name:
            if name not in qualified and not any(q.endswith(f".{name}") for q in qualified):
                missing.append(name)
        else:
            if name not in unqualified:
                missing.append(name)
    return missing


def _load_rejected_entries(rejected_path: Path) -> List[Dict[str, Any]]:
    """Load tasks/rejected.json if present, returning an empty list otherwise."""
    if not rejected_path.is_file():
        return []
    try:
        data = json.loads(rejected_path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def _record_validation_result(
    task_dir: Path,
    meta: Dict[str, Any],
    result: Dict[str, Any],
    base_dir: Path,
) -> None:
    """Sort validated task into verified/rejected, persist validation JSON, and mark processed."""
    task_id = str(meta.get("task_id") or task_dir.name)
    repo = str(meta.get("repo") or "")
    difficulty = str(meta.get("difficulty") or "")
    timestamp = datetime.now(timezone.utc).isoformat()

    validation_dir = base_dir / "results" / "validation"
    verified_root = base_dir / "tasks" / "verified"
    rejected_path = base_dir / "tasks" / "rejected.json"

    detailed_payload = {
        "task_id": task_id,
        "repo": repo,
        "difficulty": difficulty,
        "ok": result["ok"],
        "stage": result["stage"],
        "reason": result["reason"],
        "checks": result["checks"],
        "duration_s": result["duration_s"],
        "timestamp": timestamp,
    }
    _atomic_write_json(validation_dir / f"{task_id}.json", detailed_payload)

    verified_dir = verified_root / task_id
    entries = [e for e in _load_rejected_entries(rejected_path) if e.get("task_id") != task_id]

    if result["ok"]:
        if verified_dir.exists():
            shutil.rmtree(verified_dir)
        verified_dir.mkdir(parents=True, exist_ok=True)
        for fname in TASK_PACKAGE_FILES:
            src_file = task_dir / fname
            if src_file.is_file():
                shutil.copy2(src_file, verified_dir / fname)
        if rejected_path.exists() or entries:
            _atomic_write_json(rejected_path, entries)
    else:
        if verified_dir.exists():
            shutil.rmtree(verified_dir)
        entries.append(
            {
                "task_id": task_id,
                "repo": repo,
                "difficulty": difficulty,
                "stage": result["stage"],
                "reason": result["reason"],
                "timestamp": timestamp,
            }
        )
        _atomic_write_json(rejected_path, entries)

    _atomic_write_json(
        task_dir / VALIDATED_MARKER,
        {
            "task_id": task_id,
            "ok": result["ok"],
            "stage": result["stage"],
            "timestamp": timestamp,
        },
    )


def _fail_result(
    stage: str,
    reason: str,
    checks: Dict[str, Any],
    start_time: float,
) -> Dict[str, Any]:
    """Build a structured failure result dictionary."""
    return {
        "ok": False,
        "stage": stage,
        "reason": reason,
        "checks": checks,
        "duration_s": round(time.monotonic() - start_time, 3),
    }


def _summarize_pytest_check(ok: bool, res: Dict[str, Any]) -> Dict[str, Any]:
    """Create a compact check summary without embedding full verbose pytest logs."""
    return {
        "ok": ok,
        "passed": res["passed"],
        "failed": res["failed"],
        "errors": res["errors"],
        "returncode": res["returncode"],
        "failed_tests": res["failed_tests"],
    }


def validate_task(
    task_dir: Union[str, Path],
    *,
    docker: bool = False,
    base_dir: Optional[Path] = None,
    record_results: bool = True,
    timeout: int = 60,
) -> Dict[str, Any]:
    """Run all 6 validation checks on task_dir in fresh temp copies and sort the result."""
    start_time = time.monotonic()
    tdir = Path(task_dir)
    root = Path(base_dir) if base_dir is not None else BASE_DIR
    projects_dir = PROJECTS_DIR
    checks: Dict[str, Any] = {}
    meta: Dict[str, Any] = {"task_id": tdir.name, "repo": "", "difficulty": ""}

    def _finish(result: Dict[str, Any]) -> Dict[str, Any]:
        if record_results:
            _record_validation_result(tdir, meta, result, root)
        return result

    if not tdir.is_dir():
        return _finish(
            _fail_result("apply_error", f"task directory not found: {tdir}", checks, start_time)
        )

    meta_path = tdir / "metadata.json"
    test_path = tdir / "test_feature.py"
    patch_path = tdir / "solution.patch"
    prompt_path = tdir / "prompt.md"

    missing_files = [
        name
        for name, p in (
            ("metadata.json", meta_path),
            ("prompt.md", prompt_path),
            ("test_feature.py", test_path),
            ("solution.patch", patch_path),
        )
        if not p.is_file()
    ]
    if missing_files:
        return _finish(
            _fail_result(
                "apply_error",
                f"missing required task files: {', '.join(missing_files)}",
                checks,
                start_time,
            )
        )

    try:
        parsed_meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if not isinstance(parsed_meta, dict):
            raise ValueError("metadata.json must be a JSON object")
        meta = parsed_meta
    except (json.JSONDecodeError, OSError, ValueError) as exc:
        return _finish(_fail_result("apply_error", f"invalid metadata.json: {exc}", checks, start_time))

    repo = str(meta.get("repo") or "").strip()
    test_file_target = str(meta.get("test_file_target") or "tests/test_feature.py").strip()
    required_functions = list(meta.get("required_functions") or [])
    expected_version = str(meta.get("repo_version") or "").strip()

    try:
        _safe_rel_path(test_file_target)
    except ValueError as exc:
        return _finish(_fail_result("apply_error", str(exc), checks, start_time))

    project_dir = projects_dir / repo
    if not repo or not project_dir.is_dir():
        return _finish(_fail_result("apply_error", f"unknown repo '{repo}'", checks, start_time))

    # Check (a): repo_version matches current project hash
    current_hash = generator.compute_repo_version(project_dir)
    if expected_version != current_hash:
        checks["repo_version"] = {
            "ok": False,
            "expected": current_hash,
            "actual": expected_version,
        }
        return _finish(_fail_result("apply_error", "stale repo version", checks, start_time))
    checks["repo_version"] = {"ok": True, "hash": current_hash}

    # Check (b): Original project — ALL old tests pass
    tmp_orig: Optional[Path] = None
    try:
        tmp_orig = copy_project(repo, projects_dir=projects_dir)
        orig_res = run_pytest(tmp_orig, timeout=timeout, docker=docker)
    finally:
        if tmp_orig and tmp_orig.exists():
            shutil.rmtree(tmp_orig, ignore_errors=True)

    orig_ok = (
        orig_res["returncode"] == 0
        and orig_res["failed"] == 0
        and orig_res["errors"] == 0
        and orig_res["passed"] > 0
    )
    checks["old_tests"] = _summarize_pytest_check(orig_ok, orig_res)
    if not orig_ok:
        return _finish(
            _fail_result(
                "old_tests_fail",
                f"baseline project tests failed ({orig_res['failed']} failed, {orig_res['errors']} errors)",
                checks,
                start_time,
            )
        )
    old_passed_count = orig_res["passed"]

    test_content = test_path.read_text(encoding="utf-8")

    # Check (c): Copy test_feature.py to test_file_target — old tests pass & every new test fails/errors
    tmp_early: Optional[Path] = None
    try:
        tmp_early = copy_project(repo, projects_dir=projects_dir)
        apply_files(tmp_early, {test_file_target: test_content})
        old_with_new_res = run_pytest(
            tmp_early,
            timeout=timeout,
            extra_args=[f"--ignore={test_file_target}"],
            docker=docker,
        )
        new_only_res = run_pytest(
            tmp_early,
            timeout=timeout,
            extra_args=[test_file_target],
            docker=docker,
        )
        combined_early_res: Optional[Dict[str, Any]] = None
        if new_only_res["errors"] == 0:
            combined_early_res = run_pytest(tmp_early, timeout=timeout, docker=docker)
    finally:
        if tmp_early and tmp_early.exists():
            shutil.rmtree(tmp_early, ignore_errors=True)

    old_still_pass = (
        old_with_new_res["returncode"] == 0
        and old_with_new_res["failed"] == 0
        and old_with_new_res["errors"] == 0
        and old_with_new_res["passed"] == old_passed_count
    )
    if not old_still_pass:
        checks["new_tests_fail_early"] = {
            "ok": False,
            "old_tests": _summarize_pytest_check(False, old_with_new_res),
        }
        return _finish(
            _fail_result(
                "old_tests_fail",
                "existing tests failed when test_feature.py was added",
                checks,
                start_time,
            )
        )

    if new_only_res["passed"] > 0 or (
        combined_early_res is not None and combined_early_res["passed"] > old_passed_count
    ):
        checks["new_tests_fail_early"] = {
            "ok": False,
            "new_tests": _summarize_pytest_check(False, new_only_res),
        }
        return _finish(
            _fail_result(
                "new_tests_pass_early",
                f"{new_only_res['passed']} new test(s) passed without solution.patch",
                checks,
                start_time,
            )
        )

    if new_only_res["failed"] == 0 and new_only_res["errors"] == 0:
        checks["new_tests_fail_early"] = {
            "ok": False,
            "new_tests": _summarize_pytest_check(False, new_only_res),
        }
        return _finish(
            _fail_result(
                "new_tests_pass_early",
                "no failing or erroring new tests executed without solution.patch",
                checks,
                start_time,
            )
        )

    checks["new_tests_fail_early"] = {
        "ok": True,
        "old_passed": old_with_new_res["passed"],
        "new_failed": new_only_res["failed"],
        "new_errors": new_only_res["errors"],
    }

    # Check (d): Apply solution.patch + test_feature.py in clean copy -> 100% pass
    def _run_solved_copy() -> Tuple[bool, Dict[str, Any], Optional[List[str]]]:
        tmp_solved: Optional[Path] = None
        try:
            tmp_solved = copy_project(repo, projects_dir=projects_dir)
            if not apply_patch(tmp_solved, patch_path):
                return False, {"passed": 0, "failed": 0, "errors": 1, "failed_tests": [], "returncode": -1, "output": "patch failed"}, None
            apply_files(tmp_solved, {test_file_target: test_content})
            res = run_pytest(tmp_solved, timeout=timeout, docker=docker)
            missing = _find_missing_required_functions(tmp_solved, required_functions)
            return True, res, missing
        finally:
            if tmp_solved and tmp_solved.exists():
                shutil.rmtree(tmp_solved, ignore_errors=True)

    patched_ok, sol_res, missing_reqs = _run_solved_copy()
    if not patched_ok:
        checks["apply_patch"] = {"ok": False}
        return _finish(
            _fail_result(
                "apply_error",
                "solution.patch failed to apply cleanly",
                checks,
                start_time,
            )
        )
    checks["apply_patch"] = {"ok": True}

    sol_ok = (
        sol_res["returncode"] == 0
        and sol_res["failed"] == 0
        and sol_res["errors"] == 0
        and sol_res["passed"] > old_passed_count
    )
    checks["solution_passes"] = _summarize_pytest_check(sol_ok, sol_res)
    if not sol_ok:
        detail = ", ".join(sol_res["failed_tests"][:5]) or f"rc={sol_res['returncode']}"
        return _finish(
            _fail_result(
                "solution_fail",
                f"tests failed after applying solution.patch ({detail})",
                checks,
                start_time,
            )
        )

    # Check (e): Repeat (d) 3 times in fresh copies; any inconsistent result -> flaky
    repeat_runs: List[Dict[str, Any]] = []
    baseline_sig = (sol_res["returncode"], sol_res["passed"], sol_res["failed"], sol_res["errors"])
    for run_idx in range(1, 4):
        rep_patched, rep_res, _ = _run_solved_copy()
        rep_sig = (rep_res["returncode"], rep_res["passed"], rep_res["failed"], rep_res["errors"])
        repeat_runs.append(
            {
                "run": run_idx,
                "patched": rep_patched,
                "passed": rep_res["passed"],
                "failed": rep_res["failed"],
                "errors": rep_res["errors"],
                "returncode": rep_res["returncode"],
            }
        )
        if not rep_patched or rep_sig != baseline_sig or rep_res["failed"] > 0 or rep_res["errors"] > 0:
            checks["stability"] = {"ok": False, "runs": repeat_runs}
            failed_detail = ", ".join(rep_res["failed_tests"][:5]) or f"sig={rep_sig} vs {baseline_sig}"
            return _finish(
                _fail_result(
                    "flaky",
                    f"inconsistent test outcome on stability run #{run_idx}: {failed_detail}",
                    checks,
                    start_time,
                )
            )
    checks["stability"] = {
        "ok": True,
        "runs": 3,
        "passed_counts": [r["passed"] for r in repeat_runs],
    }

    # Check (f): Every name in required_functions exists in solved code (AST check)
    req_ok = len(missing_reqs or []) == 0
    checks["required_functions"] = {
        "ok": req_ok,
        "required": required_functions,
        "missing": missing_reqs or [],
    }
    if not req_ok:
        return _finish(
            _fail_result(
                "solution_fail",
                f"missing required_functions in solved code: {', '.join(missing_reqs or [])}",
                checks,
                start_time,
            )
        )

    return _finish(
        {
            "ok": True,
            "stage": None,
            "reason": "All validation checks passed.",
            "checks": checks,
            "duration_s": round(time.monotonic() - start_time, 3),
        }
    )


def compute_funnel(base_dir: Optional[Path] = None) -> Dict[str, Any]:
    """Compute funnel metrics across raw/verified/rejected tasks and save results/funnel.json."""
    root = Path(base_dir) if base_dir is not None else BASE_DIR
    raw_root = root / "tasks" / "raw"
    verified_root = root / "tasks" / "verified"
    rejected_path = root / "tasks" / "rejected.json"
    funnel_path = root / "results" / "funnel.json"

    rejected_by_stage: Dict[str, int] = {stage: 0 for stage in VALID_REJECTION_STAGES}
    by_difficulty: Dict[str, Dict[str, int]] = {
        diff: {"generated": 0, "verified": 0} for diff in generator.VALID_DIFFICULTIES
    }

    raw_tasks: Dict[str, Dict[str, Any]] = {}
    if raw_root.is_dir():
        for entry in sorted(raw_root.iterdir()):
            if not entry.is_dir():
                continue
            meta_file = entry / "metadata.json"
            if not meta_file.is_file():
                continue
            try:
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue
            task_id = str(meta.get("task_id") or entry.name)
            diff = str(meta.get("difficulty") or "").lower()
            raw_tasks[task_id] = meta
            if diff in by_difficulty:
                by_difficulty[diff]["generated"] += 1

    verified_ids: Set[str] = set()
    if verified_root.is_dir():
        for entry in sorted(verified_root.iterdir()):
            if not entry.is_dir():
                continue
            meta_file = entry / "metadata.json"
            if not meta_file.is_file():
                continue
            try:
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue
            task_id = str(meta.get("task_id") or entry.name)
            verified_ids.add(task_id)
            diff = str(meta.get("difficulty") or "").lower()
            if diff in by_difficulty:
                by_difficulty[diff]["verified"] += 1
                if task_id not in raw_tasks:
                    by_difficulty[diff]["generated"] += 1

    for rej in _load_rejected_entries(rejected_path):
        tid = str(rej.get("task_id") or "")
        if tid in verified_ids:
            continue
        stage = str(rej.get("stage") or "")
        if stage in rejected_by_stage:
            rejected_by_stage[stage] += 1
        elif stage:
            rejected_by_stage[stage] = rejected_by_stage.get(stage, 0) + 1

    generated_count = len(set(raw_tasks.keys()) | verified_ids)
    funnel = {
        "generated": generated_count,
        "verified": len(verified_ids),
        "rejected_by_stage": rejected_by_stage,
        "by_difficulty": by_difficulty,
    }
    _atomic_write_json(funnel_path, funnel)
    return funnel


def validate_all(
    *,
    force: bool = False,
    docker: bool = False,
    base_dir: Optional[Path] = None,
    progress_callback: Optional[Callable[[int, int, str], None]] = None,
) -> Dict[str, Any]:
    """Validate all tasks in tasks/raw (skipping already processed unless force=True) and save funnel.json."""
    root = Path(base_dir) if base_dir is not None else BASE_DIR
    raw_root = root / "tasks" / "raw"
    val_root = root / "results" / "validation"

    task_dirs = (
        [entry for entry in sorted(raw_root.iterdir()) if entry.is_dir()]
        if raw_root.is_dir()
        else []
    )
    total = len(task_dirs)

    for idx, task_dir in enumerate(task_dirs, start=1):
        task_id = task_dir.name
        marker = task_dir / VALIDATED_MARKER
        cached_json = val_root / f"{task_id}.json"

        if not force and marker.is_file() and cached_json.is_file():
            if progress_callback is not None:
                progress_callback(idx, total, f"Skipped already-validated {task_id}")
            continue

        result = validate_task(task_dir, docker=docker, base_dir=root, record_results=True)
        status_label = "VERIFIED" if result["ok"] else f"REJECTED ({result['stage']})"
        if progress_callback is not None:
            progress_callback(idx, total, f"{task_id}: {status_label}")

    return compute_funnel(base_dir=root)


def main() -> int:
    """CLI entry point for validating one task or all raw tasks."""
    parser = argparse.ArgumentParser(description="Validate generated feature-development tasks.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--task", help="Path to a single task directory (e.g. tasks/raw/task_001)")
    group.add_argument("--all", action="store_true", help="Validate all tasks under tasks/raw/")
    parser.add_argument("--docker", action="store_true", help="Run pytest inside Docker containers")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-validate tasks even if already marked as processed",
    )
    args = parser.parse_args()

    if args.task:
        result = validate_task(args.task, docker=args.docker)
        print(json.dumps(result, indent=2))
        return 0 if result["ok"] else 1

    def _print_progress(done: int, total: int, message: str) -> None:
        print(f"[{done}/{total}] {message}")

    funnel = validate_all(force=args.force, docker=args.docker, progress_callback=_print_progress)
    print(json.dumps(funnel, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
