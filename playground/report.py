"""Text reports about the inventory."""

from inventory import available_items, items_in_category
from pricing import apply_tax


def stock_report(items):
    """Return one line per item with its stock level."""
    lines = []
    for item in items:
        status = "ok" if item.is_available() else "OUT OF STOCK"
        lines.append(f"{item.name:<12} {item.stock:>4}  {status}")
    return "\n".join(lines)


def price_list(items):
    """Return one line per available item with its price including tax."""
    lines = []
    for item in available_items(items):
        lines.append(f"{item.name:<12} {apply_tax(item.price):>8.2f}")
    return "\n".join(lines)


def category_summary(items, category):
    """Return how many items a category has and their total stock."""
    matching = items_in_category(items, category)
    total_stock = sum(item.stock for item in matching)
    return f"{category}: {len(matching)} items, {total_stock} in stock"
