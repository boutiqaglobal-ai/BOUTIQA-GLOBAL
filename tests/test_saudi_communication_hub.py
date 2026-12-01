import unittest

from saudi_communication_hub import (
    Channel,
    CommunicationError,
    CommunicationRequest,
    MessagePurpose,
    SaudiCommunicationHub,
)


class FakeProvider:
    def __init__(self):
        self.sent = []

    def send(self, request):
        self.sent.append(request)
        return "provider-message-123"


class SaudiCommunicationHubTests(unittest.TestCase):
    def request(self, **overrides):
        values = {
            "channel": Channel.WHATSAPP,
            "recipient": "+966512345678",
            "body": "Your inquiry has been received.",
            "purpose": MessagePurpose.SERVICE,
            "country_code": "SA",
            "consent_recorded": False,
        }
        values.update(overrides)
        return CommunicationRequest(**values)

    def test_saudi_service_message_is_prepared_by_default(self):
        hub = SaudiCommunicationHub()
        result = hub.dispatch(self.request())
        self.assertEqual(result.status, "prepared")
        self.assertIn("no message was sent", result.detail)

    def test_non_saudi_country_is_rejected(self):
        with self.assertRaises(CommunicationError):
            SaudiCommunicationHub.validate(
                self.request(country_code="AE")
            )

    def test_marketing_requires_recorded_consent(self):
        with self.assertRaises(CommunicationError):
            SaudiCommunicationHub.validate(
                self.request(purpose=MessagePurpose.MARKETING)
            )

    def test_marketing_with_consent_can_be_prepared(self):
        result = SaudiCommunicationHub().dispatch(
            self.request(
                purpose=MessagePurpose.MARKETING,
                consent_recorded=True,
            )
        )
        self.assertEqual(result.status, "prepared")

    def test_invalid_saudi_mobile_is_rejected(self):
        with self.assertRaises(CommunicationError):
            SaudiCommunicationHub.validate(
                self.request(recipient="0551234567")
            )

    def test_live_dispatch_requires_adapter(self):
        hub = SaudiCommunicationHub(live_dispatch_enabled=True)
        result = hub.dispatch(self.request())
        self.assertEqual(result.status, "blocked")

    def test_live_dispatch_uses_configured_adapter(self):
        provider = FakeProvider()
        hub = SaudiCommunicationHub(
            live_dispatch_enabled=True,
            adapters={Channel.WHATSAPP: provider},
        )
        result = hub.dispatch(self.request())
        self.assertEqual(result.status, "sent")
        self.assertEqual(result.provider_message_id, "provider-message-123")
        self.assertEqual(len(provider.sent), 1)


if __name__ == "__main__":
    unittest.main()
