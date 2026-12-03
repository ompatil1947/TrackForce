# Feature: Cart Currency Conversion and Multi-Currency Receipt Formatting

## Background & Objective
Add support for currency conversion rates and multi-currency receipt formatting to the `shop_app` repository. Specifically, users should be able to register exchange rates relative to a base currency, convert cart totals or line items into target currencies, and format receipts in a specified target currency.

## Requirements
1. **New Model/Exception or Pricing Helpers**: 
   - In `src/pricing.py`, introduce or support currency conversion dictionary / registry or explicit exchange rates.
   - Provide a function `convert_amount(amount: float, source_currency: str, target_currency: str, exchange_rates: Dict[str, float]) -> float` or equivalent, or add currency parameters to pricing and receipt functions.
   - More specifically, update `calculate_total` and `format_receipt` (or provide extended helper functions/parameters) to accept an optional `currency: str = "USD"` and `exchange_rates: Optional[Dict[str, float]] = None`.
2. **Exchange Rate Validation**: 
   - Raise `CartError` if an unknown currency or negative exchange rate/amount is provided.
3. **Receipt Formatting**: 
   - `format_receipt` should display currency symbols or codes (e.g., EUR, GBP, USD) and converted amounts when a target currency is specified.
   - Backward compatibility must be fully preserved when currency parameters are omitted (defaulting to USD / 1.0 rate).

## Function Signatures to Add / Update
- `src/pricing.py`:
  - `convert_amount(amount: float, target_currency: str, exchange_rates: dict, base_currency: str = "USD") -> float`
  - Update `calculate_total(cart: ShoppingCart, tax_rate: float = 0.0, discount_percent: float = 0.0, target_currency: str = "USD", exchange_rates: Optional[dict] = None) -> float`
  - Update `format_receipt(cart: ShoppingCart, tax_rate: float = 0.0, discount_percent: float = 0.0, target_currency: str = "USD", exchange_rates: Optional[dict] = None) -> str`
