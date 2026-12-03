"""Generate feature-development benchmark tasks for local Python repositories."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import inspector
import llm_client

BASE_DIR = Path(__file__).resolve().parent
PROJECTS_DIR = BASE_DIR / "projects"
TASKS_RAW_DIR = BASE_DIR / "tasks" / "raw"
TASKS_VERIFIED_DIR = BASE_DIR / "tasks" / "verified"

VALID_DIFFICULTIES = ("easy", "medium", "hard")

SKIP_HASH_DIRS = frozenset(
    {"__pycache__", ".pytest_cache", ".venv", "venv", "env", ".git", ".mypy_cache"}
)

DIFFICULTY_RULES: Dict[str, str] = {
    "easy": (
        "EASY difficulty: Add 1 simple, well-scoped function (or helper method) in 1 existing "
        "source file. Keep existing behavior completely intact and include clear docstring and "
        "straightforward edge-case handling."
    ),
    "medium": (
        "MEDIUM difficulty: Touch exactly 2 source files under src/ and include thorough input "
        "validation (raising the project's existing domain exception on invalid input). Wire the "
        "new capability cleanly across both files without breaking any existing public API."
    ),
    "hard": (
        "HARD difficulty: Implement a stateful feature spanning multiple source files under src/ "
        "with strict edge cases (such as boundary values, idempotency, conflict/error states, "
        "or ordering guarantees) and complete backward compatibility with all existing tests."
    ),
}

SEED_FOCUS_ANGLES: Tuple[str, ...] = (
    "exporting/reporting or structured serialization",
    "filtering, search, or aggregation queries",
    "batch operations, undo/rollback, or state snapshots",
    "coupon/rule/policy evaluation with validation",
    "merge/diff/comparison or deduplication utilities",
    "threshold alerts, quotas, or constraints enforcement",
)


class TaskGenerationError(RuntimeError):
    """Raised when generating or writing a task package fails."""


def compute_repo_version(project_dir: Path) -> str:
    """Compute a deterministic SHA-256 hash over all project files sorted by path."""
    root = Path(project_dir).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Project directory not found: {project_dir}")

    rel_files: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_HASH_DIRS)
        for name in sorted(filenames):
            if name.endswith((".pyc", ".pyo")) or name == ".DS_Store":
                continue
            rel_files.append((Path(dirpath) / name).relative_to(root))

    rel_files.sort(key=lambda p: p.as_posix())
    digest = hashlib.sha256()
    for rel in rel_files:
        digest.update(rel.as_posix().encode("utf-8"))
        digest.update(b"\x00")
        digest.update((root / rel).read_bytes())
        digest.update(b"\x00")
    return digest.hexdigest()


def _collect_used_ideas(repo: Optional[str] = None) -> List[str]:
    """Collect titles/first lines from existing raw and verified tasks to avoid duplicates."""
    ideas: List[str] = []
    for parent in (TASKS_RAW_DIR, TASKS_VERIFIED_DIR):
        if not parent.is_dir():
            continue
        for task_dir in sorted(parent.iterdir()):
            if not task_dir.is_dir():
                continue
            meta_file = task_dir / "metadata.json"
            prompt_file = task_dir / "prompt.md"
            if repo and meta_file.is_file():
                try:
                    meta = json.loads(meta_file.read_text(encoding="utf-8"))
                    if meta.get("repo") != repo:
                        continue
                except (json.JSONDecodeError, OSError):
                    pass
            if prompt_file.is_file():
                for line in prompt_file.read_text(encoding="utf-8").splitlines():
                    stripped = line.strip().lstrip("#").strip()
                    if stripped:
                        ideas.append(f"{task_dir.name}: {stripped}")
                        break
    return ideas


def _read_source_files(project_dir: Path) -> Dict[str, str]:
    """Read all source .py files under src/ sorted by relative path."""
    src_dir = project_dir / "src"
    if not src_dir.is_dir():
        return {}
    files: Dict[str, str] = {}
    for py_file in sorted(src_dir.rglob("*.py")):
        if "__pycache__" in py_file.parts:
            continue
        rel = py_file.relative_to(project_dir).as_posix()
        files[rel] = py_file.read_text(encoding="utf-8")
    return files


def _build_prompt(
    repo: str,
    project_dir: Path,
    difficulty: str,
    seed: int,
    used_ideas: Sequence[str],
) -> Tuple[str, str]:
    """Construct the system and user prompts for LLM task generation."""
    summary = inspector.summarize(project_dir)
    source_files = _read_source_files(project_dir)
    source_block = "\n\n".join(
        f"--- {rel} ---\n```python\n{content}\n```" for rel, content in source_files.items()
    )
    used_block = (
        "\n".join(f"- {idea}" for idea in used_ideas)
        if used_ideas
        else "(none yet)"
    )
    angle = SEED_FOCUS_ANGLES[abs(seed) % len(SEED_FOCUS_ANGLES)]

    system_prompt = (
        "You are a senior software engineer designing realistic, deterministic Python feature "
        "development tasks for evaluating AI coding agents. Respond with valid JSON only, with "
        "no surrounding prose."
    )

    user_prompt = f"""Design one realistic new feature task for repository `{repo}`.

