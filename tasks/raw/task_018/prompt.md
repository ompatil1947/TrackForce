# Feature: Cart Item Search and Query Filters

## Background
As the `shop_app` shopping cart repository grows, users and automated integrations often need to query or filter the items currently in a `ShoppingCart` based on various criteria (such as price range, keyword search in product names/SKUs, or minimum quantity).

## Requirements
Implement a robust item querying and filtering feature in `src/cart.py` (and supporting helper functions if needed) that allows users to query items in a `ShoppingCart` without modifying the underlying cart state.

### Specifications
1. Add a method `search_items(self, query: Optional[str] = None, min_price: Optional[float] = None, max_price: Optional[float] = None, min_quantity: Optional[int] = None) -> List[CartItem]` to `ShoppingCart` in `src/cart.py`.
   - `query`: If provided as a non-empty string, performs a case-insensitive substring search matching against either the product `name` or product `sku`. If `query` is `None` or empty string `""`, this filter is ignored.
   - `min_price`: If provided, filters for items where `product.unit_price >= min_price`. If `None`, ignored.
   - `max_price`: If provided, filters for items where `product.unit_price <= max_price`. If `None`, ignored.
   - `min_quantity`: If provided, filters for items where `quantity >= min_quantity`. If `None`, ignored.
   - Validation & Error Handling:
     - If `min_price` or `max_price` is negative, or if `min_price is not None and max_price is not None and min_price > max_price`, raise `CartError`.
     - If `min_quantity` is provided and is invalid (<= 0 or not an int, including boolean values), raise `CartError`.
     - If `query` is provided as a non-string type (other than `None`), raise `CartError`.
   - Return value: A list of `CartItem` objects meeting all provided filter criteria. If no items match, return an empty list `[]`.

2. Add a helper function `summarize_filtered_subtotal(cart: ShoppingCart, **filter_kwargs) -> float` in `src/pricing.py` (or as part of pricing helpers) that computes the subtotal (sum of `line_total`) of only the items matching the given filter kwargs passed to `cart.search_items(...)`.
