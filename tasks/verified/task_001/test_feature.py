"""Tests for ShoppingCart.filter_items feature."""

pytest_plugins = []

import pytest
from src.cart import ShoppingCart
from src.models import CartError, Product


def test_filter_items_no_filters() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="A1", name="Apple", unit_price=1.50)
    p2 = Product(sku="B2", name="Banana", unit_price=0.75)
    cart.add_item(p1, 2)
    cart.add_item(p2, 3)

    items = cart.filter_items()
    assert len(items) == 2
    assert {item.product.sku for item in items} == {"A1", "B2"}


def test_filter_items_by_min_price() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="A1", name="Apple", unit_price=1.50)
    p2 = Product(sku="B2", name="Banana", unit_price=0.75)
    p3 = Product(sku="C3", name="Caviar", unit_price=50.00)
    cart.add_item(p1, 1)
    cart.add_item(p2, 1)
    cart.add_item(p3, 1)

    items = cart.filter_items(min_price=1.00)
    assert len(items) == 2
    assert {item.product.sku for item in items} == {"A1", "C3"}


def test_filter_items_by_predicate() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="A1", name="Apple", unit_price=1.50)
    p2 = Product(sku="B2", name="Banana", unit_price=0.75)
    cart.add_item(p1, 1)
    cart.add_item(p2, 5)

    items = cart.filter_items(predicate=lambda item: item.quantity > 2)
    assert len(items) == 1
    assert items[0].product.sku == "B2"


def test_filter_items_combined() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="A1", name="Apple", unit_price=1.50)
    p2 = Product(sku="B2", name="Banana", unit_price=0.75)
    p3 = Product(sku="C3", name="Cherry", unit_price=3.00)
    cart.add_item(p1, 1)
    cart.add_item(p2, 4)
    cart.add_item(p3, 2)

    items = cart.filter_items(predicate=lambda item: item.quantity < 3, min_price=2.00)
    assert len(items) == 1
    assert items[0].product.sku == "C3"


def test_filter_items_errors() -> None:
    cart = ShoppingCart()
    with pytest.raises(CartError):
        cart.filter_items(min_price=-1.0)

    with pytest.raises(CartError):
        cart.filter_items(min_price=True)  # type: ignore

    with pytest.raises(CartError):
        cart.filter_items(predicate="not_callable")  # type: ignore
