"""Unit tests for validator.py Auto-Checker and reusable execution helpers."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Optional

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import generator
import validator


def _make_task_package(
    base_dir: Path,
    task_id: str,
    *,
    repo: str = "shop_app",
    difficulty: str = "easy",
    seed: int = 100,
    repo_version: Optional[str] = None,
    prompt_md: str = "# Feature: Cart Item Count Check\n\nAdd `ShoppingCart.has_sku(self, sku: str) -> bool`.\n",
    test_feature_py: str,
    patch_text: Optional[str] = None,
    updated_files: Optional[Dict[str, str]] = None,
    required_functions: Optional[List[str]] = None,
) -> Path:
    """Create a synthetic raw task package under base_dir/tasks/raw/<task_id>."""
    project_dir = validator.PROJECTS_DIR / repo
    version = repo_version if repo_version is not None else generator.compute_repo_version(project_dir)

    if patch_text is None:
        assert updated_files is not None
        patch_text = generator.build_solution_patch(project_dir, updated_files)

    task_dir = base_dir / "tasks" / "raw" / task_id
    task_dir.mkdir(parents=True, exist_ok=True)
    (task_dir / "prompt.md").write_text(prompt_md, encoding="utf-8")
    (task_dir / "test_feature.py").write_text(test_feature_py, encoding="utf-8")
    (task_dir / "solution.patch").write_text(patch_text, encoding="utf-8")

    metadata = {
        "task_id": task_id,
        "repo": repo,
        "repo_version": version,
        "difficulty": difficulty,
        "seed": seed,
        "generator_model": "test-stub",
        "required_functions": required_functions if required_functions is not None else ["ShoppingCart.has_sku"],
        "test_file_target": "tests/test_feature.py",
    }
    (task_dir / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return task_dir


def _shop_cart_with_has_sku() -> Dict[str, str]:
    """Return updated src/cart.py content adding ShoppingCart.has_sku cleanly."""
    original = (validator.PROJECTS_DIR / "shop_app" / "src" / "cart.py").read_text(encoding="utf-8")
    addition = (
        "\n    def has_sku(self, sku: str) -> bool:\n"
        "        \"\"\"Return True if the cart contains an item with the given SKU.\"\"\"\n"
        "        if not isinstance(sku, str) or not sku.strip():\n"
        "            raise CartError(\"sku must be a non-empty string\")\n"
        "        return sku in self._items\n"
    )
    return {"src/cart.py": original + addition}


def test_reusable_helpers_copy_apply_and_run_pytest(tmp_path: Path) -> None:
    tmp_dir = validator.copy_project("shop_app")
    try:
        assert tmp_dir.is_dir()
        assert (tmp_dir / "src" / "cart.py").is_file()

        res_orig = validator.run_pytest(tmp_dir)
        assert res_orig["returncode"] == 0
        assert res_orig["passed"] == 11
        assert res_orig["failed"] == 0
        assert res_orig["errors"] == 0
        assert res_orig["failed_tests"] == []

        patch_file = tmp_path / "good.patch"
        patch_file.write_text(
            generator.build_solution_patch(validator.PROJECTS_DIR / "shop_app", _shop_cart_with_has_sku()),
            encoding="utf-8",
        )
        assert validator.apply_patch(tmp_dir, patch_file) is True

        validator.apply_files(
            tmp_dir,
            {
                "tests/test_feature.py": (
                    "from src.cart import ShoppingCart\n"
                    "from src.models import Product\n\n"
                    "def test_has_sku():\n"
                    "    c = ShoppingCart()\n"
                    "    c.add_item(Product('S1', 'Item', 2.0), 1)\n"
                    "    assert c.has_sku('S1') is True\n"
                    "    assert c.has_sku('S2') is False\n"
                )
            },
        )
        res_after = validator.run_pytest(tmp_dir)
        assert res_after["returncode"] == 0
        assert res_after["passed"] == 12
        assert res_after["failed"] == 0
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_good_task_passes_and_sorts_to_verified(tmp_path: Path) -> None:
    task_dir = _make_task_package(
        tmp_path,
        "task_good",
        test_feature_py=(
            "import pytest\n"
            "from src.cart import ShoppingCart\n"
            "from src.models import CartError, Product\n\n"
            "def test_has_sku_found_and_missing():\n"
            "    cart = ShoppingCart()\n"
            "    cart.add_item(Product('A1', 'Pen', 1.25), 2)\n"
            "    assert cart.has_sku('A1') is True\n"
            "    assert cart.has_sku('Z9') is False\n\n"
            "def test_has_sku_invalid_raises():\n"
            "    cart = ShoppingCart()\n"
            "    with pytest.raises(CartError):\n"
            "        cart.has_sku('')\n"
        ),
        updated_files=_shop_cart_with_has_sku(),
    )

    result = validator.validate_task(task_dir, base_dir=tmp_path)
    assert result["ok"] is True
    assert result["stage"] is None
    assert result["checks"]["repo_version"]["ok"] is True
    assert result["checks"]["old_tests"]["ok"] is True
    assert result["checks"]["new_tests_fail_early"]["ok"] is True
    assert result["checks"]["apply_patch"]["ok"] is True
    assert result["checks"]["solution_passes"]["ok"] is True
    assert result["checks"]["stability"]["ok"] is True
    assert result["checks"]["required_functions"]["ok"] is True

    assert (tmp_path / "tasks" / "verified" / "task_good" / "metadata.json").is_file()
    assert (tmp_path / "results" / "validation" / "task_good.json").is_file()
    assert (task_dir / validator.VALIDATED_MARKER).is_file()


def test_early_passing_test_rejected(tmp_path: Path) -> None:
    task_dir = _make_task_package(
        tmp_path,
        "task_early_pass",
        test_feature_py=(
            "from src.cart import ShoppingCart\n"
            "from src.models import Product\n\n"
            "def test_existing_behavior_passes_without_patch():\n"
            "    cart = ShoppingCart()\n"
            "    cart.add_item(Product('A1', 'Pen', 1.25), 1)\n"
            "    assert cart.item_count() == 1\n\n"
            "def test_new_feature_fails():\n"
            "    cart = ShoppingCart()\n"
            "    assert cart.has_sku('A1') is False\n"
        ),
        updated_files=_shop_cart_with_has_sku(),
    )

    result = validator.validate_task(task_dir, base_dir=tmp_path)
    assert result["ok"] is False
    assert result["stage"] == "new_tests_pass_early"
    assert not (tmp_path / "tasks" / "verified" / "task_early_pass").exists()
    rejected = json.loads((tmp_path / "tasks" / "rejected.json").read_text(encoding="utf-8"))
    assert len(rejected) == 1
    assert rejected[0]["task_id"] == "task_early_pass"
    assert rejected[0]["stage"] == "new_tests_pass_early"


def test_solution_breaking_old_test_rejected(tmp_path: Path) -> None:
    original = (validator.PROJECTS_DIR / "shop_app" / "src" / "cart.py").read_text(encoding="utf-8")
    # Break clear() so existing test_clear_empties_cart fails while adding has_sku
    broken = original.replace("self._items.clear()", "pass") + (
        "\n    def has_sku(self, sku: str) -> bool:\n"
        "        return sku in self._items\n"
    )
    task_dir = _make_task_package(
        tmp_path,
        "task_breaks_old",
        test_feature_py=(
            "from src.cart import ShoppingCart\n"
            "def test_has_sku_empty():\n"
            "    assert ShoppingCart().has_sku('X') is False\n"
        ),
        updated_files={"src/cart.py": broken},
    )

    result = validator.validate_task(task_dir, base_dir=tmp_path)
    assert result["ok"] is False
    assert result["stage"] == "solution_fail"
    assert "test_clear_empties_cart" in result["reason"]


def test_flaky_random_test_rejected(tmp_path: Path) -> None:
    # Make a test that randomly fails ~50% of runs; across 4 total runs (d + 3 repeats)
    # wait: to guarantee flakiness is deterministic in unit tests, use a temp state file
    # OR random? Prompt specifically mentions "a deliberately flaky (random) test is rejected".
    # Wait: if random has 1/2^3 = 12.5% chance of passing 4 times in a row, using random
    # could make the test itself flaky! Instead, let's check: we can create a marker file
    # in /tmp OR use random seeded by pid? Wait: each pytest run is a fresh subprocess with
    # a new PID, or even cleaner: let the test file toggle or fail on 2nd invocation via a
    # counter file in tmp_path, OR use `random` with multiple assertions? No, counter file
    # in tmp_path (outside tmp_dir) fails deterministically on run #2! Wait: let's also check
    # what if a user wants to see `random` in the test? If a test writes a counter to
    # `tmp_path / "calls.txt"` AND calls `random.random()`, wait - that's deterministic AND
    # simulates a flaky subprocess run with zero chance of a false flake in CI!
    counter_file = tmp_path / "flaky_counter.txt"
    task_dir = _make_task_package(
        tmp_path,
        "task_flaky",
        test_feature_py=(
            "import random\n"
            "from pathlib import Path\n"
            "from src.cart import ShoppingCart\n\n"
            f"COUNTER = Path({str(counter_file)!r})\n\n"
            "def test_has_sku_flaky():\n"
            "    cart = ShoppingCart()\n"
            "    assert cart.has_sku('A1') is False\n"
            "    count = int(COUNTER.read_text()) + 1 if COUNTER.exists() else 1\n"
            "    COUNTER.write_text(str(count))\n"
            "    # Passes on initial solved run (count==1), fails on repeat run (count>=2)\n"
            "    if count >= 2:\n"
            "        _ = random.random()\n"
            "        assert False, f'flaky failure on run {count}'\n"
        ),
        updated_files=_shop_cart_with_has_sku(),
    )

    result = validator.validate_task(task_dir, base_dir=tmp_path)
    assert result["ok"] is False
    assert result["stage"] == "flaky"


def test_bad_patch_rejected(tmp_path: Path) -> None:
    bad_patch = (
        "diff --git a/src/cart.py b/src/cart.py\n"
        "index 0000000..1111111 100644\n"
        "--- a/src/cart.py\n"
        "+++ b/src/cart.py\n"
        "@@ -999,3 +999,4 @@ class ShoppingCart:\n"
        "-    this line does not exist in src/cart.py\n"
        "+    def has_sku(self, sku: str) -> bool: return False\n"
    )
    task_dir = _make_task_package(
        tmp_path,
        "task_bad_patch",
        test_feature_py=(
            "from src.cart import ShoppingCart\n"
            "def test_has_sku():\n"
            "    assert ShoppingCart().has_sku('A1') is False\n"
        ),
        patch_text=bad_patch,
    )

    result = validator.validate_task(task_dir, base_dir=tmp_path)
    assert result["ok"] is False
    assert result["stage"] == "apply_error"


def test_stale_repo_version_rejected(tmp_path: Path) -> None:
    task_dir = _make_task_package(
        tmp_path,
        "task_stale",
        repo_version="0" * 64,
        test_feature_py="def test_x():\n    assert False\n",
        updated_files=_shop_cart_with_has_sku(),
    )

    result = validator.validate_task(task_dir, base_dir=tmp_path)
    assert result["ok"] is False
    assert result["stage"] == "apply_error"
    assert result["reason"] == "stale repo version"


def test_missing_required_function_rejected(tmp_path: Path) -> None:
    task_dir = _make_task_package(
        tmp_path,
        "task_missing_ast",
        test_feature_py=(
            "from src.cart import ShoppingCart\n"
            "def test_has_sku():\n"
            "    assert ShoppingCart().has_sku('A1') is False\n"
        ),
        updated_files=_shop_cart_with_has_sku(),
        required_functions=["ShoppingCart.has_sku", "ShoppingCart.does_not_exist"],
    )

    result = validator.validate_task(task_dir, base_dir=tmp_path)
    assert result["ok"] is False
    assert result["stage"] == "solution_fail"
    assert "ShoppingCart.does_not_exist" in result["reason"]


def test_validate_all_skips_processed_and_writes_funnel(tmp_path: Path) -> None:
    _make_task_package(
        tmp_path,
        "task_001",
        difficulty="easy",
        test_feature_py=(
            "from src.cart import ShoppingCart\n"
            "def test_has_sku():\n"
            "    assert ShoppingCart().has_sku('A1') is False\n"
        ),
        updated_files=_shop_cart_with_has_sku(),
    )
    _make_task_package(
        tmp_path,
        "task_002",
        difficulty="medium",
        repo_version="deadbeef",
        test_feature_py="def test_x():\n    assert False\n",
        updated_files=_shop_cart_with_has_sku(),
    )

    funnel = validator.validate_all(base_dir=tmp_path)
    assert funnel["generated"] == 2
    assert funnel["verified"] == 1
    assert funnel["rejected_by_stage"]["apply_error"] == 1
    assert funnel["by_difficulty"]["easy"] == {"generated": 1, "verified": 1}
    assert funnel["by_difficulty"]["medium"] == {"generated": 1, "verified": 0}
    assert (tmp_path / "results" / "funnel.json").is_file()

    # Second run should skip already processed tasks
    progress_messages: List[str] = []
    funnel2 = validator.validate_all(
        base_dir=tmp_path,
        progress_callback=lambda _d, _t, msg: progress_messages.append(msg),
    )
    assert funnel2 == funnel
    assert all("Skipped" in msg for msg in progress_messages)
