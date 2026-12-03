"""Tests for minimum spend threshold shipping fee rule."""

import pytest

from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import calculate_total_with_shipping


def test_calculate_total_with_shipping_below_threshold():
    cart = ShoppingCart()
    p = Product(sku="SKU1", name="Widget", unit_price=20.0)
    cart.add_item(p, quantity=2)  # subtotal 40.0
    # 40.0 < 50.0 threshold, so +5.00 shipping = 45.00
    total = calculate_total_with_shipping(cart, tax_rate=0.0, discount_percent=0.0, shipping_fee=5.00, free_shipping_threshold=50.00)
    assert total == 45.00


def test_calculate_total_with_shipping_above_threshold():
    cart = ShoppingCart()
    p = Product(sku="SKU1", name="Widget", unit_price=30.0)
    cart.add_item(p, quantity=2)  # subtotal 60.0
    # 60.0 >= 50.0 threshold, so 0 shipping = 60.00
    total = calculate_total_with_shipping(cart, tax_rate=0.0, discount_percent=0.0, shipping_fee=5.00, free_shipping_threshold=50.00)
    assert total == 60.00


def test_calculate_total_with_shipping_discount_drops_below():
    cart = ShoppingCart()
    p = Product(sku="SKU1", name="Widget", unit_price=30.0)
    cart.add_item(p, quantity=2)  # subtotal 60.0
    # 20% discount on 60.0 = 48.0 (below 50.0 threshold), adds 5.00 shipping -> 53.0
    total = calculate_total_with_shipping(cart, tax_rate=0.0, discount_percent=20.0, shipping_fee=5.00, free_shipping_threshold=50.00)
    assert total == 53.00


def test_calculate_total_with_shipping_with_tax():
    cart = ShoppingCart()
    p = Product(sku="SKU1", name="Widget", unit_price=20.0)
    cart.add_item(p, quantity=1)  # subtotal 20.0 (< 50.0 threshold)
    # discounted + shipping = 20.0 + 5.0 = 25.0
    # tax @ 10% on 25.0 = 2.50 -> total 27.50
    total = calculate_total_with_shipping(cart, tax_rate=0.10, discount_percent=0.0, shipping_fee=5.00, free_shipping_threshold=50.00)
    assert total == 27.50


def test_calculate_total_with_shipping_invalid_arguments():
    cart = ShoppingCart()
    with pytest.raises(CartError):
        calculate_total_with_shipping(cart, shipping_fee=-1.0)
    with pytest.raises(CartError):
        calculate_total_with_shipping(cart, free_shipping_threshold=-5.0)
