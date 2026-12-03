# Feature: Cart Comparison and SKU Diff Utilities

## Background & Objective
Implement shopping cart comparison and diff utilities in `shop_app`. Users or admin tooling often need to compare two shopping carts (e.g., saved cart vs. active cart, or comparing items between two sessions) to see which items are missing, common, or have differing quantities.

## Requirements
1. Modify `src/models.py` (or add a dataclass/helper if appropriate, but keeping models clean) and `src/cart.py` (or `src/pricing.py`). Let's place the comparison logic in `src/cart.py` and supporting data models/validation in `src/models.py`.
2. Specifically, touch exactly two files under `src/`: `src/models.py` and `src/cart.py`.
3. Add a dataclass `CartDiff` in `src/models.py` with fields:
   - `added_skus`: `List[str]` (skus present in target cart but not in base cart)
   - `removed_skus`: `List[str]` (skus present in base cart but not in target cart)
   - `common_skus`: `List[str]` (skus present in both carts)
   - `quantity_changes`: `Dict[str, int]` (sku -> difference in quantity `target_qty - base_qty` for common skus where quantities differ)
   - Add `__post_init__` validation raising `CartError` if lists/dicts are malformed or invalid if required, or validate input arguments when generating the diff.
4. Add a method `compare_with(self, other: ShoppingCart) -> CartDiff` on `ShoppingCart` in `src/cart.py`:
   - Compare `self` (base cart) against `other` (target cart).
   - Validate that `other` is an instance of `ShoppingCart`; if not, raise `CartError` ("Comparison target must be a ShoppingCart instance.").
   - Return a `CartDiff` object capturing added skus, removed skus, common skus, and quantity changes.

## Existing API Preservation
- Do not break any existing methods or tests.
- Raise `CartError` for invalid arguments.
