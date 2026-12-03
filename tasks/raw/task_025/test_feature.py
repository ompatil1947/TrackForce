"""Tests for the batch add items feature in ShoppingCart."""

import pytest

from src.cart import ShoppingCart
from src.models import CartError, Product


def test_add_batch_success() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="SKU-001", name="Apple", unit_price=1.50)
    p2 = Product(sku="SKU-002", name="Banana", unit_price=0.75)

    items = cart.add_batch([(p1, 3), (p2, 5)])
    assert len(items) == 2
    assert cart.item_count() == 8
    assert cart.subtotal() == 8.25


def test_add_batch_empty() -> None:
    cart = ShoppingCart()
    items = cart.add_batch([])
    assert items == []
    assert cart.is_empty() is True


def test_add_batch_with_existing_sku() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="SKU-001", name="Apple", unit_price=1.50)
    cart.add_item(p1, 2)

    items = cart.add_batch([(p1, 3)])
    assert len(items) == 1
    assert items[0].quantity == 5
    assert cart.item_count() == 5


def test_add_batch_invalid_quantity() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="SKU-001", name="Apple", unit_price=1.50)
    with pytest.raises(CartError):
        cart.add_batch([(p1, 0)])


def test_add_batch_price_mismatch() -> None:
    cart = ShoppingCart()
    p1_v1 = Product(sku="SKU-001", name="Apple", unit_price=1.50)
    p1_v2 = Product(sku="SKU-001", name="Apple", unit_price=2.00)
    cart.add_item(p1_v1, 1)

    with pytest.raises(CartError):
        cart.add_batch([(p1_v2, 2)])
