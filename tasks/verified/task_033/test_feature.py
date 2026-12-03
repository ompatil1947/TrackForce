import pytest
from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import calculate_total, format_receipt


def test_gift_wrap_basic() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="SKU1", name="Mug", unit_price=10.0)
    p2 = Product(sku="SKU2", name="Book", unit_price=15.0)
    cart.add_item(p1, 2)
    cart.add_item(p2, 1)

    assert cart.is_gift_wrapped("SKU1") is False
    cart.set_gift_wrap("SKU1", True)
    assert cart.is_gift_wrapped("SKU1") is True
    assert cart.is_gift_wrapped("SKU2") is False

    # Default fee per item is 2.50. SKU1 has qty 2, so gift wrap subtotal = 2.50 * 2 = 5.00
    assert cart.gift_wrap_subtotal(2.50) == 5.00


def test_gift_wrap_validation() -> None:
    cart = ShoppingCart()
    p = Product(sku="SKU1", name="Mug", unit_price=10.0)
    cart.add_item(p, 1)

    with pytest.raises(CartError):
        cart.set_gift_wrap("NONEXISTENT", True)

    with pytest.raises(CartError):
        cart.set_gift_wrap("SKU1", "yes")  # type: ignore

    with pytest.raises(CartError):
        cart.gift_wrap_subtotal(-1.0)

    with pytest.raises(CartError):
        cart.gift_wrap_subtotal(True)  # type: ignore


def test_calculate_total_with_gift_wrap() -> None:
    cart = ShoppingCart()
    p = Product(sku="SKU1", name="Mug", unit_price=10.0)
    cart.add_item(p, 2)  # subtotal = 20.0
    cart.set_gift_wrap("SKU1", True)

    # gift wrap fee = 3.0 per unit -> 2 * 3.0 = 6.0
    # total items + wrap = 26.0
    # discount = 10% -> 26.0 * 0.9 = 23.40
    # tax = 10% -> 23.40 * 1.1 = 25.74
    total = calculate_total(cart, tax_rate=0.1, discount_percent=10.0, gift_wrap_fee=3.0)
    assert total == 25.74

    with pytest.raises(CartError):
        calculate_total(cart, gift_wrap_fee=-5.0)


def format_receipt_includes_gift_wrap() -> None:
    cart = ShoppingCart()
    p = Product(sku="SKU1", name="Mug", unit_price=10.0)
    cart.add_item(p, 1)
    cart.set_gift_wrap("SKU1", True)

    receipt = format_receipt(cart, gift_wrap_fee=4.0)
    assert "Gift Wrapping:" in receipt
    assert "$4.00" in receipt
