"""Shopping cart management operations."""

from typing import Dict, List, Optional

from src.models import CartError, CartItem, Product


class ShoppingCart:
    """In-memory shopping cart keyed by product SKU."""

    def __init__(self) -> None:
        """Initialize an empty shopping cart."""
        self._items: Dict[str, CartItem] = {}

    def add_item(self, product: Product, quantity: int = 1) -> CartItem:
        """Add a product to the cart or increment its quantity if already present."""
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise CartError("Quantity to add must be a positive integer.")
        if product.sku in self._items:
            existing = self._items[product.sku]
            if existing.product.unit_price != product.unit_price:
                raise CartError(
                    f"SKU '{product.sku}' already exists in cart with a different unit_price."
                )
            existing.quantity += quantity
            return existing
        item = CartItem(product=product, quantity=quantity)
        self._items[product.sku] = item
        return item

    def remove_item(self, sku: str, quantity: Optional[int] = None) -> None:
        """Remove a SKU entirely or decrement its quantity by the given amount."""
        if sku not in self._items:
            raise CartError(f"SKU '{sku}' is not in the cart.")
        if quantity is None:
            del self._items[sku]
            return
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise CartError("Quantity to remove must be a positive integer.")
        existing = self._items[sku]
        if quantity > existing.quantity:
            raise CartError(
                f"Cannot remove {quantity} units of '{sku}'; only {existing.quantity} in cart."
            )
        if quantity == existing.quantity:
            del self._items[sku]
        else:
            existing.quantity -= quantity

    def update_quantity(self, sku: str, quantity: int) -> None:
        """Set the exact quantity for an item, or remove it if quantity is zero."""
        if sku not in self._items:
            raise CartError(f"SKU '{sku}' is not in the cart.")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
            raise CartError("Updated quantity must be a non-negative integer.")
        if quantity == 0:
            del self._items[sku]
        else:
            self._items[sku].quantity = quantity

    def get_item(self, sku: str) -> Optional[CartItem]:
        """Return the CartItem for a SKU, or None if absent."""
        return self._items.get(sku)

    def items(self) -> List[CartItem]:
        """Return a list of all CartItem objects currently in the cart."""
        return list(self._items.values())

    def item_count(self) -> int:
        """Return the total number of individual units across all items."""
        return sum(item.quantity for item in self._items.values())

    def is_empty(self) -> bool:
        """Return True if the cart contains no items."""
        return len(self._items) == 0

    def subtotal(self) -> float:
        """Return the pre-tax, pre-discount sum of all line totals."""
        return round(sum(item.line_total for item in self._items.values()), 2)

    def clear(self) -> None:
        """Remove all items from the cart."""
        self._items.clear()
