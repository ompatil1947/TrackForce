# Feature: Cart Promotion Rule Engine and Conditional Fee Application

Implement a robust promotional rules engine in `src/pricing.py` and stateful promotion management in `src/cart.py` that allows configuring and applying conditional promotion rules (such as buy-X-get-Y-free equivalents, category spending thresholds, or item-specific buy-one-get-one promotions) along with configurable shipping or handling fees.

## Requirements

1. **Data Models (`src/models.py`)**: Add an optional `category: str = "general"` attribute to `Product` (with validation ensuring it is a non-empty string if provided, or defaulting to `"general"`). Update `Product.__post_init__` accordingly.
2. **Cart Promotion Management (`src/cart.py`)**:
   - Add method `add_promotion_rule(self, rule_id: str, rule_type: str, target_sku: Optional[str] = None, target_category: Optional[str] = None, threshold: float = 0.0, value: float = 0.0) -> None`.
   - Add method `remove_promotion_rule(self, rule_id: str) -> None`.
   - Add method `list_promotion_rules(self) -> List[Dict]` returning active promotion rules.
   - Add method `set_handling_fee(self, fee: float) -> None` (raises `CartError` if negative).
   - Add method `get_handling_fee(self) -> float`.
3. **Pricing & Calculation (`src/pricing.py`)**:
   - Update `calculate_total(cart: ShoppingCart, tax_rate: float = 0.0, discount_percent: float = 0.0)` and `format_receipt(cart: ShoppingCart, tax_rate: float = 0.0, discount_percent: float = 0.0)` to incorporate active promotion rules and handling fees.
   - Promotion rules types supported:
     - `"category_discount"`: If the sum of line totals for items matching `target_category` reaches `threshold`, apply `value` (percentage 0-100) discount to those items.
     - `"sku_fixed_discount"`: If `target_sku` is in cart, reduce its unit price / line total by fixed amount `value` per matching unit (capped at line subtotal).
   - Handling fees are added *after* discounts and *before* tax calculation, or according to standard cart flow (subtotal -> apply percentage discount -> apply promotion rule adjustments -> add handling fee -> calculate tax on taxable amount -> final total).
   - Raise `CartError` for invalid rule types, negative thresholds/values, or missing targets.
