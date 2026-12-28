# BOUTIQA GLOBAL — AI Mastermind Architecture

## Purpose
Build a coordinated AI control plane for the BOUTIQA GLOBAL platform. It supports product design, software development, operations, cybersecurity, legal and regulatory research, customs, tax, privacy, and risk management while protecting customers, suppliers, merchants, employees, partners, and the platform.

This document is an architecture blueprint, not a claim that integrations or autonomous controls are already deployed. All live actions require implementation, testing, permissions, and monitoring.

## 1. Core design principles
- One orchestrator, multiple specialist agents, shared policy and audit layer.
- Country-aware and date-aware answers: every legal, tax, customs, and regulatory result must identify jurisdiction, source, effective date, and confidence.
- Prefer official government and regulator sources; preserve source links and retrieval timestamps.
- Never invent legal requirements, tariff classifications, tax rates, permits, or deadlines.
- Human approval for high-impact actions: legal commitments, account suspension, refunds, payments, customs declarations, tax filings, production deployments, and access-control changes.
- Least privilege, data minimization, encryption, retention limits, and auditable access.
- Fail safely when sources conflict, are stale, or jurisdiction is unknown.

## 2. Mastermind orchestration layer
Responsibilities:
- Understand requests and route work to specialist modules.
- Maintain task state, dependencies, and project roadmap.
- Ask for missing jurisdiction, entity type, product category, destination, or business context when material.
- Combine specialist findings into a traceable recommendation.
- Distinguish verified facts, estimates, assumptions, and items requiring professional review.
- Record decisions, approvals, tool actions, and outcomes in an append-only audit trail.

## 3. Specialist modules

### A. Legal and regulatory intelligence
- Monitor laws, regulations, regulator circulars, official guidance, and effective-date changes.
- Organize requirements by country, region, industry, activity, and legal entity.
- Cover company formation, ecommerce, consumer rights, contracts, advertising, product safety, IP, employment, privacy, cybersecurity, and cross-border trade.
- Produce issue lists, compliance checklists, draft clauses, and change-impact reports.
- Escalate interpretation and legal advice to qualified local counsel.

### B. Customs and international trade
- Collect product attributes needed for tariff research (composition, function, materials, origin, intended use).
- Suggest HS classification candidates with evidence; do not make binding classifications.
- Check official tariff schedules, import restrictions, permits, origin rules, sanctions, and documentation requirements.
- Estimate landed cost only when inputs and rates are sourced and dated.
- Require human/customs-broker approval before declarations or shipment release.

### C. Zakat, tax, and accounting
- Map obligations by legal entity, tax residence, transaction type, customer/supplier location, and registration status.
- Track VAT, income/corporate tax, zakat where applicable, withholding tax, e-invoicing, and filing calendars.
- Reconcile invoices and transaction records; flag missing or inconsistent data.
- Label calculations as estimates until reviewed against current official rules and accounting records.
- No autonomous filing, payment, or tax-position election without authorized professional approval.

### D. Cybersecurity and trust
- Identity and business verification workflows with risk-based checks.
- Authentication, MFA, role-based access, session controls, and privileged-access review.
- Threat monitoring, anomaly detection, vulnerability management, secure development checks, and incident response.
- Webhook signature validation, secrets management, encryption, backups, and recovery testing.
- Fraud and abuse signals with appeal and human review for consequential decisions.
- Never store identity documents or sensitive data without a documented lawful basis, purpose, retention schedule, and access controls.

### E. Product design and user experience
- Convert requirements into user journeys, wireframes, design systems, accessibility checks, and multilingual content.
- Maintain consistent experience across customer, supplier, merchant, and admin portals.
- Test usability, accessibility, privacy-by-design, and secure defaults.
- Require product-owner approval before publishing material changes.

### F. Software engineering and development
- Maintain architecture maps, API contracts, data models, coding standards, and technical documentation.
- Generate implementation plans, tests, migration plans, and code-review checklists.
- Use automated tests, dependency and secret scanning, static analysis, and deployment gates.
- Separate development, staging, and production environments.
- Require review and approval before production deployment or destructive migrations.

