# NoblePort Systems — Operations and Investment Infrastructure

NoblePort Systems connects construction operations, property intelligence,
customer workflows and governed real-estate infrastructure. This repository
contains application code, dashboards, integration scaffolding and architecture
proposals. The repository name, `nobleport.etf`, does not establish a registered
fund, exchange listing or live investment offering.

The physical asset and its legal and operating records are the source of truth.
A token, identifier or dashboard does not replace a deed, LLC agreement,
contract, permit or verified source document. See the
[canonical positioning](skills/nano-ecosystem/POSITIONING-v1.md).

## Readiness and scope

| Area | What this repository establishes | What still needs evidence |
| --- | --- | --- |
| Operations dashboard | Next.js pages, API routes and deterministic dashboard fixtures | Verified source-data connections and deployment-specific behavior |
| Construction workflows | Backend agents, models and routes for leads, estimates, projects and jobs | Authorized integrations, field verification and operational acceptance |
| Stephanie.ai | Orchestration interfaces, routing/configuration artifacts and governance code | A configured provider is not evidence of a working connection or autonomous authority |
| Identity | ENS/DID resolver code and SSI visualization components | Passkey authentication, trusted credential issuance/presentation, tenant authorization and recovery acceptance |
| Tokens, wallets and investment infrastructure | Research, contracts, interface code and proposed integration designs | Deployment, custody, legal/compliance approvals, verified asset rights and transaction-specific authorization |
| ETF wrapper and investor services | Proposed architecture | Registration, listing, service-provider appointments, offering documents and operating evidence |

Status labels in code are declarations with a defined scope. A `LIVE` label,
passing local test or deployment narrative is not independent evidence that an
external service or investment product is operating. Dashboard fixtures are not
holdings, customer records or realized performance.

Relevant implementation references:

- [Operational truth matrix](backend/config/operational_truth.py)
- [Frontend feature declarations](src/lib/stephanieAI.ts)
- [Dashboard fixtures](src/lib/dashboard/mock.ts)
- [Verification framework](docs/verification/verification-framework.md)
- [Smart-contract registry and evidence boundaries](docs/tokenization/smart-contract-registry.md)

## Operating architecture

```text
Stephanie.ai — intake, planning and orchestration
    ├── GCagent.ai — construction workflow support
    ├── PermitStream — permit intelligence and review
    ├── Customer and project workflows
    ├── Evidence, governance and human approval
    └── Financial and investment interfaces — restricted by authoritative controls
```

The [master operating-system registry](docs/np-os/master-operating-system.md)
describes the operating layers. The
[Stephanie.ai governance architecture](docs/governance/stephanie-ai-architecture-v2.md)
describes classification, escalation and audit behavior. Read those documents
alongside their code and acceptance evidence; descriptions alone do not prove a
production deployment.

Draft customer communications require review before sending. Engineering,
permitting, contracts, legal decisions and financial actions require the
applicable named human authority and supporting evidence. Identity credentials
or AI output do not independently grant that authority. This README does not
authorize payment triggers, token sales, trading, escrow releases or external
workflow activation.

## Repository map

| Path | Purpose |
| --- | --- |
| [`src/app`](src/app) | Next.js application pages and dashboard API routes |
| [`src/components`](src/components) | Dashboard, wallet, identity and orchestration UI components |
| [`src/lib`](src/lib) | Integration interfaces, fixtures, resolver and operating-system definitions |
| [`backend`](backend) | Python agents, application routes, governance and verification code |
| [`contracts`](contracts) | Smart-contract implementations and research artifacts; deployment must be verified separately |
| [`docs`](docs) | Architecture, operating procedures, security and verification references |
| [`skills`](skills) | Domain workflows and positioning guidance |
| [`mcp.config.json`](mcp.config.json) | Proposed provider/module configuration; not a connection inventory verified at runtime |

NobleHub working-copy packages shared separately are not automatically part of
this checkout or deployed by it. Their test results and local approval records
must not be presented as evidence that this repository's production services are
connected or authenticated.

## Local frontend development

From a clone of this repository, with Node.js and npm installed:

```bash
git clone https://github.com/GCagent/nobleport.etf.git
cd nobleport.etf
npm ci
cp .env.example .env.local
npm run dev
```

Open `http://localhost:3000`. Review the environment template and configure only
the features being exercised, using non-production configuration. The frontend
and Python backend have separate runtime/configuration needs; starting the
frontend does not start or verify backend services or provider integrations.

The scripts actually defined in [package.json](package.json) are:

