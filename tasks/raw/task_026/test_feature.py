import pytest
from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import compare_cart_snapshot


def test_cart_snapshot_and_restore_basic():
    cart = ShoppingCart()
    p1 = Product(sku="SKU-A", name="Apple", unit_price=1.50)
    p2 = Product(sku="SKU-B", name="Banana", unit_price=0.75)
    cart.add_item(p1, 3)
    cart.add_item(p2, 5)

    snapshot = cart.create_snapshot()
    assert snapshot == {"SKU-A": 3, "SKU-B": 5}

    # Modify cart
    cart.add_item(p1, 2)
    cart.remove_item("SKU-B", 5)
    assert cart.item_count() == 5

    # Restore snapshot
    cart.restore_snapshot(snapshot)
    assert cart.item_count() == 8
    assert cart.get_item("SKU-A").quantity == 3
    assert cart.get_item("SKU-B").quantity == 5


def test_cart_restore_empty_snapshot():
    cart = ShoppingCart()
    p1 = Product(sku="SKU-A", name="Apple", unit_price=1.50)
    cart.add_item(p1, 2)

    empty_snapshot = {}
    cart.restore_snapshot(empty_snapshot)
    assert cart.is_empty()


def test_cart_restore_invalid_snapshot():
    cart = ShoppingCart()
    with pytest.raises(CartError):
        cart.restore_snapshot({"SKU-A": -1})
    with pytest.raises(CartError):
        cart.restore_snapshot({"SKU-A": "three"})
    with pytest.raises(CartError):
        cart.restore_snapshot(None)  # type: ignore


def test_compare_cart_snapshot():
    cart = ShoppingCart()
    p1 = Product(sku="SKU-A", name="Apple", unit_price=1.50)
    p2 = Product(sku="SKU-B", name="Banana", unit_price=0.75)
    cart.add_item(p1, 3)
    cart.add_item(p2, 2)

    snapshot = {"SKU-A": 3, "SKU-B": 2}
    diff = compare_cart_snapshot(cart, snapshot)
    assert diff == {"SKU-A": 0, "SKU-B": 0}

    cart.add_item(p1, 2)
    diff2 = compare_cart_snapshot(cart, snapshot)
    assert diff2 == {"SKU-A": 2, "SKU-B": 0}


def test_compare_cart_snapshot_invalid():
    cart = ShoppingCart()
    with pytest.raises(CartError):
        compare_cart_snapshot(cart, "invalid")  # type: ignore
