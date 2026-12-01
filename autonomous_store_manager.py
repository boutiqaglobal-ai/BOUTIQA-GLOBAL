"""
BOUTIQA GLOBAL
Autonomous Store Manager

A local decision-support core for catalog, inventory, and order workflows.
It does not connect to payment, shipping, or marketplace services by itself.
External actions must be implemented through authorized APIs and protected
with explicit approval rules.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Dict, List, Optional
import json


class OrderStatus(str, Enum):
    RECEIVED = "received"
    AWAITING_STOCK = "awaiting_stock"
    READY_FOR_FULFILLMENT = "ready_for_fulfillment"
    ON_HOLD = "on_hold"
    CANCELLED = "cancelled"


@dataclass
class CatalogItem:
    sku: str
    name: str
    price: float
    currency: str = "USD"
    active: bool = True

    def __post_init__(self):
        if not self.sku.strip():
            raise ValueError("SKU cannot be empty.")
        if self.price < 0:
            raise ValueError("Price cannot be negative.")


@dataclass
class InventoryItem:
    sku: str
    available_quantity: int
    reserved_quantity: int = 0
    reorder_point: int = 0

    def __post_init__(self):
        if self.available_quantity < 0 or self.reserved_quantity < 0:
            raise ValueError("Inventory quantities cannot be negative.")
        if self.reorder_point < 0:
            raise ValueError("Reorder point cannot be negative.")

    @property
    def sellable_quantity(self) -> int:
        return max(0, self.available_quantity - self.reserved_quantity)


@dataclass
class OrderLine:
    sku: str
    quantity: int

    def __post_init__(self):
        if self.quantity <= 0:
            raise ValueError("Order quantity must be greater than zero.")


@dataclass
class StoreOrder:
    order_id: str
    lines: List[OrderLine]
    status: OrderStatus = OrderStatus.RECEIVED
    hold_reason: Optional[str] = None


class AutonomousStoreManager:
    """Manage basic store records and make safe operational decisions."""

    def __init__(self):
        self.catalog: Dict[str, CatalogItem] = {}
        self.inventory: Dict[str, InventoryItem] = {}
        self.orders: Dict[str, StoreOrder] = {}

    def add_catalog_item(self, item: CatalogItem) -> None:
        self.catalog[item.sku] = item

    def set_inventory(self, item: InventoryItem) -> None:
        self.inventory[item.sku] = item

    def create_order(self, order: StoreOrder) -> StoreOrder:
        if not order.order_id.strip():
            raise ValueError("Order ID cannot be empty.")
        if order.order_id in self.orders:
            raise ValueError(f"Order already exists: {order.order_id}")
        self.orders[order.order_id] = order
        return self.evaluate_order(order.order_id)

    def evaluate_order(self, order_id: str) -> StoreOrder:
        order = self.orders[order_id]
        if order.status in {OrderStatus.CANCELLED, OrderStatus.ON_HOLD}:
            return order

        missing: List[str] = []
        for line in order.lines:
            product = self.catalog.get(line.sku)
            stock = self.inventory.get(line.sku)

            if product is None or not product.active:
                missing.append(f"{line.sku}: product missing or inactive")
            elif stock is None or stock.sellable_quantity < line.quantity:
                missing.append(f"{line.sku}: insufficient or unknown stock")

        if missing:
            order.status = OrderStatus.AWAITING_STOCK
            order.hold_reason = "; ".join(missing)
        else:
            order.status = OrderStatus.READY_FOR_FULFILLMENT
            order.hold_reason = None

        return order

    def reserve_order_stock(self, order_id: str) -> StoreOrder:
        order = self.evaluate_order(order_id)
        if order.status != OrderStatus.READY_FOR_FULFILLMENT:
            raise ValueError("Order is not ready; stock cannot be reserved.")

        # Validate all lines before changing any inventory.
        for line in order.lines:
            stock = self.inventory[line.sku]
            if stock.sellable_quantity < line.quantity:
                raise ValueError(f"Insufficient stock for SKU: {line.sku}")

        for line in order.lines:
            self.inventory[line.sku].reserved_quantity += line.quantity

        return order

    def low_stock_report(self) -> List[dict]:
        report = []
        for stock in self.inventory.values():
            if stock.sellable_quantity <= stock.reorder_point:
                report.append({
                    "sku": stock.sku,
                    "sellable_quantity": stock.sellable_quantity,
                    "reorder_point": stock.reorder_point,
                    "reorder_recommended": True,
                })
        return sorted(report, key=lambda row: row["sku"])

    def export_snapshot(self, filename: str = "store_snapshot.json") -> None:
        snapshot = {
            "catalog": {sku: asdict(item) for sku, item in self.catalog.items()},
            "inventory": {sku: asdict(item) for sku, item in self.inventory.items()},
            "orders": {
                order_id: {
                    "order_id": order.order_id,
                    "lines": [asdict(line) for line in order.lines],
                    "status": order.status.value,
                    "hold_reason": order.hold_reason,
                }
                for order_id, order in self.orders.items()
            },
            "low_stock": self.low_stock_report(),
        }
        with open(filename, "w", encoding="utf-8") as output:
            json.dump(snapshot, output, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    manager = AutonomousStoreManager()
    print("BOUTIQA GLOBAL - Autonomous Store Manager")
    print("Store management core initialized.")
    print("No live orders, payments, or shipments are connected.")
