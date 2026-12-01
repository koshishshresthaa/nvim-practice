"""Run from the playground folder:  python3 -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from pricing import apply_discount, apply_tax, line_total, order_total


class PricingTests(unittest.TestCase):
    def test_apply_tax(self):
        self.assertEqual(apply_tax(100), 113.0)

    def test_apply_discount(self):
        self.assertEqual(apply_discount(200, 25), 150.0)

    def test_apply_discount_rejects_bad_percent(self):
        with self.assertRaises(ValueError):
            apply_discount(100, 150)

    def test_line_total_without_bulk_discount(self):
        self.assertEqual(line_total(2.0, 5), 10.0)

    def test_line_total_with_bulk_discount(self):
        self.assertEqual(line_total(2.0, 10), 19.0)

    def test_order_total(self):
        self.assertEqual(order_total([(1.0, 1), (2.0, 2)]), 5.65)


if __name__ == "__main__":
    unittest.main()
