"""Unit tests for currency conversion and multi-currency receipts."""

import pytest

from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import calculate_total, convert_amount, format_receipt


def test_convert_amount_basic():
    rates = {"USD": 1.0, "EUR": 0.85, "GBP": 0.75}
    assert convert_amount(100.0, "EUR", rates, "USD") == 85.0
    assert convert_amount(100.0, "USD", rates, "USD") == 100.0


def test_convert_amount_invalid():
    rates = {"USD": 1.0}
    with pytest.raises(CartError):
        convert_amount(100.0, "JPY", rates, "USD")
    with pytest.raises(CartError):
        convert_amount(-50.0, "EUR", rates, "USD")
    with pytest.raises(CartError):
        convert_amount(50.0, "EUR", {"EUR": -1.0}, "USD")


def test_calculate_total_with_currency():
    p = Product(sku="SKU1", name="Widget", unit_price=100.0)
    cart = ShoppingCart()
    cart.add_item(p, 1)
    rates = {"USD": 1.0, "EUR": 0.90}
    total_eur = calculate_total(cart, tax_rate=0.10, discount_percent=10.0, target_currency="EUR", exchange_rates=rates)
    # subtotal = 100, discounted = 90, tax 10% = 99.0 USD, converted to EUR at 0.90 = 89.10
    assert total_eur == 89.10


def test_format_receipt_multi_currency():
    p = Product(sku="SKU2", name="Gadget", unit_price=50.0)
    cart = ShoppingCart()
    cart.add_item(p, 2)
    rates = {"USD": 1.0, "CAD": 1.25}
    receipt = format_receipt(cart, tax_rate=0.0, discount_percent=0.0, target_currency="CAD", exchange_rates=rates)
    assert "CAD" in receipt
    assert "$125.00" in receipt or "125.00" in receipt


def test_format_receipt_invalid_currency_raises():
    p = Product(sku="SKU3", name="Thing", unit_price=10.0)
    cart = ShoppingCart()
    cart.add_item(p, 1)
    with pytest.raises(CartError):
        format_receipt(cart, target_currency="XYZ", exchange_rates={"USD": 1.0})
