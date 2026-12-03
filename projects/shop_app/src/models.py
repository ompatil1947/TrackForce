"""Data models and exceptions for the shopping cart."""

from dataclasses import dataclass


class CartError(ValueError):
    """Raised when a cart operation or item attribute is invalid."""


@dataclass(frozen=True)
class Product:
    """Represents a purchasable product catalog entry."""

    sku: str
    name: str
    unit_price: float

    def __post_init__(self) -> None:
        if not self.sku or not self.sku.strip():
            raise CartError("Product SKU must be a non-empty string.")
        if not self.name or not self.name.strip():
            raise CartError("Product name must be a non-empty string.")
        if self.unit_price < 0:
            raise CartError("Product unit_price cannot be negative.")


@dataclass
class CartItem:
    """Represents a line item in a shopping cart with a positive quantity."""

    product: Product
    quantity: int = 1

    def __post_init__(self) -> None:
        if isinstance(self.quantity, bool) or not isinstance(self.quantity, int) or self.quantity <= 0:
            raise CartError("Quantity must be a positive integer.")

    @property
    def line_total(self) -> float:
        """Return the rounded subtotal for this line item."""
        return round(self.product.unit_price * self.quantity, 2)
