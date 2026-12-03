import pytest
from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import format_receipt


def test_shopping_cart_max_items_init_validation():
    with pytest.raises(CartError):
        ShoppingCart(max_items=0)
    with pytest.raises(CartError):
        ShoppingCart(max_items=-5)
    with pytest.raises(CartError):
        ShoppingCart(max_items="10")  # type: ignore

    cart = ShoppingCart(max_items=5)
    assert cart.get_max_items() == 5

    cart.set_max_items(None)
    assert cart.get_max_items() is None

    with pytest.raises(CartError):
        cart.set_max_items(0)


def test_add_item_exceeds_max_items():
    product1 = Product(sku="A1", name="Widget", unit_price=10.0)
    cart = ShoppingCart(max_items=3)

    cart.add_item(product1, 2)
    assert cart.item_count() == 2

    with pytest.raises(CartError):
        cart.add_item(product1, 2)  # Would be 4 units total, max is 3

    assert cart.item_count() == 2


def test_update_quantity_exceeds_max_items():
    product1 = Product(sku="A1", name="Widget", unit_price=10.0)
    cart = ShoppingCart(max_items=5)

    item = cart.add_item(product1, 2)
    assert cart.item_count() == 2

    with pytest.raises(CartError):
        cart.update_quantity("A1", 6)  # Exceeds max_items of 5

    assert cart.item_count() == 2

    cart.update_quantity("A1", 5)
    assert cart.item_count() == 5


def test_cart_item_limit_edge_cases():
    product1 = Product(sku="A1", name="Widget", unit_price=10.0)
    cart = ShoppingCart(max_items=2)

    cart.add_item(product1, 2)
    assert cart.item_count() == 2

    # Increment by 0 or invalid quantity caught by existing validation
    with pytest.raises(CartError):
        cart.add_item(product1, 0)


def test_format_receipt_with_max_items():
    product1 = Product(sku="A1", name="Widget", unit_price=10.0)
    cart = ShoppingCart(max_items=10)
    cart.add_item(product1, 3)

    receipt = format_receipt(cart)
    assert "Item Limit: 3/10 units" in receipt
