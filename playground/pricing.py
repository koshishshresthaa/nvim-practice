"""Price calculations for the practice shop."""

TAX_RATE = 0.13
BULK_THRESHOLD = 10
BULK_DISCOUNT = 0.05


def apply_tax(amount):
    """Return the amount with tax added."""
    return round(amount * (1 + TAX_RATE), 2)


def apply_discount(amount, percent):
    """Return the amount reduced by a percentage between 0 and 100."""
    if percent < 0 or percent > 100:
        raise ValueError("percent must be between 0 and 100")
    return round(amount * (1 - percent / 100), 2)


def line_total(unit_price, quantity):
    """Return the price for a quantity of one item, before tax."""
    total = unit_price * quantity
    if quantity >= BULK_THRESHOLD:
        total = total * (1 - BULK_DISCOUNT)
    return round(total, 2)


def order_total(lines):
    """Return the total with tax for a list of (unit_price, quantity)."""
    subtotal = 0
    for unit_price, quantity in lines:
        subtotal = subtotal + line_total(unit_price, quantity)
    return apply_tax(subtotal)
