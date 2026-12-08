# NP-DB-001 — scoped implementation acceptance

2026-11-29 | Source checkpoint dd018d18a0842fc4b4eac1cd124c4a3937c8af9a.

- Disposable PostgreSQL CI: initial migration applied, re-run no-op, constraints and deny-by-default RLS negative tests passed. Run 46233071963 all three jobs PASS: 31 database tests, 17 backend tests, 23 unittest, OpenAPI equality, Flutter job success. No skipped database tests.
- Neon approved development child nur-path-dev remains ready/non-default; revision 0001_identity_foundation verified by catalog readback. Three identity/preference tables, forced RLS and no public access, dedicated read-only role with no bypass or provider Auth access. Prior evidence NP-EV-DB001-NEON-MIGRATION-003 documents actual denial tests and parent unchanged.
- External authenticated connection verified in protected Run 46231901433. Trusted CA bundle, verify-full/system roots and real driver TLS retained. No secrets published.
- Protected readiness Run 46233072069, authenticated job 141253143799, actual logs confirm real Neon FastAPI HTTP 200 ready, invalid target and disabled configuration 503 not_ready, liveness independent. Default remains fail-closed; explicit development opt-in required. Local and CI contract snapshots match.
- Database role is read-only at this stage. User-specific access policies, write grants, identity provider authentication, cross-user negative tests with authenticated principals, production migration/restore and role transitions are later scoped work. Production readiness, native builds/signing, dependency/security findings, content rights and independent CTO review remain open. No product feature accepted here.

Scoped result: NP-DB-001 VERIFIED (development database migration, integration and read-only readiness only). Next NP-UI-001 per task order, then NP-AUTH-001 and NP-CI-001. Gate 01 remains BLOCKED. No main merge, spend, production deployment or independent approval.
