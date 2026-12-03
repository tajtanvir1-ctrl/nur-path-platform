# Changelog

## 2026-11-27 — NP-CORE-001 checkpoint V0.2
Added draft product scope, roadmap, architecture, V1 acceptance criteria and initial FastAPI health service with four tests. Local TDD red: 4 failed; green: 4 passed; compileall exit zero. Tested source and test blob IDs match GitHub commit e477688d89ffbf7869e2d7b28d6db189026ff538. No Flutter, DB, live integration or CI execution. Main not modified.

## 2026-11-27 — checkpoint V0.3
Expanded registry to 54 tasks, 24 features and six gates; added feature specification, design system, security baseline and executable governance validator. Eight local synthetic-fixture unit tests passed; remote source hashes match 9dbcc15a1349969f7d49337d9749690c94aacfb0. Deterministic remote registry graph check passed. No feature completion or release approval. Founder authorized phase-wise continuation; hourly scheduled task creation succeeded, future runs not yet verified.

## 2026-11-27 — V0.4
Added dependency-ready planner, 8 tests, traceability for 24 features, proposed Year-1 acceptance and Founder authorization records. Regression: 16 unittest + 4 pytest pass; six Git source/test blobs matched. No app features promoted to verified.

## 2026-11-27 — V0.5
Added 20 governance baseline files and scoped acceptance. Exact remote registry bytes validated locally; NP-CORE-001 VERIFIED and NP-CORE-002 started. Added environment preflight, observed 21-package pin inventory, seven new unit tests, Flutter smoke shell and two unrun widget tests, and foundation CI workflow. 23 unittest + 4 pytest passed; loopback Uvicorn HTTP 200/503 verified. Source hashes match remote. Draft PR #1 open; CI not verified. No product feature completion or deployment.

## V0.6 — Resume / Neon preflight
Audited V0.5 and failed CI; provisioned isolated Neon development child branch and verified PostgreSQL SQL access, extension availability and empty user/application tables. Fixed CI Ubuntu/Python and Flutter tag discovery. Actual new CI run started; result not yet verified. No schema/auth mutation or new local regression run.

## V0.7 — Flutter CI remediation
Run 15 failed on startup JSON parsing; Run 17 reached dependency resolution and analyzer, exposing three Flutter 3.50 Material deprecations. Backend clean CI 27/27 pass and all 21 pins match. Pinned Flutter 3.44.0 and added disposable native platform generation, repeat tests and review artifact; Run 19 result pending. No mobile test/build success claimed yet.

## V0.8 — Native staging consistency
Verified Run 19 source analyzer and both Flutter widget tests passed. Generated 75 scaffold files, but staging analyzer failed on an include absent in the source package. Corrected stage analyzer configuration and added lock equality check. Run 25 backend PASS; Flutter and artifact pending at observation.

## V0.9 — Environment acceptance and architecture start
Run 25 both jobs PASS; reviewed native scaffold artifact digest and lock, committed exact lock and marked CORE-002 scoped VERIFIED. Started ARCH-001 with versioned OpenAPI/exporter and two tests, local backend 6/6 pass, API contract and integration registry, CI drift check. No native binary or app database integration.

## V0.10 — Architecture acceptance and database foundation
Run 44 both jobs PASS. Scoped ARCH-001 accepted; DB-001 started. Initial guarded Alembic migration, identity/preference schema, data dictionary, offline SQL/guard tests and disposable PostgreSQL CI added. Local 3 migration tests PASS, 1 skipped; 6 existing backend tests PASS. Run 64 pending. Neon schema absent on readback; no cloud mutation.

## V0.11 — Database runtime configuration guard
Added strict external PostgreSQL URL validator and 18 tests. Local DB regression 21 PASS/1 SKIP, backend 6 PASS, OpenAPI matches; tested source hashes match remote. No database connection from app or schema mutation.

## V0.12 — Pending DB verification remediation
Real PostgreSQL CI 22/22 pass, prior skipped case resolved. First migration applied to isolated Neon dev branch; dedicated read-only role and negative permissions verified. New secure live client probe and nine mocked tests published. External TLS remains blocked on network DNS; no app readiness promotion or next feature task.

## V0.14 — Database readiness integration
Reverified authenticated Neon PASS and added fail-closed development readiness, 11 new HTTP tests (17 total), versioned OpenAPI snapshot and protected actual driver-backed FastAPI readiness test. Source hashes matched. CI pending; DB-001 not promoted.

