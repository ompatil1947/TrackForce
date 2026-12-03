"""Resumable batch task generation and validation pipeline."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple, Union

import generator
import validator

BASE_DIR = Path(__file__).resolve().parent
PROJECTS_DIR = BASE_DIR / "projects"


def parse_seeds(seeds_spec: Union[str, Sequence[int]]) -> List[int]:
    """Parse a seed specification like '0-20' or '1,3,5-7' into a deduplicated list of ints."""
    if not isinstance(seeds_spec, str):
        return [int(s) for s in seeds_spec]

    seeds: List[int] = []
    seen: Set[int] = set()
    for part in seeds_spec.split(","):
        token = part.strip()
        if not token:
            continue
        match = re.fullmatch(r"(-?\d+)\s*-\s*(-?\d+)", token)
        if match:
            start = int(match.group(1))
            end = int(match.group(2))
            step = 1 if end >= start else -1
            for val in range(start, end + step, step):
                if val not in seen:
                    seen.add(val)
                    seeds.append(val)
        else:
            val = int(token)
            if val not in seen:
                seen.add(val)
                seeds.append(val)
    if not seeds:
        raise ValueError(f"No seeds parsed from '{seeds_spec}'.")
    return seeds


def parse_repos(repos_spec: Union[str, Sequence[str]], projects_dir: Path = PROJECTS_DIR) -> List[str]:
    """Parse '--repos all' or comma-separated repo names into validated project names."""
    available = sorted(p.name for p in projects_dir.iterdir() if p.is_dir() and not p.name.startswith("."))
    if isinstance(repos_spec, str):
        if repos_spec.strip().lower() == "all":
            return available
        requested = [r.strip() for r in repos_spec.split(",") if r.strip()]
    else:
        requested = [str(r).strip() for r in repos_spec if str(r).strip()]

    for repo in requested:
        if repo not in available:
            raise ValueError(f"Unknown repo '{repo}'. Available: {available}")
    if not requested:
        raise ValueError("No repositories selected.")
    return requested


def parse_difficulties(diff_spec: Union[str, Sequence[str]]) -> List[str]:
    """Parse '--difficulties all' or comma-separated difficulties."""
    valid = list(generator.VALID_DIFFICULTIES)
    if isinstance(diff_spec, str):
        if diff_spec.strip().lower() == "all":
            return valid
        requested = [d.strip().lower() for d in diff_spec.split(",") if d.strip()]
    else:
        requested = [str(d).strip().lower() for d in diff_spec if str(d).strip()]

    for diff in requested:
        if diff not in valid:
            raise ValueError(f"Invalid difficulty '{diff}'. Valid: {valid}")
    if not requested:
        raise ValueError("No difficulties selected.")
    return requested


def _write_status(
    status_path: Path,
    *,
    stage: str,
    done: int,
    total: int,
    message: str,
    running: bool,
) -> Dict[str, Any]:
    """Atomically write batch progress to results/status.json."""
    payload = {
        "stage": stage,
        "done": done,
        "total": total,
        "message": message,
        "running": running,
    }
    validator._atomic_write_json(status_path, payload)
    return payload


def _scan_existing_state(
    root: Path,
) -> Tuple[Dict[Tuple[str, str, int], Path], Set[str], int, int]:
    """Inspect tasks/raw and tasks/verified to enable resumable batch execution."""
    raw_root = root / "tasks" / "raw"
    verified_root = root / "tasks" / "verified"

    existing_combos: Dict[Tuple[str, str, int], Path] = {}
    used_ids: Set[str] = set()
    max_num = 0

    for parent in (raw_root, verified_root):
        if not parent.is_dir():
            continue
        for entry in sorted(parent.iterdir()):
            if not entry.is_dir():
                continue
            used_ids.add(entry.name)
            m = re.fullmatch(r"task_(\d+)", entry.name)
            if m:
                max_num = max(max_num, int(m.group(1)))
            meta_file = entry / "metadata.json"
            if not meta_file.is_file():
                continue
            try:
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue
            tid = str(meta.get("task_id") or entry.name)
            used_ids.add(tid)
            tm = re.fullmatch(r"task_(\d+)", tid)
            if tm:
                max_num = max(max_num, int(tm.group(1)))
            repo = meta.get("repo")
            diff = meta.get("difficulty")
            seed = meta.get("seed")
            if isinstance(repo, str) and isinstance(diff, str) and isinstance(seed, int):
                key = (repo, diff, seed)
                if parent == raw_root or key not in existing_combos:
                    existing_combos[key] = entry

    verified_count = 0
    if verified_root.is_dir():
        verified_count = sum(
            1 for entry in verified_root.iterdir() if entry.is_dir() and (entry / "metadata.json").is_file()
        )

    return existing_combos, used_ids, max_num + 1, verified_count


def _count_verified(root: Path) -> int:
    """Count verified tasks currently present in tasks/verified."""
    verified_root = root / "tasks" / "verified"
    if not verified_root.is_dir():
        return 0
    return sum(
        1 for entry in verified_root.iterdir() if entry.is_dir() and (entry / "metadata.json").is_file()
    )


def run_batch(
    *,
    target: int = 35,
    seeds: Union[str, Sequence[int]] = "0-20",
    repos: Union[str, Sequence[str]] = "all",
    difficulties: Union[str, Sequence[str]] = "all",
    model: Optional[str] = None,
    docker: bool = False,
    base_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Generate and validate tasks across repos x difficulties x seeds until verified target is met."""
    root = Path(base_dir) if base_dir is not None else BASE_DIR
    status_path = root / "results" / "status.json"
    raw_root = root / "tasks" / "raw"
    val_results_dir = root / "results" / "validation"

    seed_list = parse_seeds(seeds)
    repo_list = parse_repos(repos)
    diff_list = parse_difficulties(difficulties)

    existing_combos, used_ids, next_num, verified_count = _scan_existing_state(root)

    # Loop seed outermost so all repos and difficulties are sampled evenly before reaching target
    combinations: List[Tuple[str, str, int]] = [
        (repo, diff, seed)
        for seed in seed_list
        for repo in repo_list
        for diff in diff_list
    ]
    total_combos = len(combinations)

    print(
        f"Starting batch: target={target} verified (currently {verified_count}), "
        f"{len(repo_list)} repos x {len(diff_list)} difficulties x {len(seed_list)} seeds = {total_combos} slots."
    )

    if verified_count >= target:
        funnel = validator.compute_funnel(base_dir=root)
        _write_status(
            status_path,
            stage="complete",
            done=verified_count,
            total=target,
            message=f"Target already reached ({verified_count}/{target} verified).",
            running=False,
        )
        return funnel

    attempted = 0
    gen_errors = 0

    for idx, (repo, diff, seed) in enumerate(combinations, start=1):
        if verified_count >= target:
            break

        combo_key = (repo, diff, seed)
        if combo_key in existing_combos:
            existing_dir = existing_combos[combo_key]
            tid = existing_dir.name
            is_processed = (existing_dir / validator.VALIDATED_MARKER).is_file() and (
                val_results_dir / f"{tid}.json"
            ).is_file()
            if is_processed:
                print(f"[{idx}/{total_combos}] Skip existing {tid} ({repo}/{diff}/seed={seed})")
                continue

            _write_status(
                status_path,
                stage="validating",
                done=verified_count,
                total=target,
                message=f"[{idx}/{total_combos}] Validating existing {tid} ({repo}/{diff}/seed={seed})",
                running=True,
            )
            res = validator.validate_task(existing_dir, docker=docker, base_dir=root)
            verified_count = _count_verified(root)
            validator.compute_funnel(base_dir=root)
            label = "VERIFIED" if res["ok"] else f"REJECTED ({res['stage']})"
            print(f"[{idx}/{total_combos}] {tid}: {label} | verified={verified_count}/{target}")
            continue

        while f"task_{next_num:03d}" in used_ids:
            next_num += 1
        task_id = f"task_{next_num:03d}"
        used_ids.add(task_id)
        next_num += 1
        attempted += 1

        _write_status(
            status_path,
            stage="generating",
            done=verified_count,
            total=target,
            message=f"[{idx}/{total_combos}] Generating {task_id} ({repo}/{diff}/seed={seed})",
            running=True,
        )

        try:
            task_dir = generator.generate_task(
                repo=repo,
                difficulty=diff,
                seed=seed,
                task_id=task_id,
                model=model,
                output_root=raw_root,
            )
        except Exception as exc:
            gen_errors += 1
            msg = f"[{idx}/{total_combos}] Generator error for {task_id} ({repo}/{diff}/seed={seed}): {exc}"
            print(msg)
            _write_status(
                status_path,
                stage="generating",
                done=verified_count,
                total=target,
                message=msg,
                running=True,
            )
            continue

        _write_status(
            status_path,
            stage="validating",
            done=verified_count,
            total=target,
            message=f"[{idx}/{total_combos}] Validating {task_id} ({repo}/{diff}/seed={seed})",
            running=True,
        )
        res = validator.validate_task(task_dir, docker=docker, base_dir=root)
        verified_count = _count_verified(root)
        validator.compute_funnel(base_dir=root)
        label = "VERIFIED" if res["ok"] else f"REJECTED ({res['stage']}: {res['reason']})"
        print(f"[{idx}/{total_combos}] {task_id} ({repo}/{diff}/seed={seed}): {label} | verified={verified_count}/{target}")

    funnel = validator.compute_funnel(base_dir=root)
    final_msg = (
        f"Batch complete: {verified_count}/{target} verified, "
        f"{funnel['generated']} generated, {gen_errors} generator error(s)."
    )
    print(final_msg)
    _write_status(
        status_path,
        stage="complete",
        done=verified_count,
        total=target,
        message=final_msg,
        running=False,
    )
    return funnel


def main() -> int:
    """CLI entry point for the batch generation and validation loop."""
    parser = argparse.ArgumentParser(description="Run resumable batch task generation and validation.")
    parser.add_argument("--target", type=int, default=35, help="Target number of verified tasks (default: 35)")
    parser.add_argument("--seeds", default="0-20", help="Seed range or list, e.g. 0-20 or 1,2,3 (default: 0-20)")
    parser.add_argument("--repos", default="all", help="'all' or comma-separated repo names (default: all)")
    parser.add_argument(
        "--difficulties",
        default="all",
        help="'all' or comma-separated difficulties (default: all)",
    )
    parser.add_argument("--model", default=None, help="Optional LLM model override for generator")
    parser.add_argument("--docker", action="store_true", help="Run validation pytest inside Docker")
    args = parser.parse_args()

    funnel = run_batch(
        target=args.target,
        seeds=args.seeds,
        repos=args.repos,
        difficulties=args.difficulties,
        model=args.model,
        docker=args.docker,
    )
    print(json.dumps(funnel, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
