import pytest
from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import cart_to_dict


def test_cart_to_dict_empty():
    cart = ShoppingCart()
    data = cart_to_dict(cart)
    assert data == {
        "items": [],
        "item_count": 0,
        "subtotal": 0.0,
    }


def test_cart_to_dict_single_item():
    cart = ShoppingCart()
    p = Product(sku="SKU-001", name="Widget", unit_price=10.50)
    cart.add_item(p, 2)
    data = cart_to_dict(cart)

    assert data["item_count"] == 2
    assert data["subtotal"] == 21.00
    assert len(data["items"]) == 1
    item_dict = data["items"][0]
    assert item_dict == {
        "sku": "SKU-001",
        "name": "Widget",
        "unit_price": 10.50,
        "quantity": 2,
        "line_total": 21.00,
    }


def test_cart_to_dict_multiple_items():
    cart = ShoppingCart()
    p1 = Product(sku="A1", name="Apple", unit_price=1.25)
    p2 = Product(sku="B2", name="Banana", unit_price=0.75)
    cart.add_item(p1, 4)
    cart.add_item(p2, 10)

    data = cart_to_dict(cart)
    assert data["item_count"] == 14
    assert data["subtotal"] == 12.50
    assert len(data["items"]) == 2


def test_cart_to_dict_invalid_type():
    with pytest.raises(CartError):
        cart_to_dict("not a cart")  # type: ignore
