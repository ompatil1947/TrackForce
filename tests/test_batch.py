"""Unit tests for batch.py resumable generation and validation pipeline."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import batch
import generator
import validator


def test_batch_parsers() -> None:
    assert batch.parse_seeds("0-3") == [0, 1, 2, 3]
    assert batch.parse_seeds("1,3,5-6") == [1, 3, 5, 6]
    assert batch.parse_repos("all") == ["config_parser", "shop_app", "todo_cli"]
    assert batch.parse_difficulties("all") == ["easy", "medium", "hard"]


def test_batch_resumable_and_handles_generator_errors(tmp_path: Path, monkeypatch) -> None:
    project_dir = validator.PROJECTS_DIR / "shop_app"
    orig_cart = (project_dir / "src" / "cart.py").read_text(encoding="utf-8")
    calls = []

    def fake_generate_task(repo, difficulty, seed, task_id, *, model=None, output_root=None, **_kwargs):
        calls.append((repo, difficulty, seed, task_id))
        if seed == 0 and difficulty == "medium":
            raise generator.TaskGenerationError("simulated LLM failure")

        method_name = f"has_sku_{seed}_{difficulty}"
        updated = {
            "src/cart.py": orig_cart
            + f"\n    def {method_name}(self, sku: str) -> bool:\n        return sku in self._items\n"
        }
        patch_text = generator.build_solution_patch(project_dir, updated)
        tdir = Path(output_root) / task_id
        tdir.mkdir(parents=True, exist_ok=True)
        (tdir / "prompt.md").write_text(f"# Feature: {method_name}\n", encoding="utf-8")
        (tdir / "test_feature.py").write_text(
            f"from src.cart import ShoppingCart\ndef test_{method_name}():\n    assert ShoppingCart().{method_name}('X') is False\n",
            encoding="utf-8",
        )
        (tdir / "solution.patch").write_text(patch_text, encoding="utf-8")
        (tdir / "metadata.json").write_text(
            json.dumps(
                {
                    "task_id": task_id,
                    "repo": repo,
                    "repo_version": generator.compute_repo_version(project_dir),
                    "difficulty": difficulty,
                    "seed": seed,
                    "generator_model": "stub",
                    "required_functions": [f"ShoppingCart.{method_name}"],
                    "test_file_target": "tests/test_feature.py",
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        return tdir

    monkeypatch.setattr(generator, "generate_task", fake_generate_task)

    funnel = batch.run_batch(
        target=2,
        seeds="0-2",
        repos="shop_app",
        difficulties="easy,medium",
        base_dir=tmp_path,
    )
    assert funnel["verified"] == 2
    status = json.loads((tmp_path / "results" / "status.json").read_text(encoding="utf-8"))
    assert status["running"] is False
    assert status["done"] == 2
    assert status["total"] == 2

    # Resuming with same target should immediately skip and not call generator
    prev_calls = len(calls)
    funnel2 = batch.run_batch(
        target=2,
        seeds="0-2",
        repos="shop_app",
        difficulties="easy,medium",
        base_dir=tmp_path,
    )
    assert len(calls) == prev_calls
    assert funnel2["verified"] == 2
