"""
BOUTIQA GLOBAL
Supplier Intelligence Engine
"""

from dataclasses import dataclass, asdict
from typing import List
import json


@dataclass
class Supplier:
    name: str
    country: str
    website: str
    categories: List[str]
    rating: float = 0.0
    shipping_days: int = 30
    verified: bool = False


class SupplierIntelligenceEngine:

    def __init__(self):
        self.suppliers = []

    def add_supplier(self, supplier):
        self.suppliers.append(supplier)

    def evaluate_supplier(self, supplier):
        score = 0

        score += min(supplier.rating, 5) * 12

        if supplier.verified:
            score += 25

        if supplier.shipping_days <= 7:
            score += 15
        elif supplier.shipping_days <= 15:
            score += 10

        return min(score, 100)

    def search_suppliers(self, category):
        results = [
            supplier for supplier in self.suppliers
            if category.lower() in
            [item.lower() for item in supplier.categories]
        ]

        return sorted(
            results,
            key=self.evaluate_supplier,
            reverse=True
        )

    def export_suppliers(self, filename="suppliers.json"):
        data = [asdict(s) for s in self.suppliers]

        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)


if __name__ == "__main__":

    engine = SupplierIntelligenceEngine()

    print("BOUTIQA GLOBAL")
    print("Supplier Intelligence Engine")
    print("Engine initialized successfully.")