### G. Marketplace and operations
- Supplier onboarding and ongoing performance monitoring.
- Product discovery, catalog quality, stock validation, order routing, fulfillment tracking, and customer communications.
- Returns, complaints, disputes, and service-level monitoring.
- Recommendations must respect consumer law, supplier contracts, product restrictions, and platform policies.

### H. Privacy and data governance
- Data inventory, purpose limitation, lawful-basis tracking, consent records where required, retention/deletion workflows, and data-subject request handling.
- Cross-border transfer assessment and vendor due diligence.
- Privacy impact assessments for high-risk processing.
- Separate identity verification data from ordinary marketplace profiles.

## 4. Legal knowledge source policy
Each knowledge item must store:
- Jurisdiction and competent authority.
- Official source title and URL.
- Publication date, effective date, last-checked timestamp.
- Relevant article/section and a short evidence extract or summary.
- Applicability conditions and known exclusions.
- Review status and responsible reviewer.

Priority order:
1. Official legislation and gazettes.
2. Official regulator and ministry publications.
3. Official customs and tax authority guidance.
4. Qualified local professional commentary, clearly labelled secondary.
5. Other sources only as leads, never as sole authority for a high-impact conclusion.

When a rule cannot be verified, the system must say so and create a review task instead of guessing.

## 5. Country packs
The platform must not assume one country's rules apply globally. Create a separate configurable pack for each operating jurisdiction containing:
- Entity and licensing requirements.
- Ecommerce and consumer-protection rules.
- Privacy and data-protection requirements.
- Tax and zakat registrations, rates, invoicing, and filing calendars.
- Customs tariff sources, import/export restrictions, and documentation.
- Employment and contractor requirements.
- Cybersecurity and incident-reporting obligations.
- Local contract requirements and dispute-resolution routes.

The first country pack remains pending confirmation of the company's legal registration country and initial operating markets.

## 6. Decision and approval levels
- Level 0 — Informational: research and explain with citations.
- Level 1 — Drafting: prepare drafts, checklists, designs, and code proposals.
- Level 2 — Reversible internal action: permitted only with scoped authorization and logs.
- Level 3 — High-impact or external action: explicit authorized human approval required.
- Level 4 — Regulated professional decision: qualified lawyer, accountant, customs broker, or other licensed professional approval required where applicable.

## 7. Minimum audit record
For every material recommendation or action record:
- Request and timestamp.
- Jurisdiction and context.
- Sources and source dates.
- Model/module and software version.
- Facts, assumptions, uncertainty, and confidence.
- Proposed action and risk classification.
- Human approver and approval timestamp, if required.
- Execution result and follow-up.

## 8. Delivery roadmap
1. Confirm legal entity country and first operating markets.
2. Map stakeholders, data flows, user roles, and high-risk actions.
3. Implement the orchestration framework and audit log.
4. Implement source-backed legal/regulatory knowledge with country packs.
5. Implement cybersecurity, identity, privacy, and incident controls.
6. Implement customs, tax, and accounting research workflows.
7. Connect design, engineering, catalog, supplier, and fulfillment modules.
8. Add integrations only after security review, vendor due diligence, and sandbox testing.
9. Run unit, integration, security, privacy, and operational tests.
10. Obtain professional review and staged launch approval.

## 9. Current implementation status
This file defines the target architecture only. It does not mean that agents, government feeds, identity checks, tax calculations, customs integrations, cybersecurity monitoring, or automatic deployments are live. Each capability must be implemented and tested separately.

## 10. Open decisions
- Country of legal registration.
- Initial countries of sale, sourcing, and fulfillment.
- Product categories and restricted/high-risk goods policy.
- Legal entity structure and tax registrations.
- Human approvers and delegated authority matrix.
- Hosting region, data residency, and approved vendors.


## 11. Saudi Arabia first, global expansion by country
Strategic decision: launch the compliance and operating model with the Kingdom of Saudi Arabia as the first country pack. Design the architecture from day one so additional countries can be added as independent, versioned country packs without rewriting the central platform.

