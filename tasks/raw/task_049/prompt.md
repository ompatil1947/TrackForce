# Feature: Maximum Cart Item Limit Enforcement

## Overview
Add a maximum item limit constraint feature to `ShoppingCart` and pricing helpers so that store owners can enforce a ceiling on either the total item count or unique SKU count per cart, preventing bulk abuse or oversized orders.

## Specification

1. Add a method to `ShoppingCart` in `src/cart.py`:
   - `set_item_limit(self, max_items: Optional[int], limit_type: str = "total_units") -> None`
     - Sets a maximum limit on the cart.
     - `max_items`: Positive integer limit, or `None` to remove/disable the limit.
     - `limit_type`: Either `"total_units"` (limiting sum of all quantities) or `"unique_skus"` (limiting number of distinct products). If any other string is passed or if `max_items` is invalid (non-positive integer, boolean, etc.), raise `CartError`.

2. Add a method/helper to `ShoppingCart` or check limits during `add_item` / `update_quantity`:
   - When `add_item` or `update_quantity` is called, if the resulting cart state would exceed the configured `max_items` limit for the specified `limit_type`, raise a `CartError` detailing the violation.

3. Add a helper function in `src/pricing.py` or inspect limits:
   - `validate_cart_limits(cart: ShoppingCart) -> bool`
     - Returns `True` if the cart complies with its configured limits, or raises `CartError` if limits are violated.
