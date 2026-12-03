# Feature: Cart State Snapshot and Rollback Operations

Add support for capturing an in-memory snapshot of the shopping cart's current item state and rolling back the cart to a previously captured snapshot.

## Requirements

1. Modify `src/models.py` (or introduce snapshot support/helper model if needed, or implement methods directly on `ShoppingCart` in `src/cart.py`). Note: Touch exactly 2 source files: `src/cart.py` and `src/pricing.py` (or `src/models.py`). Let's choose `src/cart.py` and `src/pricing.py` by placing snapshot creation and restoration methods on `ShoppingCart` in `src/cart.py` and a receipt/pricing helper or rollback summary helper in `src/pricing.py`, OR implement snapshotting directly on `ShoppingCart` in `src/cart.py` and a rollback/diff utility in `src/pricing.py`.
   
   Specifically:
   - **`src/cart.py`**: Add methods to `ShoppingCart`:
     - `def create_snapshot(self) -> dict` (or a dedicated snapshot object/dictionary representation of SKUs and quantities that can be used to restore state).
     - `def restore_snapshot(self, snapshot: dict) -> None` that resets the cart's items to match the given snapshot exactly. Validate that `snapshot` is a valid dictionary mapping SKU strings to positive integer quantities; raise `CartError` if invalid.
   - **`src/pricing.py`**: Add a helper function:
     - `def compare_cart_snapshot(cart: ShoppingCart, snapshot: dict) -> Dict[str, int]` that returns a dictionary describing quantity differences (current quantity minus snapshot quantity) for items, or raise `CartError` if inputs are invalid.

2. **Validation & Edge Cases**:
   - Raising `CartError` when attempting to restore a snapshot with invalid structure or negative/non-integer quantities.
   - Ensuring existing cart methods remain fully operational and backward-compatible.
