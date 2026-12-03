# Feature: CSV Receipt and Line Item Export

## Overview
Implement a robust CSV export feature for the shopping cart and receipt data. This task involves updating `src/models.py` and `src/pricing.py` (or `src/cart.py`) to provide clean CSV serialization of cart line items and receipt summaries.

## Requirements
1. In `src/models.py`, add a method on `CartItem` or a helper function in `src/pricing.py` to export cart items as CSV formatted strings.
2. In `src/pricing.py`, implement `export_receipt_csv(cart: ShoppingCart, tax_rate: float = 0.0, discount_percent: float = 0.0) -> str`:
   - Generates a CSV string representing the cart breakdown.
   - Header row: `sku,name,unit_price,quantity,line_total`
   - One row per line item.
   - Summary footer rows or fields can be included, or standard CSV format with columns: `sku,name,unit_price,quantity,line_total` followed by summary rows or standard tabular output. Let's make it a standard tabular CSV where summary rows start with special prefixes or columns (e.g., header: `type,sku,name,unit_price,quantity,amount`).
   - Even simpler and cleaner: `export_receipt_csv` returns a CSV string containing all line items and final financial totals (Subtotal, Discount, Tax, Total).
   - Input validation: Raise `CartError` if `tax_rate < 0` or `discount_percent` is outside `0-100`.
3. Preserve all existing functionality, type annotations, and docstrings.