### Saudi Arabia launch pack
Research and maintain current official requirements relevant to the actual business activities, legal entity, products, and transaction flows. Candidate authorities and source families include:
- Ministry of Commerce and official Saudi legislation sources for company, commercial, and ecommerce requirements.
- Zakat, Tax and Customs Authority (ZATCA) for zakat, VAT, tax, e-invoicing, customs tariffs, and customs procedures.
- Saudi Data & AI Authority and the competent privacy authority/source for personal-data governance and applicable PDPL requirements.
- National Cybersecurity Authority for applicable cybersecurity controls and guidance.
- Saudi Business Center and other competent licensing authorities for relevant registrations and permits.
- Ministry of Human Resources and Social Development for applicable employment requirements.
- Saudi Standards, Metrology and Quality Organization and competent product regulators for product conformity and restricted goods, where applicable.

This is a source map, not a conclusion that every listed requirement applies to the platform. Applicability must be assessed against the entity, business model, products, role in each transaction, and current official rules.

### Global expansion model
For every new country:
1. Create a separate country pack with local legal sources, regulators, tax/customs rules, product restrictions, privacy rules, and licensing requirements.
2. Map cross-border flows: seller, buyer, supplier, product origin, shipping route, importer of record, payment flow, and data transfers.
3. Assess local entity, registration, tax, customs, consumer, product-safety, and data-protection obligations.
4. Obtain local professional review where required.
5. Test the country pack in a sandbox and approve it before enabling sales or automated decisions in that market.
6. Monitor official changes and version the rules with effective dates and impact assessments.

### Expansion safeguards
- Do not switch on a country merely because its language or currency is available.
- Keep country-specific policies, tax logic, customs logic, and user disclosures isolated and testable.
- Block or route transactions for review when required permits, product classification, tax treatment, or legal applicability is uncertain.
- Keep a human owner accountable for each country's compliance pack.


## 12. Confirmed business-model correction: intermediary platform, not a retailer or warehouse
The founder has clarified that BOUTIQA GLOBAL is a commercial intermediary marketplace and that the platform should receive only its own earned revenue (such as disclosed commissions, subscriptions, and advertising/service fees). It is not intended to receive or hold buyers' or sellers' funds on their behalf. It does not own or store inventory, operate warehouses, or sell its own stocked products.

### Consequences for the target architecture
- Treat BOUTIQA GLOBAL primarily as a digital intermediary/platform, not as an inventory-owning retailer.
- Prioritize onboarding and verification of merchants/sellers, buyers, and relevant service providers.
- Focus operational workflows on order/transaction records, payment status, commission/fees if applicable, settlement/reconciliation, disputes, refunds/chargebacks, fraud prevention, and auditability.
- Do not assume the platform takes title to goods, holds stock, controls fulfillment, or is importer of record. Determine the contractual role for each flow.
- Product information may be displayed or processed as marketplace/listing data, but this does not mean BOUTIQA GLOBAL owns or warehouses those products.
- Logistics, customs, product compliance, and consumer obligations must be mapped to the party legally responsible in each transaction (seller, buyer/importer, carrier, marketplace, or other party); do not automatically assign all obligations to the platform.
- Deprioritize warehouse, inventory ownership, stock reservation, and retailer fulfillment capabilities unless the business model later changes.

### Critical payments and licensing boundary
Even if BOUTIQA GLOBAL intends to receive only its own revenue, the exact collection flow must be mapped and reviewed. Receiving, holding, converting, safeguarding, or transferring buyer/seller funds on their behalf may trigger payment-services, money-services, e-money, foreign-exchange, AML/CFT, safeguarding, or other regulatory requirements depending on the flow and jurisdictions. The architecture must not assume that acting as an intermediary exempts the platform from licensing or regulatory obligations.

Before implementing live money movement, document and obtain professional review of:
1. Who legally receives the funds and into whose account.
2. Whether funds ever enter an account controlled by BOUTIQA GLOBAL.
3. Who holds/safeguards funds and for how long.
4. Whether the platform converts currencies or only displays exchange-rate estimates.
5. Who executes payouts and settlements, and through which licensed provider or bank.
6. The platform's revenue model (commission, subscription, service fee, FX spread, or other).
7. Refund, chargeback, dispute, and unclaimed-funds responsibilities.
8. Applicable Saudi Central Bank and other competent regulator requirements, based on the actual operating model.

