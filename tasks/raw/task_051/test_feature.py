import pytest
from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import calculate_total


def test_product_max_quantity_validation():
    p = Product(sku="SKU1", name="Item", unit_price=10.0, max_quantity_per_cart=5)
    assert p.max_quantity_per_cart == 5

    with pytest.raises(CartError):
        Product(sku="SKU2", name="Item", unit_price=10.0, max_quantity_per_cart=0)

    with pytest.raises(CartError):
        Product(sku="SKU3", name="Item", unit_price=10.0, max_quantity_per_cart=-2)


def test_cart_max_units_limit_initialization():
    cart = ShoppingCart(max_units_limit=10)
    assert cart.max_units_limit == 10

    with pytest.raises(CartError):
        ShoppingCart(max_units_limit=0)


def test_product_cart_limit_enforcement():
    p = Product(sku="SKU1", name="Limited Item", unit_price=15.0, max_quantity_per_cart=3)
    cart = ShoppingCart()

    # Adding within limit works
    cart.add_item(p, quantity=2)
    assert cart.item_count() == 2

    # Adding more than limit raises CartError and leaves cart unchanged
    with pytest.raises(CartError):
        cart.add_item(p, quantity=2)
    assert cart.get_item("SKU1").quantity == 2

    # Updating to exceed limit raises CartError
    with pytest.raises(CartError):
        cart.update_quantity("SKU1", 4)
    assert cart.get_item("SKU1").quantity == 2


def test_cart_wide_units_limit_enforcement():
    p1 = Product(sku="A", name="A", unit_price=10.0)
    p2 = Product(sku="B", name="B", unit_price=20.0)
    cart = ShoppingCart(max_units_limit=5)

    cart.add_item(p1, quantity=3)
    assert cart.item_count() == 3

    # Adding p2 with 3 units exceeds cart limit (3 + 3 = 6 > 5)
    with pytest.raises(CartError):
        cart.add_item(p2, quantity=3)
    assert cart.item_count() == 3

    # Adding p2 with 2 units is allowed
    cart.add_item(p2, quantity=2)
    assert cart.item_count() == 5


def test_pricing_with_quota_limited_cart():
    p = Product(sku="L1", name="Limit1", unit_price=25.0, max_quantity_per_cart=4)
    cart = ShoppingCart(max_units_limit=10)
    cart.add_item(p, quantity=4)

    total = calculate_total(cart, tax_rate=0.10, discount_percent=10.0)
    # Subtotal = 100.0, Discounted = 90.0, Tax (10%) = 9.0, Total = 99.0
    assert total == 99.0
