import pytest
from src.cart import ShoppingCart
from src.models import CartError, CartDiff, Product


def test_cart_diff_identical_carts():
    p1 = Product(sku="SKU1", name="Apple", unit_price=1.00)
    p2 = Product(sku="SKU2", name="Banana", unit_price=0.50)
    
    cart1 = ShoppingCart()
    cart1.add_item(p1, 2)
    cart1.add_item(p2, 3)
    
    cart2 = ShoppingCart()
    cart2.add_item(p1, 2)
    cart2.add_item(p2, 3)
    
    diff = cart1.compare_with(cart2)
    assert diff.added_skus == []
    assert diff.removed_skus == []
    assert sorted(diff.common_skus) == ["SKU1", "SKU2"]
    assert diff.quantity_changes == {}


def test_cart_diff_additions_and_removals():
    p1 = Product(sku="SKU1", name="Apple", unit_price=1.00)
    p2 = Product(sku="SKU2", name="Banana", unit_price=0.50)
    p3 = Product(sku="SKU3", name="Cherry", unit_price=2.00)
    
    base = ShoppingCart()
    base.add_item(p1, 2)
    base.add_item(p2, 1)
    
    target = ShoppingCart()
    target.add_item(p1, 2)  # common, same qty
    target.add_item(p3, 5)  # added
    # p2 is removed
    
    diff = base.compare_with(target)
    assert diff.added_skus == ["SKU3"]
    assert diff.removed_skus == ["SKU2"]
    assert diff.common_skus == ["SKU1"]
    assert diff.quantity_changes == {}


def test_cart_diff_quantity_changes():
    p1 = Product(sku="SKU1", name="Apple", unit_price=1.00)
    p2 = Product(sku="SKU2", name="Banana", unit_price=0.50)
    
    base = ShoppingCart()
    base.add_item(p1, 3)
    base.add_item(p2, 4)
    
    target = ShoppingCart()
    target.add_item(p1, 5)   # increased by 2
    target.add_item(p2, 1)   # decreased by 3
    
    diff = base.compare_with(target)
    assert diff.added_skus == []
    assert diff.removed_skus == []
    assert sorted(diff.common_skus) == ["SKU1", "SKU2"]
    assert diff.quantity_changes == {"SKU1": 2, "SKU2": -3}


def test_cart_diff_invalid_target_type():
    cart = ShoppingCart()
    with pytest.raises(CartError, match="Comparison target must be a ShoppingCart instance."):
        cart.compare_with("not-a-cart")


def test_cart_diff_model_validation():
    with pytest.raises(CartError):
        CartDiff(added_skus="not-a-list", removed_skus=[], common_skus=[], quantity_changes={})
