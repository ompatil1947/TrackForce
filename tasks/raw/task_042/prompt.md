# Feature: Cart Item Bundling and Promotional Bundle Validation

Implement a feature that allows defining product bundles and validating or applying them to a `ShoppingCart`.

## Requirements

1. Add a `ProductBundle` dataclass in `src/models.py` (or a suitable model module) representing a bundle requirement:
   - `bundle_id`: `str`
   - `name`: `str`
   - `required_skus`: `List[str]` (list of distinct SKUs required in the bundle)
   - `bundle_price`: `float` (discounted total price for the bundle combination)
   - Must validate that `bundle_id` and `name` are non-empty strings, `required_skus` is a non-empty list of non-empty strings, and `bundle_price` is non-negative, raising `CartError` on invalid inputs.

2. Add bundle management and application helpers in a new module or within `src/pricing.py` / `src/cart.py`. Let's add them to `src/pricing.py` (or `src/cart.py`), specifically:
   - `calculate_bundle_savings(cart: ShoppingCart, bundles: List[ProductBundle]) -> float`: Calculate total potential savings if applicable bundles are matched in the cart. A bundle is matched if the cart contains at least 1 unit of each SKU in `required_skus`. If multiple bundles can be matched or overlapping bundles exist, apply them greedily or return the maximum savings.
   - `calculate_total_with_bundles(cart: ShoppingCart, bundles: List[ProductBundle], tax_rate: float = 0.0, discount_percent: float = 0.0) -> float`: Compute final total after substituting bundle pricing for matching bundle component items, then applying regular percentage discount and tax.
   - `format_receipt_with_bundles(cart: ShoppingCart, bundles: List[ProductBundle], tax_rate: float = 0.0, discount_percent: float = 0.0) -> str`: Format a receipt including applied bundle discounts.

3. Raise `CartError` where appropriate (e.g., negative amounts, invalid bundle structures).
4. Maintain 100% backward compatibility with all existing tests.
