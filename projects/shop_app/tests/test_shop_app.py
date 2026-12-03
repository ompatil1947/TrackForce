"""Unit tests for shop_app."""

import pytest

from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import apply_discount, calculate_tax, calculate_total, format_receipt


@pytest.fixture
def sample_products():
    return {
        "apple": Product(sku="APL-1", name="Apple", unit_price=1.50),
        "bread": Product(sku="BRD-2", name="Sourdough Bread", unit_price=4.25),
        "milk": Product(sku="MLK-3", name="Whole Milk", unit_price=3.00),
    }


def test_add_item_and_merge_quantities(sample_products):
    cart = ShoppingCart()
    cart.add_item(sample_products["apple"], quantity=2)
    cart.add_item(sample_products["apple"], quantity=3)

    assert cart.item_count() == 5
    assert cart.get_item("APL-1").quantity == 5
    assert cart.subtotal() == 7.50


def test_add_item_rejects_conflicting_price_for_same_sku():
    cart = ShoppingCart()
    cart.add_item(Product(sku="X1", name="Widget", unit_price=10.0), 1)
    with pytest.raises(CartError):
        cart.add_item(Product(sku="X1", name="Widget", unit_price=12.0), 1)


def test_remove_partial_and_full_item(sample_products):
    cart = ShoppingCart()
    cart.add_item(sample_products["bread"], quantity=3)
    cart.remove_item("BRD-2", quantity=1)
    assert cart.get_item("BRD-2").quantity == 2

    cart.remove_item("BRD-2")
    assert cart.get_item("BRD-2") is None
    assert cart.is_empty()


def test_remove_more_than_present_raises(sample_products):
    cart = ShoppingCart()
    cart.add_item(sample_products["milk"], quantity=1)
    with pytest.raises(CartError):
        cart.remove_item("MLK-3", quantity=2)


def test_remove_missing_sku_raises():
    cart = ShoppingCart()
    with pytest.raises(CartError):
        cart.remove_item("MISSING")


def test_update_quantity_and_zero_removes(sample_products):
    cart = ShoppingCart()
    cart.add_item(sample_products["apple"], quantity=2)
    cart.update_quantity("APL-1", 4)
    assert cart.item_count() == 4
    cart.update_quantity("APL-1", 0)
    assert cart.is_empty()


def test_clear_empties_cart(sample_products):
    cart = ShoppingCart()
    cart.add_item(sample_products["apple"], 2)
    cart.add_item(sample_products["milk"], 1)
    cart.clear()
    assert cart.is_empty()
    assert cart.subtotal() == 0.0


def test_product_and_quantity_validation():
    with pytest.raises(CartError):
        Product(sku="", name="Invalid", unit_price=1.0)
    with pytest.raises(CartError):
        Product(sku="A1", name="Negative", unit_price=-0.01)
    cart = ShoppingCart()
    p = Product(sku="A1", name="Valid", unit_price=2.0)
    with pytest.raises(CartError):
        cart.add_item(p, quantity=0)
    with pytest.raises(CartError):
        cart.add_item(p, quantity=True)  # bool is not a valid int quantity


def test_calculate_total_with_discount_and_tax(sample_products):
    cart = ShoppingCart()
    cart.add_item(sample_products["apple"], quantity=4)   # 6.00
    cart.add_item(sample_products["bread"], quantity=2)   # 8.50 -> subtotal 14.50
    # 10% discount -> 13.05, 8% tax -> 1.04, total -> 14.09
    total = calculate_total(cart, tax_rate=0.08, discount_percent=10.0)
    assert total == 14.09


def test_apply_discount_and_tax_invalid_inputs():
    with pytest.raises(CartError):
        apply_discount(10.0, 120.0)
    with pytest.raises(CartError):
        apply_discount(-5.0, 10.0)
    with pytest.raises(CartError):
        calculate_tax(10.0, -0.05)


def test_format_receipt_non_empty_and_empty(sample_products):
    cart = ShoppingCart()
    empty_receipt = format_receipt(cart)
    assert "(empty cart)" in empty_receipt
    assert "Total: $0.00" in empty_receipt

    cart.add_item(sample_products["milk"], quantity=2)
    receipt = format_receipt(cart, tax_rate=0.1, discount_percent=5.0)
    assert "Whole Milk (MLK-3) x2" in receipt
    assert "Discount (5.0%):" in receipt
    assert "Tax (10.0%):" in receipt
    assert "Total: $6.27" in receipt
