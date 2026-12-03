# NP-UI-001 — scoped foundation acceptance

2026-11-29. Implementation-side acceptance only, not independent CTO review or product release.

Source checkpoint f99225005bf6ae8fd4b7162c783e71625a4d6c6f. Flutter main blob a725fe85601d20a8ee710c75d531a820e506eab2; test blob 237bfa74448e4e0badf3186ba8d8089a82732a4e. Remote readback matched. Pinned Flutter SDK and dependency lock retained. No new packages.

- Shared palette and spacing/radius tokens; light/dark theme and decorative gold.
- Five localized preview destinations with compact bottom navigation and adaptive wide rail; resize retains selection.
- Four locale direction cases; narrow 320px Urdu RTL, 200% text scale fallback, contrast >=4.5 for four selected foreground/background pairs in both themes.
- Screen inventory and navigation map distinguish actual preview shell from planned V1 feature routes. No fake sacred text or claims of enabled features.
- Foundation Run 46236965602 all three jobs PASS. Flutter job 141265244026 actual logs: source analyzer zero issues, ten tests passed; staged analyzer zero issues, ten tests passed. Backend 17, governance 23, database 31 tests passed; OpenAPI matched. Protected Neon Run 46236965628 both jobs PASS. No new cloud mutation.

Scoped result: NP-UI-001 VERIFIED for design system/navigation foundation and its automated checks. No real-device visual assessment, screen-reader test, full contrast audit, complete domain screens, runtime language settings, persistence, native binaries or production acceptance claimed. These remain explicit feature/accessibility/device/release verification requirements; do not silently count them as passed. Existing design decisions (breakpoint, seed dark theme, preview styling) provisional pending user/device review.

Next NP-AUTH-001. Gate 01 remains BLOCKED pending AUTH-001, CI-001 and independent review. All sixteen V1 feature statuses remain BACKLOG.