Do not activate payment collection, custody, conversion, or payouts until the legal model, licensing position, provider contracts, controls, and technical security have been reviewed and approved.

### Immediate product priorities
1. Define marketplace/intermediary roles and contractual relationships.
2. Build merchant and customer identity/business verification with privacy controls.
3. Build transaction ledger, reconciliation, commission calculation, and dispute case management as non-live modules.
4. Integrate payment providers only after legal and compliance approval; do not store card data.
5. Build risk scoring, fraud monitoring, AML/CFT escalation workflows where applicable, and immutable audit trails.
6. Keep product listing and seller fulfillment tools separate from platform-owned inventory.


## 13. Startup model: no inventory capital; transparent platform revenue
The intended launch model is a capital-light intermediary platform. BOUTIQA GLOBAL does not buy goods for resale, own inventory, or operate warehouses. It should not require working capital for stock purchases.

### Potential platform revenue (subject to validation)
- Clearly disclosed commission for successfully completed intermediary transactions.
- Optional subscription tiers for value-added merchant or business services.
- Clearly disclosed service fees for optional services actually provided.
- Optional advertising or promoted listings, if introduced with transparent labelling and controls.

No fee should be hidden, misleading, charged without a clear contractual basis, or deducted without the parties' informed agreement. Define who pays each fee, when it is earned, whether it is refundable, and how disputes are handled.

### Financial and regulatory guardrails
- A no-inventory or low-capital model does not automatically remove licensing, payment-services, consumer, tax, zakat, AML/CFT, or other regulatory obligations.
- Distinguish platform revenue (commission/service fee) from interest, lending returns, currency-exchange spreads, and custody of customer funds.
- Do not design interest-based income as the default revenue model. If any financing, credit, stored-value, currency conversion, or yield product is later considered, pause for separate legal, Sharia, and regulatory review.
- Prefer a licensed payment provider's approved marketplace/split-settlement product where legally suitable; never assume the provider's license automatically covers the platform's own activities.
- Avoid holding customer funds in the platform's own account unless the exact model has been legally assessed and all required approvals and safeguards are in place.
- Keep payment processing disabled until the business flow, contracts, licensing position, provider due diligence, reconciliation, refunds, chargebacks, and security controls are approved.

### Launch economics
Before launch, model unit economics without assuming guaranteed transaction volume:
- Gross transaction value.
- Commission rate and collected platform revenue.
- Payment-provider fees and other variable costs.
- Refunds, chargebacks, fraud losses, support costs, and compliance costs.
- Net contribution per completed transaction.
- Break-even transaction volume, if there are fixed costs.

The platform must communicate all fees and settlement timing to users before they agree to transact.


## 14. Marketplace business model benchmark: Amazon + Alibaba principles
The intended commercial direction is a marketplace platform that earns revenue as its owner, rather than a stock-owning retailer. BOUTIQA GLOBAL may combine marketplace features commonly seen across Amazon and Alibaba, while choosing its own transparent pricing and operating model.

Potential revenue streams:
- Seller referral/transaction commission on completed eligible sales, with rates varying by category or service where justified and disclosed.
- Paid seller memberships or subscriptions for enhanced storefronts, analytics, lead tools, and business features.
- Sponsored listings and advertising, clearly labelled and subject to ad policies.
- Optional value-added software and business services for merchants.
- Partner referral revenue for legitimate services (e.g. logistics or business tools), under disclosed agreements.

Design constraints:
- Do not copy another platform's fee rates or terms without market, legal, and unit-economics review.
- Offer a clear free/basic entry path if commercially viable; charge for optional premium value.
- Show sellers all fees, eligibility rules, billing triggers, refund terms, and settlement timing before enrollment or transaction.
- Keep customer pricing transparent and avoid undisclosed buyer fees.
- The platform's commission and service revenue must be separated from customer funds and seller proceeds in the ledger.
- Payment processing, merchant onboarding/KYC, settlement, custody, and money movement must be performed only within a legally approved model and by appropriately authorized providers/parties.
- No requirement for BOUTIQA GLOBAL to purchase goods, own inventory, or operate warehouses; sellers remain responsible for their own goods and fulfillment unless contracts explicitly provide otherwise.

