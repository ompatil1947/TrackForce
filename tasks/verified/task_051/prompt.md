# Feature: Cart Item Quantity Limits and Purchase Quota Enforcement

## Background & Objective
Add support for per-product quantity limits and cart-wide quantity/unit quota enforcement in `shop_app`. Retailers often need to restrict certain high-demand promotional items to a maximum number of units per item or per cart to prevent hoarding or overselling.

## Requirements

1. **Model Updates (`src/models.py`)**: 
   - Update `Product` dataclass (or support optional parameter) to include an optional `max_quantity_per_cart: Optional[int] = None` field. If provided, it must be a positive integer (`> 0`), otherwise raise `CartError`.
   - Update `CartError` usage appropriately.

2. **Cart Quota Enforcement (`src/cart.py`)**: 
   - Add `max_units_limit: Optional[int] = None` property/attribute to `ShoppingCart` (can be set during `__init__(self, max_units_limit: Optional[int] = None)` or updated via a method, but must default to `None` for backward compatibility).
   - In `ShoppingCart.add_item` and `ShoppingCart.update_quantity`, enforce:
     - Product-level `max_quantity_per_cart`: if adding or updating an item exceeds the product's individual `max_quantity_per_cart` limit, raise `CartError`.
     - Cart-level `max_units_limit`: if adding or updating items causes the total item count (`cart.item_count()`) to exceed `max_units_limit`, raise `CartError`.

3. **Pricing & Receipts (`src/pricing.py`)**: 
   - Ensure all existing receipt formatting, calculation, and tax/discount functions continue to work seamlessly with carts having quantity constraints.

## Edge Cases & Error Handling
- If `max_quantity_per_cart` is violated when calling `add_item`, `CartError` must be raised and the cart state must remain unmodified.
- If `max_units_limit` is violated, `CartError` must be raised.
- Invalid `max_quantity_per_cart` (e.g. `<= 0` or boolean) passed to `Product` creation must raise `CartError`.
- Passing invalid `max_units_limit` (e.g. `<= 0`) to `ShoppingCart` initialization must raise `CartError`.
