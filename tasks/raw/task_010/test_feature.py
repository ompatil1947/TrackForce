import pytest
from src.cart import ShoppingCart
from src.models import CartError, Product, CartItem
from src.pricing import apply_discount, calculate_tax, calculate_total, format_receipt, apply_category_tiered_discount


def test_product_category_model():
    p = Product(sku="SKU1", name="Apple", unit_price=1.50, category="Produce")
    assert p.category == "Produce"
    
    # Default category
    p_default = Product(sku="SKU2", name="Bread", unit_price=2.00)
    assert p_default.category == "general"

    with pytest.raises(CartError):
        Product(sku="SKU3", name="Bad", unit_price=1.0, category="   ")


def test_cart_category_aggregates():
    cart = ShoppingCart()
    p1 = Product(sku="A1", name="Apple", unit_price=2.00, category="produce")
    p2 = Product(sku="A2", name="Banana", unit_price=1.00, category="Produce")
    p3 = Product(sku="B1", name="Shirt", unit_price=20.00, category="apparel")

    cart.add_item(p1, 3)  # $6.00
    cart.add_item(p2, 5)  # $5.00
    cart.add_item(p3, 2)  # $40.00

    assert cart.category_item_count("produce") == 8
    assert cart.category_subtotal("produce") == 11.00
    assert cart.category_item_count("Apparel") == 2
    assert cart.category_subtotal("apparel") == 40.00
    assert cart.category_item_count("electronics") == 0
    assert cart.category_subtotal("electronics") == 0.0


def test_apply_category_tiered_discount():
    cart = ShoppingCart()
    p1 = Product(sku="M1", name="Milk", unit_price=3.00, category="dairy")
    cart.add_item(p1, 10)  # subtotal $30.00

    # Rule: "dairy" gets 20% off if quantity >= 5
    rules = {"dairy": (5, 20.0)}
    discounted_sub = apply_category_tiered_discount(cart, rules)
    # 30.0 - 20% = 24.0
    assert discounted_sub == 24.00

    # Rule not met
    cart2 = ShoppingCart()
    cart2.add_item(p1, 3)  # subtotal $9.00
    assert apply_category_tiered_discount(cart2, rules) == 9.00


def test_calculate_total_with_tiers():
    cart = ShoppingCart()
    p1 = Product(sku="E1", name="Phone", unit_price=500.00, category="electronics")
    cart.add_item(p1, 2)  # $1000.00

    rules = {"electronics": (2, 10.0)}
    # 1000 with 10% off = 900.0, plus 8% tax (72.0) = 972.0
    total = calculate_total(cart, tax_rate=0.08, category_rules=rules)
    assert total == 972.00


def test_format_receipt_with_category_tiers():
    cart = ShoppingCart()
    p1 = Product(sku="B1", name="Book", unit_price=15.00, category="books")
    cart.add_item(p1, 4)  # $60.00

    rules = {"books": (3, 10.0)}
    receipt = format_receipt(cart, tax_rate=0.0, category_rules=rules)
    assert "Book (B1) x4" in receipt
    assert "Category Discount" in receipt
    assert "Total: $54.00" in receipt
