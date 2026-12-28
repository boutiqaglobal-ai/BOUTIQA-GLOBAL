# BOUTIQA GLOBAL

BOUTIQA GLOBAL is being designed as an independent, global **multi-vendor marketplace and commercial intermediary platform**. It connects independent sellers with buyers; it is not a bank, lender, payment institution, retailer, or owner of the goods listed by sellers.

## Business Model

The platform is intended to generate revenue through:
- Transaction commissions for marketplace/intermediation services.
- Optional seller subscriptions and premium tools.
- Clearly disclosed advertising placements.
- Optional value-added services for sellers and buyers.

The platform does not plan to purchase goods for resale, own seller inventory, or operate warehouses.

## Operating Principles

- **Seller-owned goods:** Sellers remain responsible for their product listings, accuracy, availability, pricing, and fulfillment obligations, subject to the platform's terms and applicable law.
- **Marketplace role:** BOUTIQA GLOBAL provides discovery, listing, communication, marketplace workflows, and trust/safety tools.
- **No banking or lending:** The platform does not provide loans, deposits, interest-bearing products, or banking services.
- **Payments are a later phase:** Any future payment feature must be assessed separately and, where required, provided through appropriately licensed payment service providers. The platform must not hold, safeguard, or transfer customer or seller funds unless the required legal permissions are confirmed.
- **Human oversight:** Legal, regulatory, financial, security, and other high-impact decisions require appropriate human review.
- **Country-specific compliance:** Saudi Arabia is the intended starting market. Expansion into other countries requires a separate country compliance pack and review before launch.

## Project Goals

- Build a scalable multi-vendor marketplace foundation.
- Support independent sellers and buyers across markets.
- Develop product discovery, seller intelligence, listing quality, and marketplace trust capabilities.
- Organize country-specific legal, tax, customs, privacy, and consumer-protection requirements.
- Add automation only with clear permissions, auditability, and human approval where appropriate.

## Current Scope and Boundaries

This repository contains early local prototypes and architecture documents. The presence of a module does not mean it is production-ready or connected to live services.

Older modules whose names refer to a "store", platform-owned inventory, supplier purchasing, or automatic fulfillment must be treated as **legacy prototypes for review**. They must not be interpreted as authority for BOUTIQA GLOBAL to own stock or act as the seller. Any retained functionality should be redesigned as optional tools for independent marketplace sellers, with seller ownership and responsibility explicit.

No live payment processing, custody of funds, supplier purchasing, shipping booking, or external marketplace actions are enabled by this README.

## Founder and Launch Assumptions

The project is currently being developed by an independent founder using self-funding. The founder has described holding a Saudi freelance-work document with the activity title "إدارة وتنشيط المبيعات". The document's current validity, precise permitted scope, and coverage of marketplace/intermediation activities have not been independently verified. This description must not be treated as confirmation of regulatory authorization.

Before commercial launch, the founder must verify the permitted activity and any applicable e-commerce, brokerage/intermediation, consumer-protection, privacy, tax, and payment requirements with the relevant Saudi authorities and qualified advisers.

## Development

This repository is the central workspace for BOUTIQA GLOBAL architecture, prototypes, tests, and implementation planning.


## Saudi-First Communication Hub

The first implementation milestone is a Saudi Arabia-only communication hub
foundation. It is designed to route approved WhatsApp Business, SMS, email,
phone, and social-channel integrations through provider adapters, while keeping
country-specific settings separate for future expansion.

The initial implementation is in `saudi_communication_hub.py`. It validates
Saudi launch requests and defaults to preparation-only mode. No live messages
are sent, and no provider credentials or live integrations are configured.
See `SAUDI_COMMUNICATION_HUB.md` for scope, safeguards, and rollout
requirements. The associated tests are in
`tests/test_saudi_communication_hub.py`.

## Status

Architecture and prototype stage. Not a live marketplace and not production-ready.

---
© 2026 BOUTIQA GLOBAL

## Saudi Communication Hub

The Saudi-first communication core supports configurable Unifonic SMS, Meta WhatsApp Cloud API template messaging, and SMTP email adapters. It stores channel-specific marketing consent and message metadata, supports opt-out, and keeps live dispatch disabled by default. Phone calls and social DMs are not live-enabled. See SAUDI_COMMUNICATION_HUB.md and .env.example for setup and production prerequisites.

## AI Mastermind

The target architecture and phased implementation plan for the coordinated AI operating layer are documented in [AI_MASTERMIND_ARCHITECTURE.md](AI_MASTERMIND_ARCHITECTURE.md). It covers specialist agents for marketplace operations, supplier intelligence, marketing, design, customer support, analytics, security, and compliance, with permission boundaries, auditability, approval gates, and a Saudi-first rollout. This is an architecture plan; it does not imply that autonomous agents or production integrations are already deployed.

## AI Mastermind foundation (development branch)

The first executable coordination layer is in `mastermind_core.py`. It provides a registry for specialist agents, a deterministic allowlist policy engine, Saudi-first country scope, a global kill switch, idempotency protection, and a SQLite audit trail that filters sensitive metadata keys. Task evaluation is dry-run only and does not execute external side effects.

Run the test suite with:

```bash
python -m unittest discover -s tests -v
```

This is a development foundation, not a deployed autonomous service. Messaging, paid advertising, payment collection, seller verification, payouts, and production deployments remain disabled pending separate integrations, security testing, and required approvals.
