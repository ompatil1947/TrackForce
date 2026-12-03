# shop_app

A lightweight, dependency-free shopping cart and pricing library.

## Structure

- `src/models.py`: Data models (`Product`, `CartItem`) and `CartError` validation exception.
- `src/cart.py`: `ShoppingCart` management (add, remove, update quantity, subtotal, clear).
- `src/pricing.py`: Discount, tax, total calculation, and receipt formatting helpers.
- `tests/test_shop_app.py`: Unit tests covering cart mutations, validation, and pricing.

## Running Tests

```bash
pytest
```
