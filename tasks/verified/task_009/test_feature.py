import pytest
from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import (
    apply_fixed_discount,
    calculate_total_with_coupon,
    format_receipt,
)


def test_apply_fixed_discount_basic():
    assert apply_fixed_discount(100.0, 15.0) == 85.0
    assert apply_fixed_discount(50.0, 10.50) == 39.50


def test_apply_fixed_discount_capping():
    # Discount greater than amount should floor at 0.0
    assert apply_fixed_discount(20.0, 25.0) == 0.0


def test_apply_fixed_discount_validation():
    with pytest.raises(CartError):
        apply_fixed_discount(-10.0, 5.0)
    with pytest.raises(CartError):
        apply_fixed_discount(50.0, -5.0)


def test_calculate_total_with_coupon_combined():
    p = Product(sku="A1", name="Widget", unit_price=100.0)
    cart = ShoppingCart()
    cart.add_item(p, quantity=2)  # Subtotal = 200.0

    # 10% percent discount -> 180.0, then $20 fixed discount -> 160.0, 10% tax -> 176.0
    total = calculate_total_with_coupon(
        cart, tax_rate=0.10, percent_discount=10.0, fixed_discount=20.0
    )
    assert total == 176.0


def test_format_receipt_with_fixed_discount():
    p = Product(sku="B2", name="Gadget", unit_price=50.0)
    cart = ShoppingCart()
    cart.add_item(p, quantity=2)  # Subtotal = 100.0

    receipt = format_receipt(
        cart, tax_rate=0.0, discount_percent=0.0, fixed_discount=10.0
    )
    assert "Subtotal: $100.00" in receipt
    assert "Coupon / Fixed Discount: -$10.00" in receipt
    assert "Total: $90.00" in receipt
