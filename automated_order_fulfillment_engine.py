"""
BOUTIQA GLOBAL
Automated Order & Fulfillment Engine

Local workflow orchestration only. It selects from supplied supplier offers and
tracks order/fulfillment events. It does not place supplier orders, book shipping,
send customer messages, or process payments.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class FulfillmentStatus(str, Enum):
    RECEIVED = "received"
    SUPPLIER_ASSIGNED = "supplier_assigned"
    AWAITING_SUPPLIER_CONFIRMATION = "awaiting_supplier_confirmation"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    EXCEPTION = "exception"
    CANCELLED = "cancelled"


@dataclass
class SupplierOffer:
    supplier_name: str
    sku: str
    unit_cost: float
    available_quantity: int
    estimated_shipping_days: int
    rating: float
    verified: bool
    currency: str = "USD"

    def __post_init__(self):
        if not self.supplier_name.strip() or not self.sku.strip():
            raise ValueError("Supplier name and SKU are required.")
        if self.unit_cost < 0 or self.available_quantity < 0:
            raise ValueError("Cost and available quantity cannot be negative.")
        if self.estimated_shipping_days < 0:
            raise ValueError("Shipping days cannot be negative.")
        if not 0 <= self.rating <= 5:
            raise ValueError("Supplier rating must be between 0 and 5.")


@dataclass
class FulfillmentOrder:
    order_id: str
    sku: str
    quantity: int
    customer_reference: Optional[str] = None
    status: FulfillmentStatus = FulfillmentStatus.RECEIVED
    supplier_name: Optional[str] = None
    tracking_number: Optional[str] = None
    exception_reason: Optional[str] = None

    def __post_init__(self):
        if not self.order_id.strip() or not self.sku.strip():
            raise ValueError("Order ID and SKU are required.")
        if self.quantity <= 0:
            raise ValueError("Order quantity must be greater than zero.")


@dataclass
class OrderEvent:
    order_id: str
    status: str
    message: str


class AutomatedOrderFulfillmentEngine:
    """Track order lifecycle and prepare, but do not execute, external actions."""

    _ALLOWED = {
        FulfillmentStatus.RECEIVED: {
            FulfillmentStatus.SUPPLIER_ASSIGNED, FulfillmentStatus.EXCEPTION,
            FulfillmentStatus.CANCELLED,
        },
        FulfillmentStatus.SUPPLIER_ASSIGNED: {
            FulfillmentStatus.AWAITING_SUPPLIER_CONFIRMATION,
            FulfillmentStatus.EXCEPTION, FulfillmentStatus.CANCELLED,
        },
        FulfillmentStatus.AWAITING_SUPPLIER_CONFIRMATION: {
            FulfillmentStatus.PROCESSING, FulfillmentStatus.EXCEPTION,
            FulfillmentStatus.CANCELLED,
        },
        FulfillmentStatus.PROCESSING: {
            FulfillmentStatus.SHIPPED, FulfillmentStatus.EXCEPTION,
            FulfillmentStatus.CANCELLED,
        },
        FulfillmentStatus.SHIPPED: {
            FulfillmentStatus.DELIVERED, FulfillmentStatus.EXCEPTION,
        },
        FulfillmentStatus.EXCEPTION: {
            FulfillmentStatus.PROCESSING, FulfillmentStatus.CANCELLED,
        },
        FulfillmentStatus.DELIVERED: set(),
        FulfillmentStatus.CANCELLED: set(),
    }

    def __init__(self):
        self.orders: Dict[str, FulfillmentOrder] = {}
        self.events: List[OrderEvent] = []
        self.notification_outbox: List[dict] = []

    def create_order(self, order: FulfillmentOrder) -> FulfillmentOrder:
        if order.order_id in self.orders:
            raise ValueError(f"Duplicate order ID: {order.order_id}")
        self.orders[order.order_id] = order
        self._record(order, "تم استلام الطلب وهو بانتظار اختيار المورد.")
        return order

    def choose_supplier(
        self, order_id: str, offers: List[SupplierOffer],
        require_verified: bool = True,
    ) -> SupplierOffer:
        order = self.orders[order_id]
        if order.status != FulfillmentStatus.RECEIVED:
            raise ValueError("Supplier can only be selected for a newly received order.")

        candidates = [
            offer for offer in offers
            if offer.sku == order.sku
            and offer.available_quantity >= order.quantity
            and (offer.verified or not require_verified)
        ]
        if not candidates:
            self._transition(order, FulfillmentStatus.EXCEPTION,
                             "لا يوجد مورد مؤهل ومتوفر لهذا المنتج.")
            order.exception_reason = "No eligible supplier offer."
            raise ValueError(order.exception_reason)

        # Prefer reliable suppliers, then faster delivery, then lower unit cost.
        selected = sorted(
            candidates,
            key=lambda x: (-x.rating, x.estimated_shipping_days, x.unit_cost,
                           x.supplier_name.lower()),
        )[0]
        order.supplier_name = selected.supplier_name
        self._transition(order, FulfillmentStatus.SUPPLIER_ASSIGNED,
                         f"تم اختيار المورد {selected.supplier_name}.")
        return selected

    def mark_awaiting_supplier_confirmation(self, order_id: str) -> FulfillmentOrder:
        return self._transition(
            self.orders[order_id],
            FulfillmentStatus.AWAITING_SUPPLIER_CONFIRMATION,
            "الطلب جاهز للإرسال للمورد بعد تفعيل الربط والموافقة.",
        )

    def confirm_processing(self, order_id: str) -> FulfillmentOrder:
        return self._transition(
            self.orders[order_id], FulfillmentStatus.PROCESSING,
            "أكد المورد بدء تجهيز الطلب.",
        )

    def mark_shipped(self, order_id: str, tracking_number: str) -> FulfillmentOrder:
        if not tracking_number.strip():
            raise ValueError("A tracking number is required.")
        order = self.orders[order_id]
        order.tracking_number = tracking_number
        return self._transition(order, FulfillmentStatus.SHIPPED,
                                "تم تسجيل شحن الطلب ورقم التتبع.")

    def mark_delivered(self, order_id: str) -> FulfillmentOrder:
        return self._transition(self.orders[order_id], FulfillmentStatus.DELIVERED,
                                "تم تسجيل تسليم الطلب.")

    def flag_exception(self, order_id: str, reason: str) -> FulfillmentOrder:
        if not reason.strip():
            raise ValueError("An exception reason is required.")
        order = self.orders[order_id]
        order.exception_reason = reason
        return self._transition(order, FulfillmentStatus.EXCEPTION,
                                f"تعثر الطلب: {reason}")

    def prepare_customer_update(self, order_id: str) -> dict:
        """Queue a message draft; no email/SMS/WhatsApp is sent."""
        order = self.orders[order_id]
        message = {
            "order_id": order.order_id,
            "customer_reference": order.customer_reference,
            "status": order.status.value,
            "tracking_number": order.tracking_number,
            "message": self._customer_message(order),
            "sent": False,
        }
        self.notification_outbox.append(message)
        return message

    @staticmethod
    def _customer_message(order: FulfillmentOrder) -> str:
        if order.status == FulfillmentStatus.SHIPPED:
            return f"تم شحن طلبك. رقم التتبع: {order.tracking_number}"
        if order.status == FulfillmentStatus.DELIVERED:
            return "تم تسليم طلبك بنجاح."
        if order.status == FulfillmentStatus.EXCEPTION:
            return "حدث تأخير في طلبك، ويجري التعامل مع المشكلة."
        return f"حالة طلبك الحالية: {order.status.value}"

    def _transition(self, order, new_status, message):
        if new_status not in self._ALLOWED[order.status]:
            raise ValueError(
                f"Invalid status transition: {order.status.value} -> {new_status.value}"
            )
        order.status = new_status
        self._record(order, message)
        return order

    def _record(self, order, message):
        self.events.append(OrderEvent(order.order_id, order.status.value, message))

    def export_snapshot(self) -> dict:
        return {
            "orders": {
                key: {
                    **asdict(value),
                    "status": value.status.value,
                }
                for key, value in self.orders.items()
            },
            "events": [asdict(event) for event in self.events],
            "notification_outbox": list(self.notification_outbox),
            "payments_enabled": False,
            "external_actions_enabled": False,
        }


if __name__ == "__main__":
    engine = AutomatedOrderFulfillmentEngine()
    print("BOUTIQA GLOBAL - Order & Fulfillment Engine")
    print("Local workflow initialized; no live supplier, shipping, messaging, or payment APIs.")
