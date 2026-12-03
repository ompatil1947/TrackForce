# Feature: Category-Based Bulk Tiered Discounts

## Overview
Add a category attribute to `Product` and implement a flexible tiered bulk discounting engine in `src/pricing.py` and `src/cart.py`. This allows applying category-specific percentage discounts based on the total quantity or subtotal of items belonging to a given product category within the cart.

## Requirements

1. **Data Model (`src/models.py`)**:
   - Update the `Product` dataclass to accept an optional `category: str = "general"` attribute. If `category` is passed as empty or whitespace-only strings, raise `CartError`.
   - Ensure all existing `Product` instantiation behavior without `category` remains fully backward-compatible (defaults to `"general"`).

2. **Cart & Item Enhancements (`src/cart.py`)**:
   - Add a method `category_subtotal(self, category: str) -> float` to `ShoppingCart` which computes the sum of `line_total` for all items whose product belongs to the specified category (case-insensitive or exact match? Let's use case-insensitive matching or exact matching, standard exact/strip match is fine, let's make it case-insensitive or exact. Let's require case-insensitive or exact: exact match or stripped lower-case). Let's use `category.strip().lower()` for robust matching.
   - Add a method `category_item_count(self, category: str) -> int` to `ShoppingCart` which sums the item quantities for a given category.

3. **Pricing & Bulk Discount Rules (`src/pricing.py`)**:
   - Implement a `TieredDiscountRule` dataclass (or dictionary-based config) or a function `apply_tiered_category_discount(cart: ShoppingCart, category: str, min_quantity: int, discount_percent: float) -> float` or a more general `calculate_total_with_tiered_discounts(...)`.
   - Specifically, implement: `apply_category_discount(cart: ShoppingCart, category_rules: Dict[str, Tuple[int, float]], tax_rate: float = 0.0, base_discount_percent: float = 0.0) -> float` where `category_rules` maps a category name to a tuple of `(min_quantity_threshold, discount_percent)`. If the category's total quantity in the cart meets or exceeds `min_quantity_threshold`, that category's items receive the tier discount.
   - Update `calculate_total` or provide `calculate_total_with_tiers(cart: ShoppingCart, category_rules: Optional[Dict[str, Tuple[int, float]]] = None, tax_rate: float = 0.0, discount_percent: float = 0.0) -> float`.
   - Update `format_receipt` to optionally accept `category_rules` and clearly display applied category tiered discounts on the receipt.

## Error Handling
- Raise `CartError` if `category` is invalid.
- Raise `CartError` if discount thresholds or percentages are negative or out of bounds (0-100).
