# Decision log

- NP-ADR-001: Preserve main; use existing feature branch and remote SHA checks.
- NP-ADR-002: Keep Flutter/FastAPI/PostgreSQL baseline; modular monolith, provider-neutral AI. No new paid dependencies.
- NP-ADR-003: Readiness returns 503 until real dependency probes; liveness alone never implies production readiness.
- NP-ADR-004: Founder permits controlled FreeLLMAPI evaluation; production activation still gated by privacy, reliability, provider terms and religious accuracy.
- NP-ADR-005: Dependency pins record installed direct versions only, not a verified transitive lock.

- NP-ADR-006: Expand all six launch groups and Year-1 tasks in a single acyclic dependency registry; use automated negative tests for registry integrity. Year-1 implementation requires separate phase decision.
- NP-ADR-007: Founder authorizes phase-wise routine development without repetitive approvals. Hourly scheduled execution is enabled; no assurance of future connector/runtime success. No production release or self-approval.

- NP-ADR-006: Sequential continuation is the default; scheduled attempts are a fallback, not uninterrupted compute. No arbitrary approval pauses. Planner identifies candidates, not authentic approvals. Year-1 remains separately gated.

- NP-ADR-007: Core governance is verified only within its scoped acceptance. Domain documentation matures at mapped gates; no waiver of release criteria. CLAUDE.md retired, AGENTS.md canonical.
- NP-ADR-008: Observed Linux/Python 3.13 dependency closure and official Flutter 3.50.0 commit ab2912035e160d9cad6306df307576da6128ebdb selected for candidate CI verification, not yet validated as clean environment. CI uses read-only permissions and pinned official actions. Draft PR #1 is verification only, no merge.

- NP-ADR-009: Neon Free PostgreSQL for isolated development, Supabase Pro remains intended production target. Retain portable PostgreSQL migrations, provider-neutral auth/storage, least-privilege roles and verified TLS. No Firestore rewrite. See DEVELOPMENT_DATABASE.md.
- NP-ADR-010: CI remediation pins Ubuntu 24.04 for Python 3.13.5 and uses Flutter 3.50.0 tagged checkout with exact SHA and version assertion. Actual runner result required.

- NP-ADR-011: Pin Flutter 3.44.0 (559ffa3f75e7402d65a8def9c28389a9b2e6fe42) for existing Material API compatibility rather than suppress analyzer deprecations or introduce an unreviewed package. SDK warmed before machine version check. Generate Android/iOS scaffold in disposable CI stage; provisional namespace com.solvegrid is development-only. Review artifact before integrating. Do not cancel active verification merely to publish continuity documents.

- NP-ADR-012: Native staging reproduces the original package analyzer configuration rather than inheriting unrelated generated template lints. Check lock equality before artifact publication. No suppressed analyzer diagnostics, new dependencies or production identifiers.

- NP-ADR-013: Accept scoped CORE-002 using the verified pinned SDK native regeneration path and exact lockfile. Native source integration and compilation remain later requirements; debug signing and provisional identifiers are not release-ready.
- NP-ADR-014: FastAPI runtime OpenAPI snapshot is checked in CI and explicit regeneration requires --write; no silent contract drift. Integration registry distinguishes tested endpoints from planned app/database connectivity.

- NP-ADR-015: Keep modular FastAPI monolith, provider-independent verified issuer/subject identity mapping, app-owned UUID and portable PostgreSQL migrations. Initial schema default-deny RLS; no app grants until verified auth/role policy. Use PostgreSQL 17 disposable CI for first migration, no cloud writes until actual review. PostgreSQL 18 Neon and future Supabase target compatibility require separate verification.

- NP-ADR-016: External PostgreSQL runtime configuration accepts only dedicated nurpath_app role, separately configured target host/database, explicit port 5432 and exact verify-full/system CA parameters. Reject override parameters and redact errors. This preflight is not a TLS or authorization proof; verify actual driver and role privileges before connecting the app.

