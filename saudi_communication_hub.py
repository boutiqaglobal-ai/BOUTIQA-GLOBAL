"""Saudi-first communication orchestration for BOUTIQA GLOBAL.

This is an integration boundary, not a messaging provider. It prepares messages
and dispatches only when an explicitly enabled, configured provider adapter is
supplied. No credentials, provider SDKs, or live network calls belong here.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re
from typing import Protocol


class Channel(str, Enum):
    WHATSAPP = "whatsapp"
    SMS = "sms"
    EMAIL = "email"
    PHONE = "phone"
    SOCIAL = "social"


class MessagePurpose(str, Enum):
    SERVICE = "service"
    MARKETING = "marketing"


class CommunicationError(ValueError):
    """Raised when a communication request violates the launch policy."""


@dataclass(frozen=True)
class CommunicationRequest:
    channel: Channel
    recipient: str
    body: str
    purpose: MessagePurpose
    country_code: str = "SA"
    consent_recorded: bool = False


@dataclass(frozen=True)
class DispatchResult:
    status: str
    channel: str
    provider_message_id: str | None = None
    detail: str = ""


class ProviderAdapter(Protocol):
    """Provider-specific adapter implemented outside this core module."""

    def send(self, request: CommunicationRequest) -> str:
        """Send a validated request and return the provider message ID."""


_SAUDI_MOBILE = re.compile(r"^\\+9665[0-9]{8}$")
_EMAIL = re.compile(r"^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$")


class SaudiCommunicationHub:
    """Validate and route communication requests for the Saudi launch only."""

    def __init__(
        self,
        *,
        live_dispatch_enabled: bool = False,
        adapters: dict[Channel, ProviderAdapter] | None = None,
    ) -> None:
        self._live_dispatch_enabled = live_dispatch_enabled
        self._adapters = dict(adapters or {})

    @staticmethod
    def validate(request: CommunicationRequest) -> None:
        if request.country_code != "SA":
            raise CommunicationError(
                "The initial launch is Saudi Arabia only (country_code='SA')."
            )
        if not isinstance(request.channel, Channel):
            raise CommunicationError("Unsupported communication channel.")
        if not isinstance(request.purpose, MessagePurpose):
            raise CommunicationError("Unsupported message purpose.")
        if not request.recipient or not request.recipient.strip():
            raise CommunicationError("Recipient is required.")
        if not request.body or not request.body.strip():
            raise CommunicationError("Message body is required.")

        if request.channel in {
            Channel.WHATSAPP, Channel.SMS, Channel.PHONE
        } and not _SAUDI_MOBILE.fullmatch(request.recipient):
            raise CommunicationError(
                "Saudi mobile recipients must use +9665XXXXXXXX format."
            )
        if request.channel == Channel.EMAIL and not _EMAIL.fullmatch(
            request.recipient
        ):
            raise CommunicationError("A valid email recipient is required.")

        if request.purpose == MessagePurpose.MARKETING and not request.consent_recorded:
            raise CommunicationError(
                "Marketing communication requires a recorded consent/permission "
                "check before dispatch."
            )

    def dispatch(self, request: CommunicationRequest) -> DispatchResult:
        """Prepare by default; send only with explicit enablement and an adapter."""
        self.validate(request)

        if not self._live_dispatch_enabled:
            return DispatchResult(
                status="prepared",
                channel=request.channel.value,
                detail="Live sending is disabled; no message was sent.",
            )

        adapter = self._adapters.get(request.channel)
        if adapter is None:
            return DispatchResult(
                status="blocked",
                channel=request.channel.value,
                detail="No approved provider adapter is configured.",
            )

        provider_id = adapter.send(request)
        return DispatchResult(
            status="sent",
            channel=request.channel.value,
            provider_message_id=provider_id,
            detail="Accepted by the configured provider adapter.",
        )
