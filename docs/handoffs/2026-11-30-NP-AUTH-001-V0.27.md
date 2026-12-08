# Nur Path V0.27 — local runtime cleanup verification

2026-11-30. Remote baseline ea009d2d08a7c40ba3a30900304b5ca6c70b6177 (V0.26). Readiness and NP-DB-001 are already VERIFIED; do not repeat their implementation. AUTH-001 remains IN_PROGRESS; CI-001 BACKLOG; independent Gate 01 BLOCKED.

Fixed account runtime construction cleanup: a dispose failure must not prevent cleanup of remaining engines or replace the sanitized outward error. New negative test reproduced the defect (14 PASS, 1 FAIL) before repair; after repair 15 runtime configuration tests PASS. Backend regression 87 PASS, governance 23 PASS, pip check PASS, OpenAPI snapshot matches. These are actual local Windows/Python 3.12.10 checks, not pinned Linux/Python 3.13 CI or live Auth acceptance. Local transitive dependencies are not the CI lock; no dependency files changed. No PostgreSQL integration, positive managed session, revocation or mobile Auth acceptance claimed.

TEACE documented routing fallback and AUTOGOD sequence applied; original full specialist archives not loaded. No delegation claimed. Source-compatible remote CI for this change remains pending. CLI GitHub auth was invalid (401); git push dry-run failed through the credential helper. Login recovery initiated; no credentials requested in chat. Existing cloud roles and runtime secrets not changed. No production, spending, main merge or independent approval.

Next: publish this bounded fix and verify CI; establish controlled positive and revoked managed Auth session plus separate least-privilege runtime roles/secrets, then mobile integration and AUTH acceptance before CI-001. Preserve independent review gates.
