"""
BOUTIQA GLOBAL
Product Discovery Engine

Ranks product candidates received from authorized supplier connectors.
This module does not scrape marketplaces, invent live listings, or place orders.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, Iterable, List, Optional
import json


@dataclass
class ProductCandidate:
    product_name: str
    category: str
    supplier_name: str
    source: str
    unit_cost: float
    currency: str = "USD"
    shipping_cost: float = 0.0
    estimated_shipping_days: Optional[int] = None
    suggested_selling_price: Optional[float] = None
    marketplace_fee_rate: float = 0.0
    expected_return_rate: float = 0.0
    supplier_rating: float = 0.0
    supplier_verified: bool = False
    in_stock: Optional[bool] = None
    product_url: Optional[str] = None
    notes: List[str] = field(default_factory=list)


@dataclass
class ProductEvaluation:
    product_name: str
    supplier_name: str
    source: str
    eligible: bool
    score: float
    landed_cost: float
    estimated_profit: Optional[float]
    estimated_margin: Optional[float]
    reasons: List[str]
    product_url: Optional[str] = None


class ProductDiscoveryEngine:
    """Validate, evaluate, rank, and export candidate products."""

    def __init__(
        self,
        minimum_margin: float = 0.20,
        maximum_shipping_days: int = 30,
        minimum_supplier_rating: float = 3.0,
    ):
        if not 0 <= minimum_margin < 1:
            raise ValueError("minimum_margin must be between 0 and 1.")
        self.minimum_margin = minimum_margin
        self.maximum_shipping_days = maximum_shipping_days
        self.minimum_supplier_rating = minimum_supplier_rating

    @staticmethod
    def _validate(product: ProductCandidate) -> List[str]:
        errors: List[str] = []
        if not product.product_name.strip():
            errors.append("Missing product name.")
        if not product.category.strip():
            errors.append("Missing product category.")
        if not product.supplier_name.strip():
            errors.append("Missing supplier name.")
        if product.unit_cost < 0 or product.shipping_cost < 0:
            errors.append("Costs cannot be negative.")
        if product.suggested_selling_price is not None and product.suggested_selling_price <= 0:
            errors.append("Suggested selling price must be greater than zero.")
        if not 0 <= product.marketplace_fee_rate < 1:
            errors.append("Marketplace fee rate must be between 0 and 1.")
        if not 0 <= product.expected_return_rate < 1:
            errors.append("Expected return rate must be between 0 and 1.")
        if not 0 <= product.supplier_rating <= 5:
            errors.append("Supplier rating must be between 0 and 5.")
        return errors

    def evaluate(self, product: ProductCandidate) -> ProductEvaluation:
        reasons = self._validate(product)
        landed_cost = product.unit_cost + product.shipping_cost

        if product.in_stock is False:
            reasons.append("Product is out of stock.")
        if product.in_stock is None:
            reasons.append("Stock status is unknown.")
        if not product.supplier_verified:
            reasons.append("Supplier is not verified.")
        if product.supplier_rating < self.minimum_supplier_rating:
            reasons.append("Supplier rating is below the configured minimum.")
        if (
            product.estimated_shipping_days is not None
            and product.estimated_shipping_days > self.maximum_shipping_days
        ):
            reasons.append("Estimated shipping time exceeds the configured maximum.")
        if product.estimated_shipping_days is None:
            reasons.append("Shipping time is unknown.")

        profit: Optional[float] = None
        margin: Optional[float] = None

        if product.suggested_selling_price is not None and product.suggested_selling_price > 0:
            price = product.suggested_selling_price
            fees = price * product.marketplace_fee_rate
            expected_return_cost = price * product.expected_return_rate
            profit = price - landed_cost - fees - expected_return_cost
            margin = profit / price
            if margin < self.minimum_margin:
                reasons.append("Estimated margin is below the configured minimum.")
        else:
            reasons.append("Selling price is not available.")

        hard_failures = [
            reason for reason in reasons
            if reason in self._validate(product)
            or reason in {
                "Product is out of stock.",
                "Stock status is unknown.",
                "Shipping time is unknown.",
                "Supplier is not verified.",
                "Supplier rating is below the configured minimum.",
                "Estimated shipping time exceeds the configured maximum.",
            }
        ]
        eligible = not hard_failures and margin is not None and margin >= self.minimum_margin

        score = 0.0
        if product.supplier_verified:
            score += 25
        score += (product.supplier_rating / 5) * 20
        if product.in_stock is True:
            score += 15
        if product.estimated_shipping_days is not None:
            speed = max(0, self.maximum_shipping_days - product.estimated_shipping_days)
            score += 15 * speed / max(1, self.maximum_shipping_days)
        if margin is not None:
            score += max(0, min(25, margin * 50))
        score = round(min(score, 100), 2)

        return ProductEvaluation(
            product_name=product.product_name,
            supplier_name=product.supplier_name,
            source=product.source,
            eligible=eligible,
            score=score,
            landed_cost=round(landed_cost, 2),
            estimated_profit=round(profit, 2) if profit is not None else None,
            estimated_margin=round(margin, 4) if margin is not None else None,
            reasons=reasons,
            product_url=product.product_url,
        )

    def discover(self, products: Iterable[ProductCandidate]) -> List[ProductEvaluation]:
        evaluations = [self.evaluate(product) for product in products]
        return sorted(
            evaluations,
            key=lambda item: (item.eligible, item.score),
            reverse=True,
        )

    @staticmethod
    def export_results(
        evaluations: Iterable[ProductEvaluation],
        filename: str = "product_discovery_results.json",
    ) -> None:
        payload = [asdict(item) for item in evaluations]
        with open(filename, "w", encoding="utf-8") as output:
            json.dump(payload, output, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    engine = ProductDiscoveryEngine()
    print("BOUTIQA GLOBAL - Product Discovery Engine")
    print("Engine initialized successfully.")
    print("Waiting for product candidates from configured supplier APIs.")
