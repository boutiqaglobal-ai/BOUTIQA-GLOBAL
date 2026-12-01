"""
BOUTIQA GLOBAL
Global Supplier Connectors

A safe integration layer for supplier platforms that provide authorized APIs.
Each marketplace requires its own documented API credentials and adapter.
This module does not scrape websites or place orders.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Protocol
import os
import urllib.error
import urllib.parse
import urllib.request
import json


@dataclass
class SupplierListing:
    """A normalized supplier or product listing."""
    supplier_name: str
    source: str
    country: Optional[str] = None
    product_name: Optional[str] = None
    category: Optional[str] = None
    unit_price: Optional[float] = None
    currency: Optional[str] = None
    shipping_days: Optional[int] = None
    product_url: Optional[str] = None
    verified: bool = False
    raw_data: Dict[str, Any] = field(default_factory=dict)


class SupplierConnector(Protocol):
    """Contract every supplier-platform adapter must implement."""

    name: str

    def search(self, query: str, limit: int = 20) -> List[SupplierListing]:
        ...


class ConnectorError(RuntimeError):
    """Raised when a supplier connector cannot complete a request."""


class JsonApiClient:
    """Small standard-library JSON client for documented supplier APIs."""

    def __init__(
        self,
        base_url: str,
        token_env_var: Optional[str] = None,
        timeout: int = 20,
    ):
        self.base_url = base_url.rstrip("/") + "/"
        self.token_env_var = token_env_var
        self.timeout = timeout

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        url = urllib.parse.urljoin(self.base_url, path.lstrip("/"))
        if params:
            url += "?" + urllib.parse.urlencode(params)

        headers = {"Accept": "application/json"}
        if self.token_env_var:
            token = os.getenv(self.token_env_var)
            if not token:
                raise ConnectorError(
                    f"Missing API credential in environment variable: "
                    f"{self.token_env_var}"
                )
            headers["Authorization"] = f"Bearer {token}"

        request = urllib.request.Request(url, headers=headers, method="GET")

        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise ConnectorError(f"Supplier API request failed: {exc}") from exc


class BaseSupplierConnector:
    """Base class for marketplace-specific, documented API adapters."""

    name = "base"

    def __init__(self, client: JsonApiClient):
        self.client = client

    def search(self, query: str, limit: int = 20) -> List[SupplierListing]:
        raise NotImplementedError(
            "Implement this method using the marketplace's official API schema."
        )


class SupplierConnectorRegistry:
    """Register and query multiple supplier-platform adapters."""

    def __init__(self):
        self._connectors: Dict[str, SupplierConnector] = {}

    def register(self, connector: SupplierConnector) -> None:
        if not connector.name or connector.name == "base":
            raise ValueError("Connector must have a unique, meaningful name.")
        self._connectors[connector.name] = connector

    def available_sources(self) -> List[str]:
        return sorted(self._connectors.keys())

    def search_all(
        self, query: str, limit_per_source: int = 20
    ) -> List[SupplierListing]:
        results: List[SupplierListing] = []
        for name, connector in self._connectors.items():
            try:
                results.extend(connector.search(query, limit_per_source))
            except (ConnectorError, NotImplementedError) as exc:
                # Keep one unavailable source from stopping all other searches.
                print(f"[WARN] Source '{name}' skipped: {exc}")
        return results


def listings_to_dict(listings: Iterable[SupplierListing]) -> List[Dict[str, Any]]:
    """Convert normalized listings to JSON-serializable dictionaries."""
    return [
        {
            "supplier_name": item.supplier_name,
            "source": item.source,
            "country": item.country,
            "product_name": item.product_name,
            "category": item.category,
            "unit_price": item.unit_price,
            "currency": item.currency,
            "shipping_days": item.shipping_days,
            "product_url": item.product_url,
            "verified": item.verified,
            "raw_data": item.raw_data,
        }
        for item in listings
    ]


if __name__ == "__main__":
    registry = SupplierConnectorRegistry()
    print("BOUTIQA GLOBAL - Global Supplier Connectors")
    print("Connector framework initialized.")
    print("Configured API sources:", registry.available_sources())
    print(
        "No live supplier search is active until an official API adapter "
        "and credentials are configured."
    )
