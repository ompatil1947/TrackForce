# Feature: Add Product Filtering to ShoppingCart

Add a method `filter_items` to the `ShoppingCart` class in `src/cart.py` that allows querying or filtering items currently in the cart based on a predicate function or minimum unit price.

## Requirements
1. Add `def filter_items(self, predicate: Optional[Callable[[CartItem], bool]] = None, min_price: Optional[float] = None) -> List[CartItem]:` to `ShoppingCart` in `src/cart.py`.
2. If neither `predicate` nor `min_price` is provided (both are `None`), return a list of all items in the cart (equivalent to `self.items()`).
3. If `min_price` is provided (as a `float` or `int`), filter out items where `item.product.unit_price < min_price`. Raise `CartError` if `min_price` is negative or of invalid type (such as `bool`).
4. If `predicate` is provided, keep only items for which `predicate(item)` evaluates to `True`. Raise `CartError` if `predicate` is not callable.
5. If both `predicate` and `min_price` are provided, both conditions must be satisfied.
6. Ensure all existing cart behavior remains unchanged.
