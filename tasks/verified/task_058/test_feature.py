import pytest
from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import get_cart_summary


def test_get_cart_summary_empty():
    cart = ShoppingCart()
    summary = get_cart_summary(cart, tax_rate=0.08, discount_percent=10.0)
    assert summary["unique_items_count"] == 0
    assert summary["total_units"] == 0
    assert summary["subtotal"] == 0.0
    assert summary["discount_percent"] == 10.0
    assert summary["discount_amount"] == 0.0
    assert summary["tax_rate"] == 0.08
    assert summary["tax_amount"] == 0.0
    assert summary["total"] == 0.0


def test_get_cart_summary_basic_calculations():
    cart = ShoppingCart()
    p1 = Product(sku="A1", name="Apple", unit_price=10.0)
    p2 = Product(sku="B2", name="Banana", unit_price=5.0)
    cart.add_item(p1, quantity=2)
    cart.add_item(p2, quantity=4)
    # Subtotal = 2*10 + 4*5 = 40.0
    summary = get_cart_summary(cart, tax_rate=0.10, discount_percent=20.0)
    assert summary["unique_items_count"] == 2
    assert summary["total_units"] == 6
    assert summary["subtotal"] == 40.0
    assert summary["discount_percent"] == 20.0
    assert summary["discount_amount"] == 8.0
    assert summary["tax_rate"] == 0.10
    assert summary["tax_amount"] == 3.20
    assert summary["total"] == 35.20


def test_get_cart_summary_defaults():
    cart = ShoppingCart()
    p = Product(sku="X1", name="Widget", unit_price=25.50)
    cart.add_item(p, quantity=1)
    summary = get_cart_summary(cart)
    assert summary["unique_items_count"] == 1
    assert summary["total_units"] == 1
    assert summary["subtotal"] == 25.50
    assert summary["discount_percent"] == 0.0
    assert summary["discount_amount"] == 0.0
    assert summary["tax_rate"] == 0.0
    assert summary["tax_amount"] == 0.0
    assert summary["total"] == 25.50


def test_get_cart_summary_invalid_discount():
    cart = ShoppingCart()
    p = Product(sku="X1", name="Widget", unit_price=10.0)
    cart.add_item(p, quantity=1)
    with pytest.raises(CartError):
        get_cart_summary(cart, discount_percent=150.0)


def test_get_cart_summary_invalid_tax_rate():
    cart = ShoppingCart()
    p = Product(sku="X1", name="Widget", unit_price=10.0)
    cart.add_item(p, quantity=1)
    with pytest.raises(CartError):
        get_cart_summary(cart, tax_rate=-0.05)
