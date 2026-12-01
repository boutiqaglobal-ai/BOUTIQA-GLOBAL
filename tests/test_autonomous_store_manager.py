"""Tests for the BOUTIQA GLOBAL store manager."""

import unittest

from autonomous_store_manager import (
    AutonomousStoreManager,
    CatalogItem,
    InventoryItem,
    OrderLine,
    OrderStatus,
    StoreOrder,
)


class StoreManagerTests(unittest.TestCase):
    def setUp(self):
        self.manager = AutonomousStoreManager()
        self.manager.add_catalog_item(CatalogItem("SKU-1", "Sample product", 25.0))
        self.manager.set_inventory(InventoryItem("SKU-1", 10, reorder_point=2))

    def test_order_with_stock_becomes_ready(self):
        order = StoreOrder("ORDER-1", [OrderLine("SKU-1", 2)])
        result = self.manager.create_order(order)
        self.assertEqual(result.status, OrderStatus.READY_FOR_FULFILLMENT)

    def test_order_without_stock_waits(self):
        order = StoreOrder("ORDER-2", [OrderLine("SKU-1", 20)])
        result = self.manager.create_order(order)
        self.assertEqual(result.status, OrderStatus.AWAITING_STOCK)
        self.assertIsNotNone(result.hold_reason)

    def test_reservation_reduces_sellable_quantity(self):
        order = StoreOrder("ORDER-3", [OrderLine("SKU-1", 3)])
        self.manager.create_order(order)
        self.manager.reserve_order_stock("ORDER-3")
        self.assertEqual(self.manager.inventory["SKU-1"].sellable_quantity, 7)

    def test_low_stock_report(self):
        self.manager.set_inventory(InventoryItem("SKU-1", 2, reorder_point=2))
        self.assertEqual(len(self.manager.low_stock_report()), 1)


if __name__ == "__main__":
    unittest.main()
