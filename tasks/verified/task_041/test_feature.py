"""Tests for cart merge utility."""

import pytest

from src.cart import ShoppingCart, merge_carts
from src.models import CartError, Product


def test_merge_empty_carts() -> None:
    c1 = ShoppingCart()
    c2 = ShoppingCart()
    merged = merge_carts(c1, c2)
    assert merged.is_empty()
    assert merged is not c1
    assert merged is not c2


def test_merge_disjoint_carts() -> None:
    p1 = Product(sku="A1", name="Apple", unit_price=1.0)
    p2 = Product(sku="B1", name="Banana", unit_price=2.0)
    c1 = ShoppingCart()
    c1.add_item(p1, 2)
    c2 = ShoppingCart()
    c2.add_item(p2, 3)

    merged = merge_carts(c1, c2)
    assert merged.item_count() == 5
    assert len(merged.items()) == 2
    assert merged.get_item("A1").quantity == 2
    assert merged.get_item("B1").quantity == 3

    # Ensure original carts are unchanged
    assert c1.item_count() == 2
    assert c2.item_count() == 3


def test_merge_overlapping_carts() -> None:
    p1 = Product(sku="A1", name="Apple", unit_price=1.0)
    p1_dup = Product(sku="A1", name="Apple", unit_price=1.0)
    c1 = ShoppingCart()
    c1.add_item(p1, 2)
    c2 = ShoppingCart()
    c2.add_item(p1_dup, 4)

    merged = merge_carts(c1, c2)
    assert merged.item_count() == 6
    assert len(merged.items()) == 1
    assert merged.get_item("A1").quantity == 6


def test_merge_conflicting_prices() -> None:
    p1 = Product(sku="A1", name="Apple", unit_price=1.0)
    p2 = Product(sku="A1", name="Apple", unit_price=1.5)
    c1 = ShoppingCart()
    c1.add_item(p1, 2)
    c2 = ShoppingCart()
    c2.add_item(p2, 1)

    with pytest.raises(CartError, match="unit_price"):
        merge_carts(c1, c2)


def test_merge_with_empty_cart() -> None:
    p1 = Product(sku="A1", name="Apple", unit_price=1.0)
    c1 = ShoppingCart()
    c1.add_item(p1, 5)
    c2 = ShoppingCart()

    merged = merge_carts(c1, c2)
    assert merged.item_count() == 5
    assert merged.get_item("A1").quantity == 5
