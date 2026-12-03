"""Tests for cart item sorting and sorted receipt formatting."""

import pytest

from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import format_receipt


def test_sort_items_by_name() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="SKU-B", name="Banana", unit_price=1.50)
    p2 = Product(sku="SKU-A", name="Apple", unit_price=2.00)
    p3 = Product(sku="SKU-C", name="Cherry", unit_price=0.50)
    cart.add_item(p1, quantity=1)
    cart.add_item(p2, quantity=2)
    cart.add_item(p3, quantity=5)

    sorted_items = cart.sort_items(by="name", reverse=False)
    assert [item.product.name for item in sorted_items] == ["Apple", "Banana", "Cherry"]

    sorted_desc = cart.sort_items(by="name", reverse=True)
    assert [item.product.name for item in sorted_desc] == ["Cherry", "Banana", "Apple"]


def test_sort_items_by_unit_price_and_line_total() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="SKU-1", name="Cheap", unit_price=1.00)
    p2 = Product(sku="SKU-2", name="Expensive", unit_price=10.00)
    cart.add_item(p1, quantity=5)  # line_total = 5.00
    cart.add_item(p2, quantity=2)  # line_total = 20.00

    # Sort by unit_price ascending
    by_price = cart.sort_items(by="unit_price", reverse=False)
    assert [item.product.sku for item in by_price] == ["SKU-1", "SKU-2"]

    # Sort by line_total descending
    by_total = cart.sort_items(by="line_total", reverse=True)
    assert [item.product.sku for item in by_total] == ["SKU-2", "SKU-1"]


def test_sort_items_invalid_key() -> None:
    cart = ShoppingCart()
    p = Product(sku="SKU-1", name="Item", unit_price=5.00)
    cart.add_item(p)

    with pytest.raises(CartError, match="Invalid sort field"):
        cart.sort_items(by="invalid_field")


def test_format_receipt_with_sorting() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="Z-SKU", name="Zebra", unit_price=3.00)
    p2 = Product(sku="A-SKU", name="Aardvark", unit_price=1.00)
    cart.add_item(p1, quantity=1)
    cart.add_item(p2, quantity=4)

    # Default receipt (insertion order)
    default_receipt = format_receipt(cart)
    lines = default_receipt.splitlines()
    assert "Zebra" in lines[1]
    assert "Aardvark" in lines[2]

    # Sorted receipt by name
    sorted_receipt = format_receipt(cart, sort_by="name")
    sorted_lines = sorted_receipt.splitlines()
    assert "Aardvark" in sorted_lines[1]
    assert "Zebra" in sorted_lines[2]


def test_format_receipt_invalid_sort_raises() -> None:
    cart = ShoppingCart()
    cart.add_item(Product(sku="S1", name="Test", unit_price=2.0))
    with pytest.raises(CartError):
        format_receipt(cart, sort_by="bad_sort_key")
