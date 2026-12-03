# Feature: Cart JSON Serialization

Add support for exporting cart contents to a JSON-serializable dictionary structure.

## Requirements
1. Add a function `cart_to_dict(cart: ShoppingCart) -> dict` in `src/pricing.py` (or a suitable existing module) that serializes a `ShoppingCart` instance into a plain Python dictionary.
2. The dictionary structure should contain:
   - `items`: a list of dictionaries, each representing a `CartItem` with keys: `sku`, `name`, `unit_price`, `quantity`, and `line_total`.
   - `item_count`: total integer count of units (`cart.item_count()`).
   - `subtotal`: float subtotal (`cart.subtotal()`).
3. Edge Cases:
   - If the cart is empty, `items` should be an empty list `[]`, `item_count` should be `0`, and `subtotal` should be `0.0`.
   - Ensure all floating-point values are correctly rounded (matching `line_total` and `subtotal`).
   - Raise `CartError` if the argument passed is not a `ShoppingCart` instance.
