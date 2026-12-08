# Screen inventory — NP-UI-001 foundation

2026-11-29. Implementation scope: five localized preview destinations. Product screen inventory below is planned, not implemented or approved for release. See feature registry and ACCEPTANCE_CRITERIA.md.

| Destination | Existing preview key | Planned child screens / V1 scope |
|---|---|---|
| Home | foundation-tab-home | Next prayer F07, continue Quran F05, daily Ayat F11, journey F04, worship progress F10 |
| Quran | foundation-tab-quran | Surah/Juz list, search, reader, translations/Tafsir, bookmark/resume F05; playback/download F06 |
| Worship | foundation-tab-worship | Prayer schedule/method, Qibla F07, Azkar/Dua/99 Names F08, private habit records F10 |
| Nur AI | foundation-tab-nur-ai | Evidence-only chat F09, recitation practice and recording consent F02, reviewed journeys F04, verified scholar consultation F01 |
| More | foundation-tab-more | Halal directory/mosques F03, Shorts F12, community/reporting F13, offline packs/sync F14, language/privacy F15, subscription F16 |

Shared planned surfaces: authentication/session expiry, permissions, privacy/consent, offline banner, error/retry, loading/empty, account deletion/export. F14–F15 are cross-cutting, not restricted to More. Each child requires explicit route/role contract and feature-specific acceptance. No generated religious content, fake prayer times, verified badges or payment activation in preview. Year-1 F17–F24 excluded from V1 navigation implementation.
