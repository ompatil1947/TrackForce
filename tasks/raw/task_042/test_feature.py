"""Tests for cart item bundling and promotional bundle pricing."""

import pytest

from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import (
    ProductBundle,
    calculate_bundle_savings,
    calculate_total_with_bundles,
    format_receipt_with_bundles,
)


def test_product_bundle_validation():
    with pytest.raises(CartError):
        ProductBundle(bundle_id="", name="Bundle A", required_skus=["SKU1"], bundle_price=10.0)
    with pytest.raises(CartError):
        ProductBundle(bundle_id="B1", name="Bundle A", required_skus=[], bundle_price=10.0)
    with pytest.raises(CartError):
        ProductBundle(bundle_id="B1", name="Bundle A", required_skus=["SKU1"], bundle_price=-5.0)


def test_calculate_bundle_savings_no_match():
    cart = ShoppingCart()
    p1 = Product(sku="SKU1", name="Item 1", unit_price=20.0)
    cart.add_item(p1, 1)
    bundle = ProductBundle(bundle_id="B1", name="Promo Bundle", required_skus=["SKU1", "SKU2"], bundle_price=25.0)
    savings = calculate_bundle_savings(cart, [bundle])
    assert savings == 0.0


def test_calculate_bundle_savings_single_match():
    cart = ShoppingCart()
    p1 = Product(sku="SKU1", name="Item 1", unit_price=20.0)
    p2 = Product(sku="SKU2", name="Item 2", unit_price=15.0)
    cart.add_item(p1, 1)
    cart.add_item(p2, 1)
    # Regular subtotal = 35.0. Bundle price = 25.0 -> Savings = 10.0
    bundle = ProductBundle(bundle_id="B1", name="Promo Bundle", required_skus=["SKU1", "SKU2"], bundle_price=25.0)
    savings = calculate_bundle_savings(cart, [bundle])
    assert savings == 10.0


def test_calculate_total_with_bundles():
    cart = ShoppingCart()
    p1 = Product(sku="SKU1", name="Item 1", unit_price=20.0)
    p2 = Product(sku="SKU2", name="Item 2", unit_price=15.0)
    cart.add_item(p1, 1)
    cart.add_item(p2, 1)
    bundle = ProductBundle(bundle_id="B1", name="Promo Bundle", required_skus=["SKU1", "SKU2"], bundle_price=25.0)
    total = calculate_total_with_bundles(cart, [bundle], tax_rate=0.10, discount_percent=0.0)
    # Subtotal 35, bundle savings 10 -> adjusted subtotal 25, tax 10% -> 27.50
    assert total == 27.50


def test_format_receipt_with_bundles():
    cart = ShoppingCart()
    p1 = Product(sku="SKU1", name="Item 1", unit_price=20.0)
    p2 = Product(sku="SKU2", name="Item 2", unit_price=15.0)
    cart.add_item(p1, 1)
    cart.add_item(p2, 1)
    bundle = ProductBundle(bundle_id="B1", name="Promo Bundle", required_skus=["SKU1", "SKU2"], bundle_price=25.0)
    receipt = format_receipt_with_bundles(cart, [bundle], tax_rate=0.0, discount_percent=0.0)
    assert "Promo Bundle" in receipt
    assert "Bundle Savings" in receipt
    assert "Total: $25.00" in receipt
