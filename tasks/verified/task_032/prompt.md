# Feature: Minimum Spend Threshold Shipping Fee Rule

## Background & Goal
We want to add a shipping fee rule helper function to `src/pricing.py` that determines whether a shipping fee applies based on a minimum spend threshold and calculates the final total including shipping.

## Requirements
Implement the following function in `src/pricing.py`:

```python
def calculate_total_with_shipping(
    cart: ShoppingCart,
    tax_rate: float = 0.0,
    discount_percent: float = 0.0,
    shipping_fee: float = 5.00,
    free_shipping_threshold: float = 50.00,
) -> float:
```

### Behavior & Validation
1. **Threshold check**: Compare the discounted subtotal (after percentage discount is applied, *before* tax) against `free_shipping_threshold`. If the discounted subtotal is **strictly less than** `free_shipping_threshold`, add the `shipping_fee` to the amount before calculating tax.
2. **Tax application**: Sales tax is calculated on the subtotal (plus shipping fee if applicable, after discount). Specifically, `calculate_total_with_shipping` should return `calculate_total` on the discounted amount plus the shipping fee (or tax on discounted amount if shipping is free).
3. **Validation**: Raise `CartError` if `shipping_fee < 0` or `free_shipping_threshold < 0`.
4. **Preserve existing behavior**: `calculate_total` and all other functions in `src/pricing.py` must remain completely unmodified and fully functional.
