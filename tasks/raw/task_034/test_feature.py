import pytest
from src.cart import ShoppingCart
from src.models import CartError, GiftCard, Product
from src.pricing import calculate_total, format_receipt


def test_gift_card_creation_validation():
    with pytest.raises(CartError):
        GiftCard(code="", balance=50.0)
    with pytest.raises(CartError):
        GiftCard(code="GC1", balance=-10.0)


def test_shopping_cart_gift_card_management():
    cart = ShoppingCart()
    gc = GiftCard(code="GC-100", balance=50.0)
    cart.apply_gift_card(gc)
    assert len(cart.gift_cards()) == 1
    assert cart.gift_card_balance_total() == 50.0

    # Duplicate application
    with pytest.raises(CartError):
        cart.apply_gift_card(GiftCard(code="GC-100", balance=20.0))

    # Remove gift card
    cart.remove_gift_card("GC-100")
    assert cart.is_empty() or len(cart.gift_cards()) == 0
    assert cart.gift_card_balance_total() == 0.0

    # Remove non-existent
    with pytest.raises(CartError):
        cart.remove_gift_card("NONEXISTENT")


def test_calculate_total_with_gift_cards():
    p = Product(sku="SKU1", name="Widget", unit_price=40.0)
    cart = ShoppingCart()
    cart.add_item(p, quantity=2)  # subtotal 80.0

    cart.apply_gift_card(GiftCard(code="GC1", balance=30.0))
    # 80.0 - 30.0 = 50.0
    total = calculate_total(cart, tax_rate=0.0, discount_percent=0.0)
    assert total == 50.0


def test_calculate_total_gift_card_exceeds_subtotal():
    p = Product(sku="SKU1", name="Widget", unit_price=25.0)
    cart = ShoppingCart()
    cart.add_item(p, quantity=1)  # subtotal 25.0

    cart.apply_gift_card(GiftCard(code="GC-BIG", balance=100.0))
    # Total should floor at 0.0
    total = calculate_total(cart, tax_rate=0.0, discount_percent=0.0)
    assert total == 0.0


def test_format_receipt_with_gift_cards():
    p = Product(sku="SKU1", name="Gadget", unit_price=50.0)
    cart = ShoppingCart()
    cart.add_item(p, quantity=1)
    cart.apply_gift_card(GiftCard(code="GIFT50", balance=20.0))

    receipt = format_receipt(cart, tax_rate=0.1, discount_percent=0.0)
    assert "=== RECEIPT ===" in receipt
    assert "GIFT50" in receipt
    assert "-$20.00" in receipt
    assert "Total: $35.00" in receipt
