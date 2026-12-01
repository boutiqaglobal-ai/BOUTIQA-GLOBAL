"""Tests for the BOUTIQA GLOBAL product discovery engine."""

import unittest

from product_discovery_engine import ProductCandidate, ProductDiscoveryEngine


class ProductDiscoveryEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = ProductDiscoveryEngine(minimum_margin=0.20)

    def make_product(self, **overrides):
        values = {
            "product_name": "Sample item",
            "category": "Accessories",
            "supplier_name": "Verified supplier",
            "source": "test-fixture",
            "unit_cost": 20.0,
            "shipping_cost": 5.0,
            "estimated_shipping_days": 7,
            "suggested_selling_price": 50.0,
            "marketplace_fee_rate": 0.05,
            "expected_return_rate": 0.02,
            "supplier_rating": 4.5,
            "supplier_verified": True,
            "in_stock": True,
        }
        values.update(overrides)
        return ProductCandidate(**values)

    def test_eligible_product_is_accepted(self):
        result = self.engine.evaluate(self.make_product())
        self.assertTrue(result.eligible)
        self.assertGreaterEqual(result.estimated_margin, 0.20)

    def test_unknown_stock_is_not_eligible(self):
        result = self.engine.evaluate(self.make_product(in_stock=None))
        self.assertFalse(result.eligible)
        self.assertIn("Stock status is unknown.", result.reasons)

    def test_low_margin_product_is_not_eligible(self):
        result = self.engine.evaluate(
            self.make_product(suggested_selling_price=27.0)
        )
        self.assertFalse(result.eligible)
        self.assertIn(
            "Estimated margin is below the configured minimum.",
            result.reasons,
        )

    def test_discover_ranks_eligible_products_first(self):
        good = self.make_product(product_name="Good item")
        poor = self.make_product(
            product_name="Poor item",
            supplier_verified=False,
            suggested_selling_price=27.0,
        )
        results = self.engine.discover([poor, good])
        self.assertEqual(results[0].product_name, "Good item")
        self.assertTrue(results[0].eligible)
        self.assertFalse(results[1].eligible)


if __name__ == "__main__":
    unittest.main()
