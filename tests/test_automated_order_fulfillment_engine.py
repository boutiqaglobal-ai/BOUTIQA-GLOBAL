import unittest

from automated_order_fulfillment_engine import (
    AutomatedOrderFulfillmentEngine,
    FulfillmentOrder,
    FulfillmentStatus,
    SupplierOffer,
)


class FulfillmentEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = AutomatedOrderFulfillmentEngine()
        self.engine.create_order(FulfillmentOrder("BG-1001", "SKU-1", 2, "customer-1"))

    def test_selects_best_eligible_supplier(self):
        offers = [
            SupplierOffer("Unverified", "SKU-1", 2, 10, 2, 5, False),
            SupplierOffer("Fast", "SKU-1", 8, 10, 3, 4.8, True),
            SupplierOffer("Top rated", "SKU-1", 12, 10, 6, 5, True),
            SupplierOffer("Low stock", "SKU-1", 1, 1, 1, 5, True),
        ]
        selected = self.engine.choose_supplier("BG-1001", offers)
        self.assertEqual(selected.supplier_name, "Top rated")
        self.assertEqual(self.engine.orders["BG-1001"].status,
                         FulfillmentStatus.SUPPLIER_ASSIGNED)

    def test_no_eligible_offer_flags_exception(self):
        with self.assertRaises(ValueError):
            self.engine.choose_supplier(
                "BG-1001",
                [SupplierOffer("Supplier", "SKU-1", 4, 1, 5, 4, True)],
            )
        self.assertEqual(self.engine.orders["BG-1001"].status,
                         FulfillmentStatus.EXCEPTION)

    def test_tracks_shipment_and_customer_message_draft(self):
        self.engine.choose_supplier(
            "BG-1001", [SupplierOffer("Supplier", "SKU-1", 4, 5, 5, 4.5, True)]
        )
        self.engine.mark_awaiting_supplier_confirmation("BG-1001")
        self.engine.confirm_processing("BG-1001")
        self.engine.mark_shipped("BG-1001", "TRACK-123")
        draft = self.engine.prepare_customer_update("BG-1001")
        self.assertIn("TRACK-123", draft["message"])
        self.assertFalse(draft["sent"])

    def test_rejects_invalid_transition(self):
        with self.assertRaises(ValueError):
            self.engine.mark_delivered("BG-1001")

    def test_requires_tracking_number(self):
        self.engine.choose_supplier(
            "BG-1001", [SupplierOffer("Supplier", "SKU-1", 4, 5, 5, 4.5, True)]
        )
        self.engine.mark_awaiting_supplier_confirmation("BG-1001")
        self.engine.confirm_processing("BG-1001")
        with self.assertRaises(ValueError):
            self.engine.mark_shipped("BG-1001", "")


if __name__ == "__main__":
    unittest.main()
