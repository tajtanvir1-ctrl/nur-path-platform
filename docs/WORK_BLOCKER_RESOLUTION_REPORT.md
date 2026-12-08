# V0.32 current verification update

V0.32 live runtime roles VERIFIED on source 3c38d0f0fc833dd372df043e16b4cd3631db27ae. Protected Neon run 47184143818 all three jobs PASS. Exact project/child/endpoint checked, two isolated logins provisioned with protected prestaged credentials. Authenticated identity/member role membership, privileged-role exclusion, ownership, forced RLS and default visibility PASS. verify-full TLS 1.3, readiness 200 and invalid/disabled 503 PASS. Prehashed password assignment failed with XX000; managed password assignment over verified TLS succeeded. NP-AUTH-001 remains IN_PROGRESS pending real managed positive session, OTP and revocation acceptance. No CTO gate promotion.

NEON_API_KEY and both runtime passwords are present in the protected environment and were consumed successfully. The historical V0.30 assessment below records the previous state. Live OTP and session acceptance remain open.

# NUR PATH — Work blocker resolution final report

**PARTIALLY RESOLVED** · NP-WORK-BLOCKER-RESOLUTION-001 · Phase A remains at 5 of 7 engineering tasks. Implementation and CI are bound to [9f991912561ee5d10abb25bc99256cf607fe312d](https://github.com/tajtanvir1-ctrl/nur-path-platform/commit/9f991912561ee5d10abb25bc99256cf607fe312d) on `feat/NP-CORE-001-foundation`. The final documentation commit can be identified from this file's history.

## GitHub access and execution environment

Work Mode cloned the branch at `15a7af200fec3f7b13a57f7faa9ca2b8223ca639`, authenticated through GitHub CLI device flow, queried REST, and pushed two development commits. Account has repository admin and push access. Read access to repository and Environment secret metadata and encryption keys was verified. The same-repository PR #1 deployment rule and read-only workflow token remain active. Repository secret ANTIGRAVITY_RELAY was inventoried by name only. No legacy bridge ran.

The public API and Git worked through the configured network proxy. The system resolver returned no records for the GitHub API or the Neon SQL hostname. Protected Actions independently verified DNS, TCP, TLS certificate and hostname. This runtime exposes no Cloud Browser or GitHub/Neon connector. The Neon control plane returned HTTP 401 and the CLI OAuth flow requires a browser on the same machine. A Windows browser session does not fulfill that callback. Separate-chat permissions have not been verified. The repo, scripts and protected CI form the shared handoff.

## Database and protected secrets

The existing protected NP_NEON_READONLY_PASSWORD powered the live TLS/read-only check and real FastAPI readiness 200. Invalid/disabled readiness returned 503. NP-DB-001 remains verified. The protected role catalog query returned ABSENT for nurpath_identity_login and nurpath_member_login. Neither NP_NEON_IDENTITY_PASSWORD nor NP_NEON_MEMBER_PASSWORD is configured. No new live login, grant or provider user was created.

The provisioning helper verifies project, non-default child, endpoint, database and owner before writing. It stages separate generated passwords directly into the protected GitHub Environment and commits SQL after secret storage succeeds. With substituted metadata and secret storage, a disposable PostgreSQL 17.12 test verified rollback on sink failure, separate authenticated SCRAM sessions, group SET without inherited access, and safe repeat. Actual managed privilege boundaries and cross-account RLS still require both live logins and test identities.

## Authentication, Flutter and acceptance

The opt-in development ASGI factory attaches the managed verifier and separate DB engines to a new FastAPI application. Flutter's development-only form supports BN/EN/AR/UR and RTL, calls provider sign-in and sign-out, keeps a session in memory and calls the server-owned account endpoint. A build must specify a trusted development HTTPS API origin. UI behavior and disposable integration tests do not establish a successful provider session. Registration, OTP and password recovery UI and live E2E acceptance remain open. Simulator and APK compilation are engineering evidence only.

| Managed-provider test | Live result |
|---|---|
| 1. Registration | NOT_RUN |
| 2. Email OTP delivery | NOT_RUN |
| 3. Email verification | NOT_RUN |
| 4. Login | NOT_RUN |
| 5. Valid managed session retrieval | NOT_RUN |
| 6. External identity mapping | NOT_RUN |
| 7. FastAPI authenticated account endpoint | NOT_RUN |
| 8. Member authorization | NOT_RUN |
| 9. Admin isolation | NOT_RUN |
| 10. Invalid token rejection | PASS |
| 11. Expired session rejection | NOT_RUN |
| 12. Unverified identity rejection | NOT_RUN |
| 13. Disabled account rejection | NOT_RUN |
| 14. Cross-account rejection | NOT_RUN |
| 15. Logout | NOT_RUN |
| 16. Provider session revocation | NOT_RUN |
| 17. Rejection after revocation | NOT_RUN |
| 18. Password reset and invalidation | NOT_RUN |

Missing session rejection also passed. Fixture coverage includes expired, disabled, unverified, unmapped, role spoofing, other account, and revoked session scenarios with real disposable SQL and substitute provider responses. The missing test mailbox prevents OTP and password recovery verification.

## CI, native builds and security

Local Python 3.12.16 / PostgreSQL 17.12 regression passed 165 cases with zero failures or skips. Governance passed 23 tests. Flutter 3.44.0 passed 14 widget tests; analyzer clean. OpenAPI matched and pip check passed. The initial unconfigured local invocation had three DB skips; a fresh private DB closed all three. Pinned installation on the Linux runner is distinct from this local interpreter.

| Run | Event | Result | Jobs |
|---|---|---|---|
| [46986212913](https://github.com/tajtanvir1-ctrl/nur-path-platform/actions/runs/46986212913) | pull_request | success | postgres success, flutter success, backend success, auth-proof success, ios-simulator success |
| [46986201249](https://github.com/tajtanvir1-ctrl/nur-path-platform/actions/runs/46986201249) | push | queued | auth-proof success, ios-simulator queued, backend success, postgres success, flutter success |
| [46986212933](https://github.com/tajtanvir1-ctrl/nur-path-platform/actions/runs/46986212933) | pull_request | failure | network success, account-roles failure, authenticated-readonly success |
| [46985568235](https://github.com/tajtanvir1-ctrl/nur-path-platform/actions/runs/46985568235) | pull_request | failure | backend success, auth-proof success, postgres success, ios-simulator failure, flutter success |
| [46985568356](https://github.com/tajtanvir1-ctrl/nur-path-platform/actions/runs/46985568356) | pull_request | failure | network success, account-roles failure, authenticated-readonly success |
| [46981275303](https://github.com/tajtanvir1-ctrl/nur-path-platform/actions/runs/46981275303) | pull_request | success | flutter success, auth-proof success, postgres success, backend success |
| [46981262019](https://github.com/tajtanvir1-ctrl/nur-path-platform/actions/runs/46981262019) | push | success | auth-proof success, flutter success, backend success, postgres success |
| [46981275154](https://github.com/tajtanvir1-ctrl/nur-path-platform/actions/runs/46981275154) | pull_request | success | network success, authenticated-readonly success |

The Flutter job now builds and verifies a debug APK. The iOS job checks an Xcode simulator build. No device, release signing, store upload or production deployment was performed. Initial iOS SDK tag discovery and the role-probe import path failed and were repaired. The corrected protected role check remains red because both required logins and credentials are absent.

Python lock audit originally found advisories in anyio, certifi, pytest and Starlette. Compatible dependency updates included FastAPI; re-audit of all 32 backend, database and crypto pins returned zero known vulnerabilities, with the OpenAPI contract preserved. Gitleaks v8.30.1 scanned fetched development history; eight flagged values are Git hashes in evidence and one match is architecture prose. No scanner result constitutes independent security acceptance.

## Review and next operator action

AUTH-001 is IN_PROGRESS, CI-001 is BACKLOG and independent CTO-GATE-01 is BLOCKED. The earlier PR approval belongs to another SHA. No V1 product feature was accepted. Scope remains 46 launch tasks, 16 V1 features, six independent gates and eight separately tracked Year-1 features. The gate evidence is incomplete until the managed acceptance matrix succeeds.

1. On a trusted development runtime with direct Neon TLS, inject a project-scoped NEON_API_KEY and use an authenticated gh session with Environment-secret write access. Run `python scripts/provision_development_account_roles.py` from the fetched branch using psycopg 3 and a trusted system CA. Keep keys out of chat and shell arguments. Re-run the failed account-roles job on the corrected source.
2. Provide an authorized test mailbox with secure access for delivery and reset verification. Use dedicated test identities, verify external principal mappings, run the live account/role matrix and replay the old credential after logout and reset.
3. Development chat should fetch the canonical branch, read the master handoff and this report, inspect latest same-source CI, and resume NP-AUTH-001. Close remaining NP-CI-001 requirements after AUTH acceptance. Submit exact SHA to an authorized independent reviewer. Production, spending and destructive-operation gates still apply.

The repository-documented routing fallback was used for unavailable exact skills. No external agents or independent approvals were inferred.

## Modified paths

- `.github/workflows/foundation-ci.yml`
- `.github/workflows/neon-connection-check.yml`
- `apps/mobile/lib/development_account.dart`
- `apps/mobile/lib/main.dart`
- `apps/mobile/test/app_test.dart`
- `backend/app/main.py`
- `backend/db_tests/test_development_app.py`
- `backend/requirements-dev.txt`
- `backend/requirements-linux-py313.lock`
- `docs/CHANGELOG.md`
- `docs/DECISIONS.md`
- `docs/MASTER_CONTEXT_HANDOFF.md`
- `docs/MEMORY.md`
- `docs/SECURITY_FINDINGS.md`
- `docs/TASKS.md`
- `docs/WORK_BLOCKER_RESOLUTION_REPORT.json`
- `docs/WORK_BLOCKER_RESOLUTION_REPORT.md`
- `docs/evidence-index.json`
- `docs/handoffs/2026-12-03-NP-AUTH-001-V0.29.md`
- `docs/handoffs/2026-12-03-NP-WORK-V0.30.md`
- `scripts/check_account_roles.py`
- `scripts/provision_development_account_roles.py`
