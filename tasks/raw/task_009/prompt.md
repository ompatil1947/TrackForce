# Feature: Coupon Codes and Fixed-Amount Discounts

## Background & Requirements
Currently, `shop_app` only supports percentage-based storewide discounts via `discount_percent`. E-commerce workflows frequently require coupon codes or fixed-amount monetary discounts (e.g., $10.00 off an order) in addition to or instead of percentage discounts.

Your task is to add support for fixed-amount discounts and coupon validation/application to the `shop_app` package.

### 1. Update `src/pricing.py`
Implement two new helper functions:
- `apply_fixed_discount(amount: float, discount_amount: float) -> float`: Apply a fixed monetary discount to an amount. It must:
  - Raise `CartError` if `amount < 0`.
  - Raise `CartError` if `discount_amount < 0`.
  - Ensure the discounted total does not drop below `0.0` (cap the discount at `amount`). Return the rounded result to 2 decimal places.

- `calculate_total_with_coupon(cart: ShoppingCart, tax_rate: float = 0.0, percent_discount: float = 0.0, fixed_discount: float = 0.0) -> float`: Compute the final cart total after applying both a percentage discount and a fixed monetary discount sequentially (percentage discount applied first to the subtotal, followed by subtracting the fixed discount amount, then adding sales tax to the resulting non-negative taxable amount).
  - Raise `CartError` if `fixed_discount < 0`.

### 2. Update `src/cart.py` (or `src/pricing.py` as appropriate, noting the 2-file touch limit: `src/pricing.py` and `src/cart.py`)
Add coupon/discount tracking or management methods/attributes to `ShoppingCart` or enhance receipt generation. Specifically, update `format_receipt` in `src/pricing.py` (or add receipt support) to accept optional `fixed_discount: float = 0.0` and correctly reflect fixed discount lines on the receipt if `fixed_discount > 0`.

### Specifications & Constraints
- Touch exactly 2 source files under `src/`: `src/cart.py` and `src/pricing.py`.
- Preserve 100% of existing public APIs and behaviors.
- Use `CartError` from `src.models` for any invalid inputs or negative values.
