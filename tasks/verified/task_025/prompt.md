# Feature: Batch Add Items Operation on ShoppingCart

## Background & Requirements

Add a batch item addition method `add_batch` to the `ShoppingCart` class in `src/cart.py`. This allows callers (such as API endpoints or re-ordering workflows) to add multiple products with specified quantities in a single operation.

### Specifications

- **Method Signature**: `def add_batch(self, items: List[Tuple[Product, int]]) -> List[CartItem]:`
- **Behavior**: 
  - Iterates through the provided list of `(product, quantity)` tuples and adds each item to the shopping cart using the existing rules of `add_item` (including incrementing quantities if the product SKU already exists or validating unit prices if mismatched).
  - Returns a list of the resulting `CartItem` objects added/updated.
  - **Atomicity / Validation**: If any product or quantity in the batch is invalid (e.g. invalid quantity, negative price, or price mismatch against an existing cart item), validation rules should trigger standard `CartError` exceptions. (Note: Depending on implementation, you may validate all items first or process them sequentially; processing sequentially or with validation check first is acceptable as long as `CartError` is correctly raised and invalid states do not corrupt the cart partially if validation fails).
  
### Edge Cases to Handle
- Passing an empty list should return an empty list and leave the cart unmodified.
- Passing invalid quantities (non-integers, booleans, negative or zero quantities) must raise `CartError`.
- Passing duplicate SKUs within the same batch list should aggregate correctly (or accumulate quantities successfully).
- Ensuring exact return types and compatibility with existing tests.