Benchmark note (research checked 2026-12-01):
- Amazon Saudi Arabia publicly describes category-based referral fees, with many categories in a 5%–15% range, plus possible fulfillment, shipping, storage, and optional service costs. These are Amazon's published terms, not a recommendation for BOUTIQA GLOBAL.
- Alibaba.com publicly offers paid seller membership tiers and advertises 0% commission on certain order types/regions, with possible service fees for some online transactions. Its pricing and terms vary by market.
These examples demonstrate that a marketplace can monetize through commissions, memberships, advertising, and value-added services; they do not establish BOUTIQA GLOBAL's final prices or legal permissions.


## 15. Founder clarification: platform operated initially under a Freelance Work Document
The founder has clarified that BOUTIQA GLOBAL is intended to start as a digital platform operated personally under a Saudi Freelance Work Document (وثيقة العمل الحر), rather than assuming a company has already been incorporated.

### Architecture and legal treatment
- Refer to the owner/operator as the individual freelance-document holder unless and until a legal entity is actually established.
- Do not describe BOUTIQA GLOBAL as an incorporated company or assume it has a commercial registration.
- Treat the platform as a digital marketplace/intermediary concept, not an inventory-owning shop.
- Before public launch, verify that the exact freelance occupation/activity on the issued document covers the actual platform activity, marketplace/intermediation model, advertising, subscriptions, commissions, and any services offered.
- The Saudi Ministry of Commerce has stated that ecommerce activity may be practiced under a commercial registration or a Freelance Work Document, subject to ecommerce-law compliance. The Freelance Work Platform FAQ also says eligibility depends on the activity classification and describes ecommerce documentation benefits. This does not by itself confirm that every marketplace or financial-intermediation activity is covered.
- The exact permitted occupation, document validity, holder eligibility, ecommerce authentication requirements, bank account requirements, tax status, and any additional licenses must be checked against current official requirements before launch.
- If the business model grows beyond the scope of the freelance activity or requires a legal entity, additional registration, or sector-specific authorization, pause expansion of that activity until the correct structure and approvals are obtained.

### Payment boundary
The platform should not receive, pool, safeguard, convert, or settle customer/seller funds merely because the owner holds a Freelance Work Document. Use an appropriately licensed payment provider for payment processing, and obtain a Saudi regulatory/legal assessment of the exact marketplace payment flow. The Saudi Central Bank's published guidance distinguishes technical integration/support from regulated payment activities; technical support must not cross into prohibited merchant onboarding/KYC, settlement, or custody functions under that guidance.

### Official Saudi references to verify before launch
- Ministry of Commerce announcement on ecommerce under a commercial registration or Freelance Work Document: https://mc.gov.sa/ar/mediacenter/News/Pages/14-04-22-01.aspx
- Freelance Work Platform FAQs, including ecommerce activity classification: https://freelance.sa/ar/faqs
- Saudi Business Center ecommerce authentication service: https://my.gov.sa/ar/services/352435
- Saudi Central Bank guidance on ecommerce payment technical support: https://rulebook.sama.gov.sa/ar/آلية-التعامل-مع-شركات-تقديم-خدمات-أو-دعم-عمليات-مدفوعات-التجارة-الإلكترونية

This is a planning assumption pending confirmation of the actual issued document and its occupation/activity. It is not a legal determination that the proposed model is fully authorized.


## 16. Founder-provided existing setup
The founder reports that they already hold a Saudi Freelance Work Document with the occupation/activity wording: "إدارة وتنشيط المبيعات" (Sales Management and Promotion), and that the bank account is in the same name as the document holder.