- NP-ADR-017: Founder prioritizes skipped/pending verification over next feature work. Apply reviewed additive Alembic SQL to authorized Neon development child only after actual PostgreSQL CI success. Provision read-only role for probe, no write policies or auth activation. Client TLS validation must use libpq client ssl_in_use with verify-full/system CA, not server-side proxy flag. Network DNS blocker must remain explicit; keep readiness fail-closed and no next task until current scope resolved.

- NP-ADR-018: Readiness is development-only and disabled by default; successful current authenticated probe is required for HTTP 200. Keep liveness independent, reject incorrect target, return generic 503 on failure. No cached success or production readiness claim. CI verifies through protected existing environment secret without new credential exposure.

- NP-ADR-019: Use existing Flutter Material 3 components and centralized palette tokens, adaptive rail/compact bottom bar, existing four-language shell and explicit preview states, no new dependencies. Breakpoint 840 logical pixels and large-text fallback chosen provisionally; validate real devices and accessibility before release. Founder routine scope recorded in APPROVAL_REGISTER.md.

- NP-ADR-020: Founder makes Master Skill Routing Architecture mandatory (NP-SKILL-ROUTING-001). Load exact relevant available definitions, disclose inaccessible definitions and fallback patterns, evidence-first pending-task closure. Existing hourly scheduler prompt updated; schedule unchanged.

- NP-ADR-020: Adopt supplied TEACE V3 as instruction-driven routing under existing master policy; preserve actual tool permissions and approval hierarchy. No external reference-stack installation or fabricated efficiency metrics.
- NP-ADR-021: Separate cryptographic token verification from authoritative server principal mapping and policy. Deny malformed/unmapped/disabled/expired identities and cross-owner access by default, including privileged roles. No client role trust or automatic email linking. Concrete verifier/session and least-privilege database policies require distinct verified implementation before wiring HTTP authentication.

- NP-ADR-020: Separate cryptographic JWT proof from provider-specific purpose/session checks. Use library crypto, trusted static Ed25519 key for synthetic proof, provisional <=900s lifetime and explicit positive callback, never infer actual Neon JWT contract. Newer dependency candidate versions tested separately before runtime adoption. Do not conflate user login with service connector access or provision unnecessary providers.


V0.27: account runtime cleanup failure now preserves sanitized error and attempts all engines. Local runtime 15 PASS, backend 87 PASS, governance 23 PASS; OpenAPI and pip check PASS. Windows/Python 3.12 only; remote CI/live Auth pending. See handoffs/2026-11-30-NP-AUTH-001-V0.27.md. AUTH remains IN_PROGRESS; no gate promoted.

V0.29 development integration candidate. V0.28 exact-source CI completed. See docs/handoffs/2026-12-03-NP-AUTH-001-V0.29.md. NP-AUTH-001 IN_PROGRESS, CI-001 BACKLOG, independent Gate 01 BLOCKED.

V0.29 remediation: independent read-only catalog query confirmed both required logins absent. Corrected the protected probe's Python import path; macOS checkout now retains the release tag and checks its immutable SHA. Backend pins updated after the scoped advisory scan; authoritative OpenAPI snapshot still matches.

V0.31 protected provisioning candidate. GitHub CLI authentication recovered using resumable device flow. Protected NEON_API_KEY metadata verified. Separate generated runtime passwords staged directly into protected Environment storage. Provision helper now supports prestaged passwords with read-only GitHub runner permissions. Live runner verification pending; AUTH-001 remains IN_PROGRESS.

V0.32 live runtime roles VERIFIED on source 3c38d0f0fc833dd372df043e16b4cd3631db27ae. Protected Neon run 47184143818 all three jobs PASS. Exact project/child/endpoint checked, two isolated logins provisioned with protected prestaged credentials. Authenticated identity/member role membership, privileged-role exclusion, ownership, forced RLS and default visibility PASS. verify-full TLS 1.3, readiness 200 and invalid/disabled 503 PASS. Prehashed password assignment failed with XX000; managed password assignment over verified TLS succeeded. NP-AUTH-001 remains IN_PROGRESS pending real managed positive session, OTP and revocation acceptance. No CTO gate promotion.

V0.33: Local logout is unconditional; failed remote revocation is explicitly reported, never treated as provider success. No credentials retained to retry local logout. Disposed requests cannot restore local state. Development-only, no gate promoted.
