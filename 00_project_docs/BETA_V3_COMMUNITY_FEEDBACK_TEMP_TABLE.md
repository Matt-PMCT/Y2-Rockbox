# Beta V3 Community Feedback Temporary Review Table

Date: 2026-08-21

Status: **TEMPORARY REVIEW — NOT A BETA V3 RELEASE GATE**

Source: [Rockbox for the Innioasis Y2 — Public Beta v0.1.0](https://www.reddit.com/r/innioasis/comments/1v9rs6u/rockbox_for_the_innioasis_y2_public_beta_v010/)

This table holds community feedback that is not already owned by an accepted
Beta V2 or Beta V3 gate. A row becomes planned work only after the project
owner explicitly promotes it into the authoritative Beta V3 gate list.

## Unaddressed candidates

| Temp ID | Candidate | Current coverage | Possible bounded scope | Recommendation | Decision |
|---|---|---|---|---|---|
| T01 | Portable upstream contribution path | The repository is public, but no active Beta V2 or V3 gate defines how Y2 work could be separated and offered to upstream Rockbox. | Inventory the delta from upstream/Y1, separate reusable Rockbox changes from Y2 firmware integration, document build prerequisites, and submit only generally suitable patches. Upstream acceptance must not block a Y2 release. | Leave in this temporary table until Beta V2 is complete, then decide whether it belongs in Beta V3 or a separate community-maintenance roadmap. | **Pending owner decision** |

## Reviewed feedback already addressed or intentionally excluded

| Feedback | Existing disposition |
|---|---|
| Bluetooth support and device compatibility | Core combined Rockbox/Stock Bluetooth is merged in Beta V2 P01. Wider device compatibility may be investigated later without a release promise. |
| Hold Previous/Next to seek within a track | Built, physically passed, and merged in Beta V2 P10. |
| Physical volume-button behavior | Core volume control is present; long-press track skipping is Beta V2 P12. |
| PictureFlow artwork missing despite Stock artwork | Covered by Beta V2 P11 artwork interoperability and cache testing. |
| Lyrics support and 240p/360p theme confusion | Covered by Beta V3 V3-02 lyrics and native 480x360 theme compatibility. |
| Backup, erase, reinstall, and rollback clarity | Covered by Beta V2 P09 data preservation, P16 rollback/recovery, and P17 release documentation/evidence. |
| macOS installation concern | The reporter later confirmed the existing method worked on macOS; native CE packaging remains tracked separately in GitHub issue #6. |
| Android-hosted implementation explanation | Existing architecture documentation covers the design; final public-facing release guidance belongs to Beta V2 P17. |
| Manually installed theme not appearing | The reporter withdrew this after identifying user error. |
| Equalizer crash followed by reflash recovery | Retained as background only after one unverified report; it is not a gate unless reproduced on a current build or supported by repeated reports. |
| Separate Y2 theme channel / requested iPod-style themes | Intentionally excluded because the established Y1 theme channel already serves this purpose. |
| General praise, project-process discussion, and AI-assisted-development comments | No product defect or bounded feature request to schedule. |

## Promotion rule

To promote a temporary row, add it to the authoritative
`BETA_V1_3_0_GATE_FEATURE_LIST.md` with a bounded acceptance contract, owner,
dependencies, and evidence requirements. Until then, it is neither promised
nor release-blocking.