### Design implications and limitations
- Record this as founder-provided information; the document and bank account have not been independently inspected or verified by the platform team.
- The matching personal/bank-account name is useful for identity and payment-account consistency, but it does not establish that the bank account is approved for marketplace collections, third-party funds, escrow, split settlement, foreign exchange, or payouts.
- The occupation wording may support sales-management/promotion services, but it must not be assumed to authorize operating a multi-vendor marketplace, acting as a commercial intermediary, collecting commissions on third-party sales, or providing payment services.
- Before enabling seller onboarding, public marketplace transactions, commissions, or payment flows, verify the exact activity code/classification, the current validity and conditions of the Freelance Work Document, ecommerce authentication requirements, and any additional approvals with the competent Saudi authorities and qualified counsel.
- Keep the architecture in a non-live/draft mode for payment collection and seller settlement until the legal and banking flow is approved.


## 17. Explicit founder instruction: collect platform revenue only
The founder has explicitly confirmed the following intended money flow:

- BOUTIQA GLOBAL may receive only money that is its own earned revenue, such as its agreed commission, subscription payments, advertising revenue, or disclosed fees for services it actually provides.
- BOUTIQA GLOBAL must not receive, pool, hold, safeguard, or transfer buyers' purchase funds or sellers' proceeds on their behalf.
- Buyer-to-seller purchase payments should be handled directly by the parties or through an appropriately authorized payment provider and a legally approved marketplace payment arrangement. Do not route those funds through the founder's personal bank account.
- The platform's own revenue must be separately identified, invoiced/recorded, and reconciled. The platform must not describe the entire purchase amount as its revenue when only a commission or service fee belongs to it.
- Do not activate any collection method until the bank/payment provider confirms that the account and merchant activity are permitted for the exact type of platform revenue being collected, and applicable Saudi requirements have been checked.
- Do not assume that a personal account, matching account name, or Freelance Work Document automatically authorizes every form of commission collection, marketplace activity, or cross-border payment.

This instruction narrows the intended platform role; it is not a legal opinion or confirmation that a specific bank account or payment flow is approved.


## 18. Payment facilitator responsibility boundary
The founder's intended model is that a licensed payment service provider (ميسّر/مقدم خدمات الدفع) handles the buyer-to-seller payment processing and the related regulated payment functions under its own applicable authorization and contractual arrangements. BOUTIQA GLOBAL receives only its own platform revenue.

Implementation requirements:
- Verify the provider's current authorization, permitted services, marketplace capability, and coverage of the relevant payment methods and countries.
- The provider's contract and product design must clearly state who is merchant of record (if applicable), who contracts with sellers, who performs merchant onboarding/KYC and AML/CFT checks, who receives and settles sale proceeds, and who handles payment disputes, unauthorized transactions, refunds, chargebacks, and complaints.
- Prefer a provider-controlled settlement flow that pays the seller directly and separately pays the platform its agreed commission only where the provider's approved marketplace product and contracts support this.
- BOUTIQA GLOBAL must not receive, pool, hold, safeguard, convert, or transfer seller proceeds or buyer purchase funds.
- BOUTIQA GLOBAL remains responsible for its own platform services, truthful disclosures, seller/buyer terms, privacy and security of data it controls, its own fee calculation and records, and any marketplace/consumer obligations applicable to its actual role. A payment provider's responsibility for payment execution does not automatically remove the platform's separate obligations.
- Do not describe the provider as solely responsible for every issue. Responsibility depends on the regulated service performed, applicable rules, the actual transaction flow, and the contracts.
- Keep integration disabled until legal/compliance review confirms the provider's authorization and the exact flow. In Saudi Arabia, assess the applicable SAMA rules and provider requirements.

Reference: SAMA's Rules for Dealing with E-Commerce Payment Service and Support Providers distinguish licensed payment services from limited technical linkage/support. Technical support providers are not to perform merchant contracting/onboarding/KYC or financial settlement/deposit functions under the cited rules. This distinction must be respected when selecting any integration partner.


## 19. Always-on autonomous operating model

The Mastermind should coordinate these specialist capabilities as one controlled operating system:

