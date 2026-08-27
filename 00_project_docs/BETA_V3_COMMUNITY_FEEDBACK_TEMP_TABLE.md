# Beta V3 Temporary Gate Table

Date: 2026-08-22

Status: **TEMPORARY REVIEW — NOT A BETA V3 RELEASE GATE**

Sources:

- [Rockbox for the Innioasis Y2 — Public Beta v0.1.0](https://www.reddit.com/r/innioasis/comments/1v9rs6u/rockbox_for_the_innioasis_y2_public_beta_v010/)
- `FUTURE_FEATURES.md`
- `BETA_V1_3_0_GATE_FEATURE_LIST.md`
- `ROADMAP.md`

This table holds community feedback and historical features that were parked,
discarded, or never started. It is a holding area, not a promise to implement
the ideas. A row becomes planned work only after the project owner explicitly
promotes it into the authoritative Beta V3 gate list or another roadmap.

## Temporary candidates

| Temp ID | Candidate | Why it is in the temporary gate | Current position |
|---|---|---|---|
| T01 | Portable upstream contribution path | No active gate defines how reusable Rockbox changes could be separated from Y2 firmware integration and offered upstream. | **Parked — not started** |
| T02 | Wi-Fi settings and full network qualification | Deferred in `FUTURE_FEATURES.md` and later parked indefinitely until community demand justifies it. | **Parked indefinitely** |
| T03 | Power-button hold/lock with full-wheel unlock | Designed as an optional feature, then explicitly cancelled because it adds input-lockout risk without current demand. | **Discarded** |
| T04 | Optional service/fastboot entry | Removed from Beta V2 after the simultaneous-volume fastboot chord proved unreliable. It may be reconsidered only after boot and recovery are substantially more stable. | **Discarded from Beta V2** |
| T05 | Wider Bluetooth-device compatibility | Core Rockbox/Stock Bluetooth is complete, but broader device-specific work such as AirPods compatibility carries no promise and has no active gate. | **Optional — not started** |
| T06 | Output-volume-range calibration | Previously considered, then explicitly excluded from Beta V3. | **Discarded** |
| T07 | Equalizer crash investigation | One unverified Reddit report described a crash requiring recovery. It was removed from V3 until a current-build reproduction or repeated reports establish a pattern. | **Evidence hold** |
| T08 | Separate Y2 theme channel and extra theme tooling | A dedicated Y2 theme channel was rejected because the established Y1 channel and manual `.rockbox` workflow are sufficient. Conditional desktop and on-device theme importers were documented but never started. | **Discarded / fallback only** |
| T09 | FM radio completion/native alternative | Beta V2 P13 is deferred in progress after released Y2 software produced only invalid RF static. Resume when Innioasis publishes demonstrably working Y2 FM software; retain native Rockbox integration as a later alternative. | **Beta V3 deferred — awaiting manufacturer input** |
| T10 | Additional front-button boot mappings | Boot-time MENU, Centre, Left, Right, Play/Pause, and the former front-button probe were retired in favour of the proven volume-only route contract. | **Discarded** |
| T11 | In-session Rockbox route-switch actions | Rockbox-facing `Switch to Stock`, `Boot Settings`, and the former in-session escape hatch were removed in favour of deliberate power-cycle routing. | **Discarded** |
| T12 | Rockbox-side video playback | Video remains available through Stock and was intentionally excluded from the Rockbox release plan. | **Discarded** |
| T13 | New bundled themes and cosmetic-only polish | Cross-platform planning deferred new themes and non-essential cosmetic work behind reproducibility and installation safety. No separate implementation has started. | **Deferred** |
| T14 | Wi-Fi update checking and verified downloads | After T02 proves stable networking, the Y2 could fetch a signed release manifest, show update notes, download into a temporary location, and verify target identity, signature, size, and SHA-256. Safe `.rockbox` content could be installed separately; firmware would only be staged for an approved installer. | **Future concept — depends on T02** |
| T15 | Bluetooth update-package transfer | A paired phone could potentially send a package through the Stock Bluetooth file-transfer stack. This would be a slower optional transport, not automatic update discovery, and every received file would require the same target, signature, and hash verification as a Wi-Fi download. | **Fallback concept — unqualified** |
| T16 | Safe on-device firmware installation and rollback | A complete OTA experience would require power-loss-safe installation, exact baseline checks, protected-range preservation, deterministic rollback, and a recovery path that remains usable after a failed update. No proven atomic or A/B installation path currently exists on the Y2. | **Blocked on installer and recovery design** |

## Reviewed feedback already addressed or intentionally excluded

| Feedback | Existing disposition |
|---|---|
| Core Bluetooth support | Combined Rockbox/Stock Bluetooth is merged in Beta V2 P01; only wider device-specific compatibility remains in T05. |
| Hold Previous/Next to seek within a track | Built, physically passed, and merged in Beta V2 P10. |
| Physical volume-button behavior | Core volume control is present; long-press track skipping is Beta V2 P12. |
| PictureFlow artwork missing despite Stock artwork | Covered by Beta V2 P11 artwork interoperability and cache testing. |
| Lyrics support and 240p/360p theme confusion | Covered by Beta V3 V3-02 lyrics and native 480x360 theme compatibility. |
| Backup, erase, reinstall, and rollback clarity | Covered by Beta V2 P09 data preservation, P16 rollback/recovery, and P17 release documentation/evidence. |
| macOS installation concern | The reporter later confirmed the existing method worked on macOS; native CE packaging remains tracked separately in GitHub issue #6. |
| Android-hosted implementation explanation | Existing architecture documentation covers the design; final public-facing release guidance belongs to Beta V2 P17. |
| Manually installed theme not appearing | The reporter withdrew this after identifying user error. |
| Public updater and CE-package request | Existing updater work and GitHub issue #6 already own this request, so it is not classified as untouched temporary work. |
| FM radio | P13 is deferred to Beta V3 and remains in progress pending demonstrably working Innioasis Y2 FM software; T09 records that handoff. |
| Shuffle | Already supported and requires regression coverage rather than a new feature gate. |
| External-microSD database report | Current evidence indicates the normal Initialize/Update Database plus restart flow; reopen only if it reproduces after that complete flow. |
| General praise, project-process discussion, and AI-assisted-development comments | No product defect or bounded feature request to schedule. |

## Promotion rule

To promote a temporary row, add it to the authoritative
`BETA_V1_3_0_GATE_FEATURE_LIST.md` or a later release roadmap with a bounded
acceptance contract, owner, dependencies, and evidence requirements. Until
then, it is neither promised nor release-blocking. Leaving a row here does not
mean it is recommended; it only preserves the idea and its disposition.