| Command | Purpose |
| --- | --- |
| `npm run dev` | Start the Next.js development server |
| `npm run build` | Build the Next.js application |
| `npm start` | Start a previously built Next.js application |
| `npm run lint` | Run the configured frontend lint checks |
| `npm run type-check` | Run TypeScript checks |
| `npm run ipfs:self-test` | Run the IPFS upload script's self-test mode |

There is no `ap-portal` npm script. This repository does not provide verified
broker purchase instructions, a live NBPT ticker or an authorized-participant
onboarding flow through the commands above. IPFS upload is a separate publishing
action; running the app does not authorize uploading private documents.

Keep provider secrets and wallet private keys out of source control and browser
bundles. Variables prefixed `NEXT_PUBLIC_` are public client configuration, not a
place for secrets. Follow the
[secrets-management policy](docs/security/secrets-management-policy.md) for
backend and production environments.

## SSI architecture direction

**Status: PROPOSED — controlled pilot scope only.** The August 12, 2026 baseline
and November 4 executive alignment update define a narrow contractor-onboarding
and AI-agent authentication pilot. Pilot dates and KPIs are targets, not
measured results; production remains gated on acceptance evidence.

The proposed design separates proofing, authentication, credential issuance,
presentation verification, authorization and audit:

- **Trust namespace:** `nobleport.eth`, intended as a discoverable anchor for
  issuer metadata and governance references; operational resolution and recovery
  must be verified.
- **Human authentication:** WebAuthn/passkeys, with assurance-tier enrollment and
  recovery requirements. Login does not prove a contractor's qualifications.
- **Credentials:** W3C Verifiable Credentials Data Model 2.0, with selected
  OpenID4VCI/OpenID4VP profiles, issuer trust, expiry, status and consent checks.
- **Privacy:** minimal claims, purpose-bound disclosure and private source records
  kept off public chains. Selective disclosure and zero-knowledge predicates
  require their own reviewed formats and proof systems.
- **PQC migration:** proposed parallel classical and ML-DSA verification for
  selected artifacts. No deployed ML-DSA, browser support, encryption or
  zero-knowledge capability is inferred from the design.
- **Agent authority:** distinct identities, accountable principals, approved build
  provenance, scoped delegation, expiry, replay protection and revocation.

The existing [ENS resolver](src/lib/ensDidResolver.ts) and
[SSI UI](src/components/NoblePortSSIArchitecture.tsx) include legacy `did:ens`
examples. They are not a complete credential or passkey implementation. Proposed
`did:web` identifiers and service endpoints require separate interoperability,
resolution and security evidence; changing a diagram does not migrate runtime
identity controls.

An agent command envelope must bind:

```text
message_id, agent_did, principal_did, audience, issued_at, expires_at,
nonce, action, resource, payload_hash, authority_credential_id,
policy_version, approval_id (when required), signature_algorithms, signatures
```

Before expanding pilot scope, record acceptance evidence for passkey recovery;
tenant/project authorization; credential lifecycle; consent and retention;
agent identity/provenance; exact-action approval binding; replay/expiry and kill
switches; PQC interoperability; issuer/service discovery; and the signed
production-release decision. A typed reviewer name or local scope hash is not
an authenticated, cryptographically bound approval receipt.

## Property and investment evidence

This README does not publish verified holdings, assets under management, return
projections, fees, distribution schedules, liquidity promises or appointed
custodian/auditor details. Earlier illustrative properties and performance
figures are not an asset register or investment track record.

Any future property or offering record needs its source documents, valuation
date and method, legal ownership rights, financing, expenses, reserves,
distribution terms and required approvals. Income-producing property requires
income and cash-flow evidence; non-income-producing land needs an appropriate
holding-cost and exit analysis. Token count alone does not establish a right to
cash distributions or legal title.

Tokenization and settlement designs remain subject to the
[positioning and evidence requirements](skills/nano-ecosystem/POSITIONING-v1.md).
No registration, securities-law compliance, exchange access or guaranteed
liquidity is claimed by the presence of a contract or dashboard.

## Further documentation

- [Service connection map](docs/service-connection-map.md)
- [Stephanie.ai execution framework](docs/stephanie-execution-framework.md)
- [Payment orchestration architecture](docs/np-os/payment-orchestration-architecture.md)
- [Wallet integration](docs/wallet-integration.md)
- [Realty proposal engine](docs/realty/proposal-engine.md)
- [Backend verification guidance](backend/verification/README.md)

## License

[package.json](package.json) declares this repository `UNLICENSED` and private.
No open-source license or investment-company status is granted by this README.
Retain applicable ownership notices and obtain permission before redistribution.
