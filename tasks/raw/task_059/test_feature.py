"""Tests for CSV receipt export feature."""

import pytest

from src.cart import ShoppingCart
from src.models import CartError, Product
from src.pricing import export_receipt_csv


def test_export_receipt_csv_empty() -> None:
    cart = ShoppingCart()
    csv_output = export_receipt_csv(cart)
    assert "sku,name,unit_price,quantity,line_total" in csv_output
    assert "SUBTOTAL" in csv_output
    assert "0.00" in csv_output


def test_export_receipt_csv_items() -> None:
    cart = ShoppingCart()
    p1 = Product(sku="SKU1", name="Apple", unit_price=1.50)
    p2 = Product(sku="SKU2", name="Banana", unit_price=0.75)
    cart.add_item(p1, quantity=4)
    cart.add_item(p2, quantity=2)

    csv_output = export_receipt_csv(cart, tax_rate=0.10, discount_percent=10.0)
    lines = csv_output.strip().split("\n")
    assert lines[0] == "sku,name,unit_price,quantity,line_total"
    assert "SKU1,Apple,1.50,4,6.00" in csv_output
    assert "SKU2,Banana,0.75,2,1.50" in csv_output
    assert "SUBTOTAL" in csv_output
    assert "TAX" in csv_output
    assert "TOTAL" in csv_output


def test_export_receipt_csv_invalid_tax_rate() -> None:
    cart = ShoppingCart()
    with pytest.raises(CartError):
        export_receipt_csv(cart, tax_rate=-0.05)


def test_export_receipt_csv_invalid_discount() -> None:
    cart = ShoppingCart()
    with pytest.raises(CartError):
        export_receipt_csv(cart, discount_percent=150.0)
