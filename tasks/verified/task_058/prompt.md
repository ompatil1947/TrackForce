# Feature: Cart Summary Statistics and Pricing Breakdown Helper

## Background & Objective
We want to add a helper function in `src/pricing.py` named `get_cart_summary` that returns a structured dictionary containing detailed statistical breakdown of a shopping cart's pricing metrics (such as item types count, total units, subtotal, discount amount, tax amount, and final total) for use in analytics and API responses.

## Requirements
1. Add `get_cart_summary(cart: ShoppingCart, tax_rate: float = 0.0, discount_percent: float = 0.0) -> dict` in `src/pricing.py`.
2. Export `get_cart_summary` in `src/__init__.py` and add it to `__all__`.
3. The returned dictionary must contain the following keys with accurate values:
   - `"unique_items_count"`: int (number of distinct SKUs in the cart)
   - `"total_units"`: int (sum of quantities across all items)
   - `"subtotal"`: float (pre-tax, pre-discount sum of line totals, rounded to 2 decimal places)
   - `"discount_percent"`: float (the applied discount percentage)
   - `"discount_amount"`: float (absolute monetary amount discounted, rounded to 2 decimal places)
   - `"tax_rate"`: float (the applied decimal tax rate)
   - `"tax_amount"`: float (absolute monetary sales tax calculated, rounded to 2 decimal places)
   - `"total"`: float (final grand total after discount and tax, rounded to 2 decimal places)
4. Raise existing `CartError` from `src/models.py` if `tax_rate < 0` or `discount_percent` is outside `0` to `100` (utilizing the validation in `apply_discount` and `calculate_tax`).
