"""Loading and querying the shop inventory."""

import json
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "items.json"


class Item:
    """One product in the shop."""

    def __init__(self, name, price, stock, category):
        self.name = name
        self.price = price
        self.stock = stock
        self.category = category

    def is_available(self):
        return self.stock > 0

    def describe(self):
        return f"{self.name} ({self.category}) - {self.price:.2f}"


def load_items(path=DATA_FILE):
    """Read the JSON file and return a list of Item objects."""
    with open(path) as handle:
        raw = json.load(handle)
    return [Item(**entry) for entry in raw]


def find_item(items, name):
    """Return the item with the given name, or None."""
    for item in items:
        if item.name == name:
            return item
    return None


def items_in_category(items, category):
    """Return every item that belongs to a category."""
    return [item for item in items if item.category == category]


def available_items(items):
    """Return only the items that are in stock."""
    return [item for item in items if item.is_available()]
