# BOUTIQA GLOBAL — Saudi Smart Communication Hub

## Launch scope

The first release is scoped to the Kingdom of Saudi Arabia only. The design is
provider-agnostic so additional countries and approved providers can be added
later through separate country configuration and adapter implementations.

## Planned channels

- WhatsApp Business through an approved provider integration.
- SMS through an appropriate Saudi provider.
- Email through an approved email service.
- Phone/call workflows through a telecom provider.
- Social messaging through each platform's permitted official APIs.

Listing a channel here is a roadmap item, not evidence that an account, API,
provider contract, or live integration already exists.

## Initial software boundary

The first code component, `saudi_communication_hub.py`, validates requests and
routes them through provider adapters. It does not contain provider credentials,
does not make network requests, and does not send messages by default.

Live dispatch requires all of the following:
1. A provider selected after due diligence and applicable regulatory checks.
2. An approved provider adapter and secure secret configuration.
3. Explicit deployment-level enablement.
4. Valid recipient and message-purpose checks.
5. A lawful basis and documented permission/consent where required.
6. Opt-out/suppression checks for marketing messages.
7. Logging that avoids unnecessary message content and personal data.

## Functional requirements

- Centralized conversation and inquiry references.
- Channel routing and provider abstraction.
- Separate service messages from marketing messages.
- Consent and opt-out status sourced from a controlled consent store.
- Human review for AI-generated outbound content during the initial release.
- Delivery status, retry policy, rate limiting, and audit events.
- Role-based access and retention/deletion controls for personal data.
- No automatic bulk marketing or unsolicited calling.

## Saudi-first, global-ready structure

Country-specific rules and providers must be isolated from the core hub. A future
country pack may define supported channels, phone formats, approved providers,
message templates, language, consent rules, and retention settings. A country
must not be enabled merely by changing its country code.

## Current status

Prototype foundation only. No live WhatsApp, SMS, email, phone, or social
integration is configured. No message is sent by default. Legal, privacy,
provider, and security reviews are required before production use.