V0.14 final: protected actual Neon HTTP readiness 200 and fail-closed 503 checks PASS; all three foundation CI jobs PASS. DB-001 scoped VERIFIED, integration registry reconciled. No new feature, release or production approval.

## V0.15 — Master authorization and UI foundation candidate
Recorded explicit routine development authorization. Implemented adaptive navigation, shared palette/theme and preview panels, expanded widget tests. Remote source exact-match verified; CI/native/visual verification pending.

## V0.16 — skill governance and UI verification
Verified V0.15 CI: seven source and seven staged Flutter tests, analyzer and all foundation jobs PASS. Persisted Master Skill Routing Architecture, linked AGENTS.md, updated existing scheduler, added screen inventory/navigation map and three accessibility-related test candidates. New CI pending; UI acceptance not promoted.

## V0.17 — UI foundation acceptance
Run 142 completed: 10 source + 10 staged Flutter checks, analyzer zero issues, all foundation jobs PASS. Scoped NP-UI-001 VERIFIED and acceptance/evidence recorded. No product feature or production approval. Next NP-AUTH-001.

## V0.18 — TEACE V3 adoption and AUTH-001 boundary
Read supplied TEACE V3 exact definition, recorded provenance and applicable rules, updated hourly automation without changing its schedule. Added provider-neutral authentication boundary, role/owner policy, initial threat model and 29 fixture tests. Actual backend CI 46 PASS, PostgreSQL 31 PASS and protected Neon regression PASS. Flutter run pending at observation. No live authentication, JWT crypto, user grants or new cloud changes.

## V0.19 — Account audit and JWT proof
Read-only access audit; prior foundation CI all jobs success. Added isolated asymmetric JWT proof, 26 local synthetic tests and dedicated candidate dependency CI. Exact source hashes matched. No new provider activation, cloud changes or verified sign-in.

## V0.20 — JWT CI verification and credential routing
Verified all four jobs of Run 46245119830; actual auth-proof logs 26 passed and pip check clean. Recorded secure least-privilege credential routing and access limits. No application code or provider settings changed in this increment.


V0.27: account runtime cleanup failure now preserves sanitized error and attempts all engines. Local runtime 15 PASS, backend 87 PASS, governance 23 PASS; OpenAPI and pip check PASS. Windows/Python 3.12 only; remote CI/live Auth pending. See handoffs/2026-11-30-NP-AUTH-001-V0.27.md. AUTH remains IN_PROGRESS; no gate promoted.

V0.29 development integration candidate. V0.28 exact-source CI completed. See docs/handoffs/2026-12-03-NP-AUTH-001-V0.29.md. NP-AUTH-001 IN_PROGRESS, CI-001 BACKLOG, independent Gate 01 BLOCKED.

V0.30 — NP-WORK-BLOCKER-RESOLUTION-001. Verified source 9f991912561ee5d10abb25bc99256cf607fe312d. Foundation 46986212913 passed all five jobs, including Android debug APK and iOS simulator compilation. Protected Neon 46986212933 passed network and authenticated-readonly; account-roles failed. The live catalog reports both runtime logins absent and neither corresponding secret exists. See WORK_BLOCKER_RESOLUTION_REPORT.md and WORK_BLOCKER_RESOLUTION_REPORT.json. Next dependency-ready work is NP-AUTH-001 live role provisioning and controlled managed-session acceptance. No production or independent approval.

V0.31 protected provisioning candidate. GitHub CLI authentication recovered using resumable device flow. Protected NEON_API_KEY metadata verified. Separate generated runtime passwords staged directly into protected Environment storage. Provision helper now supports prestaged passwords with read-only GitHub runner permissions. Live runner verification pending; AUTH-001 remains IN_PROGRESS.

V0.32 live runtime roles VERIFIED on source 3c38d0f0fc833dd372df043e16b4cd3631db27ae. Protected Neon run 47184143818 all three jobs PASS. Exact project/child/endpoint checked, two isolated logins provisioned with protected prestaged credentials. Authenticated identity/member role membership, privileged-role exclusion, ownership, forced RLS and default visibility PASS. verify-full TLS 1.3, readiness 200 and invalid/disabled 503 PASS. Prehashed password assignment failed with XX000; managed password assignment over verified TLS succeeded. NP-AUTH-001 remains IN_PROGRESS pending real managed positive session, OTP and revocation acceptance. No CTO gate promotion.
