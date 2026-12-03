"""Tests for cart item search and query filter features."""

import pytest

from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import summarize_filtered_subtotal


@pytest.fixture
py_catalog():
    return {
        "apple": Product(sku="FRUIT-01", name="Fresh Apple", unit_price=1.50),
        "banana": Product(sku="FRUIT-02", name="Organic Banana", unit_price=0.75),
        "laptop": Product(sku="TECH-99", name="Super Laptop Pro", unit_price=1200.00),
        "mouse": Product(sku="TECH-01", name="Wireless Mouse", unit_price=25.00),
    }


def test_search_items_basic_query(py_catalog):
    cart = ShoppingCart()
    cart.add_item(py_catalog["apple"], 4)
    cart.add_item(py_catalog["banana"], 10)
    cart.add_item(py_catalog["laptop"], 1)

    # Search by case-insensitive name substring
    results = cart.search_items(query="apple")
    assert len(results) == 1
    assert results[0].product.sku == "FRUIT-01"

    # Search by SKU substring
    results_sku = cart.search_items(query="TECH")
    assert len(results_sku) == 1
    assert results_sku[0].product.sku == "TECH-99"


def test_search_items_price_and_quantity_filters(py_catalog):
    cart = ShoppingCart()
    cart.add_item(py_catalog["apple"], 2)   # 1.50
    cart.add_item(py_catalog["banana"], 20)  # 0.75
    cart.add_item(py_catalog["mouse"], 3)    # 25.00
    cart.add_item(py_catalog["laptop"], 1)  # 1200.00

    # Price range filter
    results = cart.search_items(min_price=1.00, max_price=50.00)
    skus = {item.product.sku for item in results}
    assert skus == {"FRUIT-01", "TECH-01"}

    # Min quantity filter
    results_qty = cart.search_items(min_quantity=5)
    assert len(results_qty) == 1
    assert results_qty[0].product.sku == "FRUIT-02"

    # Combined filters
    results_combined = cart.search_items(min_price=0.50, max_price=2.00, min_quantity=5)
    assert len(results_combined) == 1
    assert results_combined[0].product.sku == "FRUIT-02"


def test_search_items_validation_errors(py_catalog):
    cart = ShoppingCart()
    cart.add_item(py_catalog["apple"], 1)

    with pytest.raises(CartError):
        cart.search_items(min_price=-5.0)

    with pytest.raises(CartError):
        cart.search_items(min_price=10.0, max_price=5.0)

    with pytest.raises(CartError):
        cart.search_items(min_quantity=0)

    with pytest.raises(CartError):
        cart.search_items(min_quantity=True)

    with pytest.raises(CartError):
        cart.search_items(query=123)


def test_summarize_filtered_subtotal(py_catalog):
    cart = ShoppingCart()
    cart.add_item(py_catalog["apple"], 4)   # 1.50 * 4 = 6.00
    cart.add_item(py_catalog["banana"], 10) # 0.75 * 10 = 7.50
    cart.add_item(py_catalog["mouse"], 2)   # 25.00 * 2 = 50.00

    # Filter fruits (apple & banana)
    sub = summarize_filtered_subtotal(cart, query="fruit")
    assert sub == 13.50

    # Filter by price range
    sub_price = summarize_filtered_subtotal(cart, max_price=30.00)
    assert sub_price == 63.50