## Repository Code Summary (from AST inspector)
{summary}

## Existing Source Files (preserve all existing APIs and behavior)
{source_block}

## Difficulty Rules
{DIFFICULTY_RULES[difficulty]}

## Seed & Uniqueness Constraints
- Seed: {seed}
- Suggested theme/angle for this seed: {angle}
- Already-used feature ideas for `{repo}` (DO NOT repeat or closely duplicate any of these):
{used_block}

## Output JSON Contract
Return a single JSON object with EXACTLY these 4 keys:
1. "prompt_md": Markdown task specification for a developer. It MUST include:
   - A clear title on the first line (`# Feature: ...`)
   - Exact file path(s), exact class/function names, and exact signatures with type annotations
   - Concrete behavior requirements and edge cases (raising the repo's existing exception classes where appropriate)
2. "test_feature_py": Complete pytest test file (to be saved as `tests/test_feature.py`).
   - Must import ONLY from the project's real modules (e.g. `from src.cart import ...`), `pytest`, and Python stdlib.
   - Must test both happy paths and edge/error cases (at least 5 meaningful test functions).
   - Must FAIL before the feature is implemented and PASS 100% after `updated_files` are applied.
3. "updated_files": JSON object mapping relative file paths (e.g. `"src/pricing.py"`) to the FULL updated file contents implementing the feature while keeping all existing functionality working.
4. "required_functions": Non-empty JSON array of strings naming the exact new/updated functions or methods (e.g. `["apply_bulk_discount"]` or `["ShoppingCart.apply_coupon"]`).

Return ONLY raw JSON (no markdown code fences if avoidable, valid JSON escaping)."""
    return system_prompt, user_prompt


def _extract_json_object(raw_text: str) -> Dict[str, Any]:
    """Parse a JSON object from LLM output, stripping fences and surrounding text if needed."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end > start:
        candidate = cleaned[start : end + 1]
        parsed = json.loads(candidate)
        if isinstance(parsed, dict):
            return parsed

    raise ValueError("Response did not contain a valid JSON object.")


def _validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate required fields and types in the parsed LLM task JSON."""
    required_keys = ("prompt_md", "test_feature_py", "updated_files", "required_functions")
    for key in required_keys:
        if key not in payload:
            raise ValueError(f"Missing required key '{key}' in JSON output.")

    prompt_md = payload["prompt_md"]
    test_feature_py = payload["test_feature_py"]
    updated_files = payload["updated_files"]
    required_functions = payload["required_functions"]

    if not isinstance(prompt_md, str) or not prompt_md.strip():
        raise ValueError("'prompt_md' must be a non-empty string.")
    if not isinstance(test_feature_py, str) or not test_feature_py.strip():
        raise ValueError("'test_feature_py' must be a non-empty string.")
    if not isinstance(updated_files, dict) or not updated_files:
        raise ValueError("'updated_files' must be a non-empty dict of path -> content.")
    for rel_path, content in updated_files.items():
        if not isinstance(rel_path, str) or not rel_path.strip():
            raise ValueError("Every key in 'updated_files' must be a non-empty path string.")
        if not isinstance(content, str):
            raise ValueError(f"Content for '{rel_path}' must be a string.")
    if (
        not isinstance(required_functions, list)
        or not required_functions
        or not all(isinstance(fn, str) and fn.strip() for fn in required_functions)
    ):
        raise ValueError("'required_functions' must be a non-empty list of strings.")

    return payload


def _normalize_rel_path(rel_path: str) -> Path:
    """Validate and normalize a relative path inside a project directory."""
    raw = rel_path.strip().replace("\\", "/")
    for prefix in ("./", "a/", "b/"):
        if raw.startswith(prefix):
            raw = raw[len(prefix) :]
    candidate = Path(raw)
    if candidate.is_absolute() or ".." in candidate.parts or not raw:
        raise TaskGenerationError(f"Unsafe updated_files path: '{rel_path}'")
    return candidate


def build_solution_patch(project_dir: Path, updated_files: Dict[str, str]) -> str:
    """Create a unified git-compatible patch by applying updated_files in a temp copy."""
    if not project_dir.is_dir():
        raise FileNotFoundError(f"Project directory not found: {project_dir}")

    with tempfile.TemporaryDirectory() as tmpdir:
        work_dir = Path(tmpdir) / "repo"
        shutil.copytree(
            project_dir,
            work_dir,
            ignore=shutil.ignore_patterns(
                "__pycache__", ".pytest_cache", ".venv", "venv", ".git", "*.pyc"
            ),
        )

        git_env = {
            **os.environ,
            "GIT_AUTHOR_NAME": "TaskFactory",
            "GIT_AUTHOR_EMAIL": "factory@local",
            "GIT_COMMITTER_NAME": "TaskFactory",
            "GIT_COMMITTER_EMAIL": "factory@local",
        }
        subprocess.run(
            ["git", "init", "-q"],
            cwd=work_dir,
            check=True,
            capture_output=True,
            text=True,
            env=git_env,
        )
        subprocess.run(
            ["git", "add", "-A"],
            cwd=work_dir,
            check=True,
            capture_output=True,
            text=True,
            env=git_env,
        )
        subprocess.run(
            ["git", "commit", "-q", "-m", "base"],
            cwd=work_dir,
            check=True,
            capture_output=True,
            text=True,
            env=git_env,
        )

        for rel_str, content in updated_files.items():
            rel = _normalize_rel_path(rel_str)
            target = work_dir / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            normalized_content = content if content.endswith("\n") else content + "\n"
            target.write_text(normalized_content, encoding="utf-8")

        subprocess.run(
            ["git", "add", "-A"],
            cwd=work_dir,
            check=True,
            capture_output=True,
            text=True,
            env=git_env,
        )
        diff_proc = subprocess.run(
            ["git", "diff", "--cached", "--no-color"],
            cwd=work_dir,
            check=True,
            capture_output=True,
            text=True,
            env=git_env,
        )
        patch_text = diff_proc.stdout
        if not patch_text.strip():
            raise TaskGenerationError("Generated solution.patch is empty (no file differences).")
        return patch_text


def generate_task(
    repo: str,
    difficulty: str,
    seed: int,
    task_id: str,
    *,
    model: Optional[str] = None,
    output_root: Optional[Path] = None,
    max_json_attempts: int = 3,
) -> Path:
    """Generate a raw feature-development task package and return its directory Path."""
    if difficulty not in VALID_DIFFICULTIES:
        raise ValueError(
            f"Invalid difficulty '{difficulty}'. Expected one of {VALID_DIFFICULTIES}."
        )
    if not task_id or "/" in task_id or "\\" in task_id or ".." in task_id:
        raise ValueError(f"Invalid task_id: '{task_id}'")

    project_dir = PROJECTS_DIR / repo
    if not project_dir.is_dir():
        raise FileNotFoundError(f"Unknown repo '{repo}' (expected at {project_dir})")

    repo_version = compute_repo_version(project_dir)
    used_ideas = _collect_used_ideas(repo=repo)
    system_prompt, user_prompt = _build_prompt(repo, project_dir, difficulty, seed, used_ideas)
    chosen_model = model or llm_client.get_default_model()

    last_err: Optional[Exception] = None
    payload: Optional[Dict[str, Any]] = None
    prompt_to_send = user_prompt

    for attempt in range(1, max_json_attempts + 1):
        raw_response = llm_client.complete(prompt_to_send, system=system_prompt, model=chosen_model)
        try:
            parsed = _extract_json_object(raw_response)
            payload = _validate_payload(parsed)
            break
        except (json.JSONDecodeError, ValueError) as exc:
            last_err = exc
            prompt_to_send = (
                f"{user_prompt}\n\n"
                f"IMPORTANT: Your previous attempt (#{attempt}) failed JSON validation: {exc}. "
                "Return ONLY a single valid JSON object with keys: "
                "prompt_md, test_feature_py, updated_files, required_functions."
            )

    if payload is None:
        raise TaskGenerationError(
            f"Failed to parse valid task JSON after {max_json_attempts} attempts: {last_err}"
        )

    patch_text = build_solution_patch(project_dir, payload["updated_files"])

    raw_base = Path(output_root) if output_root is not None else TASKS_RAW_DIR
    task_dir = raw_base / task_id
    task_dir.mkdir(parents=True, exist_ok=True)

    prompt_md = payload["prompt_md"].rstrip() + "\n"
    test_feature_py = payload["test_feature_py"].rstrip() + "\n"
    (task_dir / "prompt.md").write_text(prompt_md, encoding="utf-8")
    (task_dir / "test_feature.py").write_text(test_feature_py, encoding="utf-8")
    (task_dir / "solution.patch").write_text(patch_text, encoding="utf-8")

    metadata = {
        "task_id": task_id,
        "repo": repo,
        "repo_version": repo_version,
        "difficulty": difficulty,
        "seed": seed,
        "generator_model": chosen_model,
        "required_functions": payload["required_functions"],
        "test_file_target": "tests/test_feature.py",
    }
    (task_dir / "metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    return task_dir


def main() -> int:
    """CLI entry point for generating a single task package."""
    parser = argparse.ArgumentParser(description="Generate a feature-development task package.")
    parser.add_argument("--repo", required=True, help="Target repo name under projects/")
    parser.add_argument(
        "--difficulty",
        required=True,
        choices=VALID_DIFFICULTIES,
        help="Task difficulty level",
    )
    parser.add_argument("--seed", required=True, type=int, help="Integer generation seed")
    parser.add_argument("--task-id", required=True, help="Task identifier (e.g. task_001)")
    parser.add_argument("--model", default=None, help="Optional LLM model override")
    args = parser.parse_args()

    out_dir = generate_task(
        repo=args.repo,
        difficulty=args.difficulty,
        seed=args.seed,
        task_id=args.task_id,
        model=args.model,
    )
    print(f"Generated task at: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
