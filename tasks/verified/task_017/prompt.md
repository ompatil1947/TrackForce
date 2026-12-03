# Feature: Cart Item Sorting and Ordering

## Background & Requirements
As our shopping cart grows, customers and reporting tools need a way to view cart items in specific sorted orders (e.g., by unit price, total line amount, product name, or quantity). 

We need to add item sorting capability to the `ShoppingCart` class in `src/cart.py` and expose sorting support / formatting enhancements in `src/pricing.py`.

### Specifications

1. **`ShoppingCart` updates (`src/cart.py`)**:
   - Add method: `def sort_items(self, by: str = "name", reverse: bool = False) -> List[CartItem]`
   - Parameters:
     - `by` (str): Field to sort by. Supported values: `"name"`, `"sku"`, `"unit_price"`, `"line_total"`, `"quantity"`. If an unsupported value is passed, raise a `CartError`.
     - `reverse` (bool): If True, sort in descending order. Default is `False` (ascending).
   - Returns a new list of `CartItem` objects sorted according to the criteria without mutating the internal cart storage order (or returning a sorted copy of `items()`).

2. **`pricing.py` updates (`src/pricing.py`)**:
   - Update `format_receipt` to accept optional sorting parameters: `sort_by: Optional[str] = None` and `sort_reverse: bool = False`.
   - If `sort_by` is provided, print the receipt items in the sorted order returned by `cart.sort_items(by=sort_by, reverse=sort_reverse)`. If `sort_by` is `None`, output items in standard insertion order (matching existing behavior).
   - Raise `CartError` if an invalid `sort_by` parameter is passed through to `cart.sort_items`.

### Error Handling & Validation
- Pass invalid sorting keys (e.g., `"unknown"`) to `sort_items`, raising `CartError`.
- Preserve all existing functionality, exceptions, and method signatures across both modified files.
