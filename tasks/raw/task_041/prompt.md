# Feature: Cart Item Validation and Weight-Based Shipping Surcharge Helper

Add a new helper function `calculate_shipping_surcharge` in `src/pricing.py` that computes a weight-based shipping surcharge for a shopping cart based on item quantities and a per-unit weight attribute.

## Requirements
1. Modify or extend `Product` or add a helper function `calculate_shipping_surcharge(cart: ShoppingCart, base_rate: float = 5.0, per_unit_weight: float = 1.0) -> float` in `src/pricing.py`.
   Wait, let's look at `Product`. `Product` has `sku`, `name`, `unit_price`. Since `Product` does not have weight, let's define a simpler, non-intrusive feature: **Cart Item SKU Intersect / Common Items Comparison helper**, OR since product weight isn't in `Product`, let's check the theme "merge/diff/comparison or deduplication utilities" and seed 4 constraints (task_004 was diff, but we can do a cart merge utility `merge_carts(cart1: ShoppingCart, cart2: ShoppingCart) -> ShoppingCart` or `find_common_skus(cart1: ShoppingCart, cart2: ShoppingCart) -> List[str]`).
   Let's check the suggested theme: merge/diff/comparison or deduplication utilities.
   Let's design a feature: **Cart Merge Utility** (`merge_carts`) in `src/cart.py` or `src/pricing.py`.

2. Add a function `merge_carts(cart1: ShoppingCart, cart2: ShoppingCart) -> ShoppingCart` in `src/cart.py` (or `src/pricing.py`). Let's put it in `src/cart.py`:
   `def merge_carts(cart1: ShoppingCart, cart2: ShoppingCart) -> ShoppingCart`:
   - Creates and returns a *new* `ShoppingCart` containing all items from `cart1` and `cart2`.
   - If a SKU exists in both carts, their quantities are summed up.
   - If the same SKU appears in both carts with differing `unit_price`, raise `CartError`.
   - Neither `cart1` nor `cart2` should be modified in place.

3. Edge Cases:
   - Merging empty carts returns an empty new cart.
   - Raising `CartError` when unit prices conflict between `cart1` and `cart2` for the same SKU.
   - Ensuring input carts remain untouched.

## File and Signature
- File: `src/cart.py`
- Function: `def merge_carts(cart1: ShoppingCart, cart2: ShoppingCart) -> ShoppingCart`
