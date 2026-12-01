# BOUTIQA GLOBAL — Saudi Smart Communication Hub

## Implemented software
- Saudi mobile validation and normalization.
- Persistent local SQLite records for channel/purpose-specific marketing consent, message metadata and inbound-event deduplication.
- Marketing dispatch blocked unless channel-specific consent is recorded; opt-out revokes consent.
- Live sending disabled by default.
- Unifonic SMS REST adapter.
- Meta WhatsApp Cloud API template-message adapter.
- SMTP email adapter using TLS.
- Meta webhook signature verification helper.
- Phone-call automation and social DMs are intentionally not live-enabled.

## Provider setup
### SMS — Unifonic
Requires an Unifonic account, AppSid and an approved Saudi Sender ID. API endpoint:
https://el.cloud.unifonic.com/rest/SMS/messages
Confirm applicant eligibility and required documents with Unifonic before paying or applying. Do not assume a freelance-work document qualifies as private-company registration.

### WhatsApp — Meta Cloud API
Requires Meta business assets, registered phone number, access token, pinned Graph API version, approved message templates and a public HTTPS webhook endpoint. Webhook hosting/configuration is not included in this library.

### Email — SMTP
Requires SMTP credentials and a business-domain sender. Configure SPF, DKIM and DMARC with the domain administrator.

## Production checklist
1. Deploy an application behind HTTPS/TLS and implement authenticated API and webhook routes.
2. Store credentials in a managed secret store; never commit them.
3. Replace local SQLite with managed encrypted persistent storage.
4. Add RBAC, MFA, rate limits, retries/queues, delivery callbacks, dead-letter review, alerts, backups and restore tests.
5. Verify webhook signatures against raw request bodies and deduplicate event IDs.
6. Identify the sender clearly; provide simple, free opt-out and stop marketing without undue delay.
7. Obtain and retain verifiable, purpose- and channel-specific consent for direct marketing.
8. Review provider contracts, data processing, transfers, retention and Saudi regulatory eligibility.
9. Test only with provider-approved recipients.
10. Enable BOUTIQA_LIVE_MESSAGING=true only after all approvals and checks.

## Run tests
python -m unittest discover -s tests -p "test_saudi_communication_hub.py" -v

## Readiness statement
Core software and provider client adapters are prepared in this branch. It is not a deployed production service: provider credentials, approved Sender ID, Meta assets/templates, SMTP domain, public HTTPS webhook server, hosting, production database, monitoring and deployment are not configured. No live messages are sent by default.

## HTTP API foundation
The WSGI application in communication_api.py exposes GET /health, authenticated POST /v1/messages, and Meta webhook verification/notification routes at /webhooks/meta. It must run behind a production WSGI server and HTTPS reverse proxy. Set BOUTIQA_ADMIN_API_TOKEN, META_WEBHOOK_VERIFY_TOKEN and META_APP_SECRET in a secret manager. The webhook handler verifies Meta's X-Hub-Signature-256 header and records deduplicated entry IDs; connecting full inbound conversation processing and delivery-status handling remains a separate implementation task.
