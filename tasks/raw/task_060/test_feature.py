import pytest
from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import calculate_total, format_receipt


def test_product_category_default_and_validation():
    p = Product(sku="SKU1", name="Widget", unit_price=10.0)
    assert p.category == "general"
    
    p_cat = Product(sku="SKU2", name="Gadget", unit_price=20.0, category="electronics")
    assert p_cat.category == "electronics"

    with pytest.raises(CartError):
        Product(sku="SKU3", name="Bad", unit_price=10.0, category="   ")


def test_cart_promotion_rule_management():
    cart = ShoppingCart()
    cart.add_promotion_rule("rule1", "category_discount", target_category="electronics", threshold=50.0, value=10.0)
    rules = cart.list_promotion_rules()
    assert len(rules) == 1
    assert rules[0]["rule_id"] == "rule1"

    cart.remove_promotion_rule("rule1")
    assert len(cart.list_promotion_rules()) == 0

    with pytest.raises(CartError):
        cart.add_promotion_rule("rule2", "invalid_type")


def test_handling_fee_management():
    cart = ShoppingCart()
    assert cart.get_handling_fee() == 0.0
    cart.set_handling_fee(5.50)
    assert cart.get_handling_fee() == 5.50

    with pytest.raises(CartError):
        cart.set_handling_fee(-1.0)


def test_calculate_total_with_promotions_and_handling_fee():
    cart = ShoppingCart()
    p1 = Product(sku="E1", name="Phone", unit_price=100.0, category="electronics")
    cart.add_item(p1, quantity=1)
    
    cart.add_promotion_rule("r_elec", "category_discount", target_category="electronics", threshold=50.0, value=20.0)
    cart.set_handling_fee(10.0)
    
    # Subtotal: 100.0
    # Category discount (20% off electronics > 50): 100 * 0.8 = 80.0
    # Handling fee: +10.0 -> 90.0
    # Tax (10%): 90 * 0.10 = 9.0 -> Total = 99.0
    total = calculate_total(cart, tax_rate=0.10, discount_percent=0.0)
    assert total == 99.0


def test_format_receipt_includes_promotions_and_fees():
    cart = ShoppingCart()
    p1 = Product(sku="B1", name="Book", unit_price=30.0, category="books")
    cart.add_item(p1, quantity=2)
    cart.add_promotion_rule("r_sku", "sku_fixed_discount", target_sku="B1", value=5.0)
    cart.set_handling_fee(4.0)
    
    receipt = format_receipt(cart, tax_rate=0.0, discount_percent=0.0)
    assert "Handling Fee: $4.00" in receipt
    assert "Promotion" in receipt
    assert "Total: $54.00" in receipt
