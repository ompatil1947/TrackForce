import pytest
from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import validate_cart_limits


def test_cart_item_limit_total_units_happy():
    cart = ShoppingCart()
    cart.set_item_limit(5, "total_units")
    p = Product(sku="SKU1", name="Widget", unit_price=10.0)
    cart.add_item(p, 3)
    assert cart.item_count() == 3
    assert validate_cart_limits(cart) is True


def test_cart_item_limit_total_units_exceeded():
    cart = ShoppingCart()
    cart.set_item_limit(5, "total_units")
    p = Product(sku="SKU1", name="Widget", unit_price=10.0)
    cart.add_item(p, 3)
    with pytest.raises(CartError):
        cart.add_item(p, 3)


def test_cart_item_limit_unique_skus_exceeded():
    cart = ShoppingCart()
    cart.set_item_limit(2, "unique_skus")
    p1 = Product(sku="SKU1", name="Widget A", unit_price=10.0)
    p2 = Product(sku="SKU2", name="Widget B", unit_price=15.0)
    p3 = Product(sku="SKU3", name="Widget C", unit_price=20.0)
    cart.add_item(p1, 1)
    cart.add_item(p2, 1)
    with pytest.raises(CartError):
        cart.add_item(p3, 1)


def test_invalid_limit_parameters():
    cart = ShoppingCart()
    with pytest.raises(CartError):
        cart.set_item_limit(0, "total_units")
    with pytest.raises(CartError):
        cart.set_item_limit(-5, "total_units")
    with pytest.raises(CartError):
        cart.set_item_limit(5, "invalid_type")


def test_remove_limit_with_none():
    cart = ShoppingCart()
    cart.set_item_limit(1, "total_units")
    p = Product(sku="SKU1", name="Widget", unit_price=10.0)
    cart.add_item(p, 1)
    cart.set_item_limit(None, "total_units")
    cart.add_item(p, 5)
    assert cart.item_count() == 6
    assert validate_cart_limits(cart) is True
