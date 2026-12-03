"""Pricing, discount, tax, and receipt calculation helpers."""

from src.cart import ShoppingCart
from src.models import CartError


def apply_discount(amount: float, discount_percent: float) -> float:
    """Apply a percentage discount (0-100) to an amount and return the discounted total."""
    if amount < 0:
        raise CartError("Amount cannot be negative.")
    if not (0 <= discount_percent <= 100):
        raise CartError("discount_percent must be between 0 and 100.")
    return round(amount * (1.0 - discount_percent / 100.0), 2)


def calculate_tax(amount: float, tax_rate: float) -> float:
    """Calculate rounded sales tax for an amount given a decimal tax rate (e.g. 0.08)."""
    if amount < 0:
        raise CartError("Amount cannot be negative.")
    if tax_rate < 0:
        raise CartError("tax_rate cannot be negative.")
    return round(amount * tax_rate, 2)


def calculate_total(
    cart: ShoppingCart,
    tax_rate: float = 0.0,
    discount_percent: float = 0.0,
) -> float:
    """Compute final cart total after applying percentage discount and then tax."""
    sub = cart.subtotal()
    discounted = apply_discount(sub, discount_percent)
    tax = calculate_tax(discounted, tax_rate)
    return round(discounted + tax, 2)


def format_receipt(
    cart: ShoppingCart,
    tax_rate: float = 0.0,
    discount_percent: float = 0.0,
) -> str:
    """Format a human-readable multiline receipt for the given cart."""
    lines = ["=== RECEIPT ==="]
    if cart.is_empty():
        lines.append("(empty cart)")
    else:
        for item in cart.items():
            lines.append(
                f"{item.product.name} ({item.product.sku}) x{item.quantity} @ "
                f"${item.product.unit_price:.2f} = ${item.line_total:.2f}"
            )
    sub = cart.subtotal()
    discounted = apply_discount(sub, discount_percent)
    tax = calculate_tax(discounted, tax_rate)
    total = round(discounted + tax, 2)
    lines.append(f"Subtotal: ${sub:.2f}")
    if discount_percent > 0:
        lines.append(f"Discount ({discount_percent:.1f}%): -${sub - discounted:.2f}")
    if tax_rate > 0:
        lines.append(f"Tax ({tax_rate * 100:.1f}%): ${tax:.2f}")
    lines.append(f"Total: ${total:.2f}")
    return "\n".join(lines)