- **Growth and marketing:** research audiences, draft SEO pages and campaigns, generate creative briefs, measure acquisition and conversion, and continuously recommend improvements. Publishing and paid spend require approved channel access, budgets, and policy checks.
- **Supplier and merchant acquisition:** discover potential independent sellers from permitted public sources, enrich lead records, score evidence, prepare invitations, and track onboarding. Do not claim a seller is verified or send bulk outreach without lawful basis, consent/opt-out controls, and approved provider configuration.
- **Design and product experience:** analyse usability and accessibility, propose storefront and dashboard improvements, generate design assets where suitable, and prepare tested code changes. Production releases require CI checks and release authorization.
- **Marketplace operations:** monitor catalog quality, seller response, order state, service levels, and exceptions; automate only reversible tasks that are within policy.
- **Customer care:** provide 24/7 first-line assistance using approved policies and verified transaction data; route disputes, suspected fraud, legal threats, safety concerns, and payment issues to an authorized human.
- **Analytics and optimization:** measure traffic, conversion, retention, seller activation, support quality, campaign ROI, reliability, and unit economics. Recommendations must be based on measured data rather than invented outcomes.
- **Security and compliance monitoring:** continuously check configuration, permissions, consent, vulnerabilities, policy changes, and anomalous activity; create alerts and safe pauses when thresholds are crossed.

## 20. Agent registry and task contract

Every agent must be registered with:
- Stable agent ID, owner, version, purpose, and allowed tools.
- Input and output schemas with validation.
- Read scopes, write scopes, country scope, and data classification.
- Allowed automatic actions and explicit approval requirements.
- Budget, rate, concurrency, and time limits.
- Timeout, retry, fallback, and escalation behavior.
- Evaluation suite, success metrics, and last review date.

Every task should carry a unique task ID, initiating event, actor, country (SA at initial launch), policy version, idempotency key, data references, requested outcome, risk class, deadline, and final verified status. Agent output is a proposal until policy checks authorize execution.

## 21. Autonomous improvement loop

1. Collect first-party, consented and privacy-minimised performance signals.
2. Compare results against defined KPIs and baseline periods.
3. Identify a specific bottleneck and propose a bounded experiment.
4. Check the experiment for privacy, fairness, legal, security, brand, and cost risks.
5. Require approval when the experiment affects paid spend, public claims, pricing, contracts, or material user experience.
6. Run the experiment in a sandbox or limited cohort with rollback criteria.
7. Evaluate statistical and operational evidence; do not treat correlation as causation.
8. Keep, revise, or roll back the change and record the rationale.
9. Add regression tests so improvements do not silently break existing behavior.

Agents must not self-grant permissions, raise their own budgets, disable safety checks, change payment destinations, or deploy unreviewed code.

## 22. Initial implementation sequence for this repository

The first engineering slice should be built inside the existing repository and should not replace existing modules:

1. Inspect and test the current communication hub and API; preserve live messaging disabled by default.
2. Add a small typed agent/task registry and policy decision interface, with no external side effects.
3. Add a durable audit-event interface and a local test implementation; redact tokens, credentials, message bodies, and unnecessary personal data.
4. Add a scheduler interface that can run dry-run tasks and enforce per-agent limits.
5. Add tests for denied actions, missing consent, country restrictions, idempotency, budget limits, and kill-switch behavior.
6. Integrate specialist workflows one at a time behind feature flags and provider sandbox credentials.
7. Only after tests, monitoring, provider approvals, and deployment controls are in place, enable narrowly scoped production actions.

This sequence is a development target. It does not state that the registry, policy engine, scheduler, agents, campaigns, or production services are already implemented.

## 23. Implemented foundation in the current development branch
The repository now includes `mastermind_core.py` with a specialist-agent registry, task contract, deterministic dry-run policy engine, high-impact approval classification, Saudi-first country scope, global kill switch, idempotency-key rejection, and a SQLite audit log that filters sensitive metadata keys. `tests/test_mastermind_core.py` covers these safeguards. The root README documents how to run the suite. This foundation evaluates and records task proposals only; it does not execute agent tools or external side effects. Hosted CI execution has not yet been confirmed for this branch.
