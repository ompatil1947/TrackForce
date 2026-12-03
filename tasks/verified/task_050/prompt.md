# Feature: Maximum Cart Item Limit Enforcement

Implement maximum cart item unit limit enforcement on `ShoppingCart` and related pricing/checkout support to ensure that a customer's total item count does not exceed a configured maximum limit.

## Requirements

1. Modify `src/cart.py`: Add a maximum unit item limit enforcement mechanism to `ShoppingCart`.
   - Add `max_items: Optional[int] = None` parameter to `ShoppingCart.__init__(self, max_items: Optional[int] = None)`. If `max_items` is provided, it must be an integer > 0 (otherwise raise `CartError`).
   - Add method `set_max_items(self, max_items: Optional[int]) -> None` to update or clear the limit. If an integer is passed, it must be > 0 (otherwise raise `CartError`).
   - Add method `get_max_items(self) -> Optional[int]` to retrieve the current limit.
   - Update `add_item(self, product: Product, quantity: int = 1) -> CartItem` and `update_quantity(self, sku: str, quantity: int) -> None` to check whether adding or updating the quantity would exceed `max_items` (based on `item_count()`). If adding/updating exceeds `max_items`, raise `CartError`.

2. Modify `src/pricing.py`: Add receipt indication or validation support for cart item limits.
   - Update `format_receipt(cart: ShoppingCart, tax_rate: float = 0.0, discount_percent: float = 0.0) -> str` to include a summary line showing the item count and max limit if `cart.get_max_items()` is set (e.g. `Item Limit: X/Y units`).
