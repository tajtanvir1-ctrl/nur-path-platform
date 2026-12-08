# Initial authentication threat model — NP-AUTH-001

Scope: proposed mobile -> HTTPS API -> verified identity provider -> server-owned principal mapping -> authorization -> PostgreSQL. Current implementation is only the identity/authorization boundary; existing operational health endpoints remain unchanged.

| Threat | Required control | Evidence/status |
|---|---|---|
| Forged/expired token, algorithm or issuer confusion | Maintained cryptographic verifier, pinned issuer/audience/algorithms, trusted clock, bounded JWKS refresh | Pending concrete verifier; boundary expiry/shape fixture tests submitted |
| Client role or UUID spoofing | Server-owned principal resolver; no client claims used for roles | Boundary candidate; real mapping pending |
| Cross-user access or privileged bypass | Explicit ownership plus least-privilege RLS; delegated access separately authorized | Boundary fixture tests submitted; real RLS pending |
| Disabled/revoked session | Provider session validation and active principal checks; short-lived token/rotation/revocation | Active principal/expiry candidate; provider session flow pending |
| Credential disclosure | Generic auth failures, secret stores, no token logging, protected workflows | Boundary fixture tests submitted; legacy workflow NP-SEC-F001 remains open |
| Database owner/RLS bypass | Dedicated non-owner roles, no BYPASSRLS, explicit transaction context, negative tests | Read-only DB-001 scope verified; AUTH-specific grants/policies pending |
| Privileged account compromise | MFA, audited role lifecycle, restricted admin surfaces | Pending |
| Provider outage or malformed adapter result | Fail closed; no fallback to unverified identity | Boundary fixture tests submitted |

No independent security approval or production claim. Preserve existing security findings and separate release gates. Update threat model as real endpoints, roles and data flows are introduced.
