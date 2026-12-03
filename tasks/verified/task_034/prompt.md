# Feature: Gift Card Redemption and Ledger Management

## Overview
Implement a gift card redemption and balance tracking system for the `shop_app` repository. This feature allows users to apply one or more gift cards to a shopping cart, tracking remaining balances and deducting gift card amounts during final total calculation and receipt formatting.

## Detailed Requirements

1. **Data Model (`src/models.py`)**:
   - Add a `GiftCard` dataclass (frozen=True) with fields:
     - `code`: `str` (non-empty string, validated in `__post_init__` raising `CartError` if invalid)
     - `balance`: `float` (initial monetary balance, non-negative, raising `CartError` if negative)
   - Add `GiftCardError(CartError)` or raise `CartError` for invalid gift card operations.

2. **Cart Integration (`src/cart.py`)**:
   - Update `ShoppingCart` to support adding gift cards:
     - `apply_gift_card(self, gift_card: GiftCard) -> None`: Adds a gift card to the cart. If the gift card code is already applied to the cart, raise a `CartError`. If the gift card balance is zero or negative, raise `CartError`.
     - `remove_gift_card(self, code: str) -> None`: Removes an applied gift card by code. Raises `CartError` if the code is not applied.
     - `gift_cards(self) -> List[GiftCard]`: Returns a list of all currently applied gift cards.
     - `gift_card_balance_total(self) -> float`: Returns the sum of balances across all applied gift cards.
     - Update `clear(self)` to also clear all applied gift cards.

3. **Pricing and Receipt Integration (`src/pricing.py`)**:
   - Update `calculate_total(cart: ShoppingCart, tax_rate: float = 0.0, discount_percent: float = 0.0) -> float`:
     - Compute subtotal -> apply percentage discount -> calculate tax -> add tax to discounted subtotal -> subtract applied gift card balances (down to a minimum total of $0.00).
   - Update `format_receipt(cart: ShoppingCart, tax_rate: float = 0.0, discount_percent: float = 0.0) -> str`:
     - Include applied gift cards listed below tax/discount lines (e.g. `Gift Card (GC123): -$20.00`).
     - Show the final remaining Total after gift card deductions (cannot be negative; minimum $0.00).

## Edge Cases & Error Handling
- Applying duplicate gift cards raises `CartError`.
- Removing non-existent gift cards raises `CartError`.
- Gift cards with zero or negative initial balance raise `CartError` upon creation or application.
- Total calculation never drops below `0.00` even if gift card balances exceed the gross cart total.
