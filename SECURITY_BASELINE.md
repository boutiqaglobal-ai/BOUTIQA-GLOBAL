# BOUTIQA GLOBAL — Security Baseline

## Objective
Security is a continuous engineering requirement, not a claim that a system is "unhackable". Controls must be integrated, monitored, patched and independently tested.

## Standards
- OWASP ASVS 5.0.0 for application security verification.
- OWASP API Security Top 10 (2023) for API threat coverage.
- NIST SP 800-218 SSDF for secure development lifecycle practices.
- GitHub Actions secure-use guidance for CI supply-chain hardening.

## Required controls
1. Identity: MFA for administrators, passkeys where supported, least privilege, server-side role/tenant checks on every request, short-lived sessions and secure HttpOnly/SameSite cookies.
2. Passwords/secrets: managed identity provider where possible; never store plaintext passwords; secrets only in a secret manager/protected environment; rotate exposed credentials; never commit .env or keys.
3. Authorization: deny by default; enforce object-, property- and function-level authorization; never trust client-supplied role, price, owner, tenant or order status.
4. Input/output: schema validation, allowlists, parameterized queries, context-aware output encoding, upload size/type limits and malware scanning.
5. API abuse: gateway rate limits, quotas, request-size/time limits, bot protection for sensitive flows and idempotency for state-changing operations.
6. Webhooks/integrations: verify signatures over raw bytes, enforce timestamp windows, prevent replay with durable event IDs, allowlist destinations and block SSRF/private-network targets.
7. Browser: TLS everywhere, HSTS after HTTPS is confirmed, CSP, frame restrictions, MIME sniffing protection, strict CORS allowlist and CSRF protection for cookie-authenticated writes.
8. Data: minimize personal data, encrypt in transit/at rest with managed keys, redact logs, define retention/deletion and test backup restoration.
9. Operations: centralized audit logs, alerts, dependency patching, vulnerability disclosure, incident response runbooks and isolated staging/production.
10. Payments (final project phase): hosted PCI-compliant checkout; never store CVV or raw card data; verify signed payment webhooks and amount/currency/order server-side; enforce idempotency and reconciliation.

## Repository and CI controls
- Protect the default branch; require pull requests, review and passing checks.
- Enable secret scanning, push protection, Dependabot alerts and security updates where available.
- Run CodeQL/SAST, dependency scanning and periodic DAST against staging.
- Pin third-party GitHub Actions to verified full-length commit SHAs; grant workflows minimum permissions.
- Generate an SBOM and review dependency/license risk for releases.

## Current implementation
security_core.py contains development primitives for scrypt password hashing, cryptographically secure tokens, environment-only secret loading and timestamped HMAC webhook verification. It is not a complete login system, persistent rate limiter, WAF, KMS, or production security certification.

## Mandatory production release gate
- Threat model and data-flow review complete.
- ASVS requirements mapped and tested.
- Cross-user and cross-tenant authorization tests pass.
- SAST, dependency, secret, container and DAST scans have no unresolved critical/high findings (or formally accepted exceptions).
- Independent penetration test and remediation complete.
- MFA, monitoring, incident response, backups and restore tested.
- TLS, WAF/CDN, rate limits, production secrets and least-privilege cloud permissions configured.

Do not claim the store is secure merely because these files exist. Controls must be integrated into the actual application, deployed correctly and independently tested.
