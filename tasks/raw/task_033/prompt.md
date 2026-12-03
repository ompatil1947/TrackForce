# Feature: Gift Wrap Service Fee & Option

## Overview
Implement a gift wrap service feature for the `shop_app` repository. Customers can opt-in to gift wrapping per item or across the entire cart for a configurable per-unit or per-item flat fee. This feature must touch exactly two source files: `src/cart.py` and `src/pricing.py`, maintaining 100% backward compatibility with all existing public APIs.

## Requirements

### 1. `src/cart.py` (`ShoppingCart` updates)
Add support for tracking gift wrap status on cart items or the cart:
- Add a method `set_gift_wrap(self, sku: str, wrapped: bool) -> None` that sets whether a specific item in the cart is gift wrapped.
  - Raise `CartError` if `sku` is not in the cart.
  - Raise `CartError` if `wrapped` is not a boolean (e.g. integer or string).
- Add a method `is_gift_wrapped(self, sku: str) -> bool` that returns whether an item is gift wrapped. Raise `CartError` if `sku` is not in the cart.
- Add a method `gift_wrap_subtotal(self, fee_per_item: float = 2.50) -> float` that calculates the total gift wrapping fee for all gift-wrapped items in the cart.
  - Validate `fee_per_item`: must be a non-negative float/int (not a bool). Raise `CartError` if negative or invalid type.

### 2. `src/pricing.py` (Pricing and Receipt updates)
- Update `calculate_total` to optionally incorporate gift wrap fees:
  - Add parameter `gift_wrap_fee: float = 0.0`. If provided, it adds to the subtotal before discount/tax or after discount depending on standard policies—specifically, compute total as: `subtotal = cart.subtotal() + cart.gift_wrap_subtotal(gift_wrap_fee)`, apply percentage discount, then calculate tax.
  - Validate `gift_wrap_fee`: must be non-negative (raise `CartError` if negative or invalid type).
- Update `format_receipt` to include `gift_wrap_fee: float = 0.0` parameter.
  - If any items are gift wrapped and `gift_wrap_fee > 0`, include a line item on the receipt such as `Gift Wrapping: $X.XX` just before Subtotal or as part of item breakdown.

## Error Handling
- Raise `CartError` (inheriting from `ValueError`) for any invalid inputs (negative fees, invalid booleans, missing SKUs).
