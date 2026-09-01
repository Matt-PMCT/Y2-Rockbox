# Beta V2 Updater Package Formats

Date: 2026-09-01

Status: **researched, built and reproducible; publication follows final P17
acceptance**

## Decision

Beta V2 ships two Y2 firmware ZIPs:

1. `Y2-Rockbox-Beta-v0.2.0-InnioasisUpdater.zip`
   - Preserves the same top-level sparse-image package type as the previous
     Beta V1 release.
   - It is an outer rename of the exact physically accepted package; its bytes
     and SHA-256 are unchanged.
2. `rom_y2.zip`
   - Uses the canonical Y2 filename detected by Innioasis Updater CE and its
     GitHub release catalogue.
   - Contains the same accepted firmware payloads, with `system.img`,
     `cache.img` and `userdata.img` converted from Android sparse images to raw
     images for the cross-platform MTKClient path.
   - Adds the Y2 Download Agent and deterministic `history.ini` expected by the
     Updater CE packaging contract.

Both packages target only Innioasis Y2 hardware running the 3.1.7 lineage.
Neither is a Y1 package.

## Research basis

- Project issue #6 requests that the project retain the existing
  Innioasis-compatible release and additionally provide the canonical
  `rom_y2.zip` asset.
- Updater CE's developer documentation defines `rom_y2.zip` as the exact Y2
  full-install asset name and states that GitHub release assets, model and
  manifest entry together form its compatibility signal.
- Current Updater CE source identifies `rom_y2.zip` as Y2 before UI selection,
  applies the Y2 MT6582 scatter/preloader path, and lists the project through
  `slidia_manifest.xml`.
- The community mirror's build workflow converts sparse Android images to raw
  and packages the result as `rom_y2.zip`. The project-owned builder performs
  the same transformation directly from the exact accepted source package,
  avoiding mirror drift.

Primary references:

- <https://github.com/SPYCEMAGIC/Y2-Rockbox/issues/6>
- <https://github.com/y1-community/Innioasis-Updater/blob/main/developers.html>
- <https://github.com/y1-community/Innioasis-Updater/blob/main/slidia_manifest.xml>
- <https://github.com/y1-community/rockbox-y2-rom/blob/main/.github/workflows/mirror-release.yml>

## Immutable identities

### Previous-release/Innioasis format

- Size: 362,416,571 bytes
- SHA-256:
  `D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5`

### Updater CE format

- Size: 370,918,897 bytes
- SHA-256:
  `C75168837BC64BA13BCE18C5D985B94411966AE583E57D41CC02977783B3AA90`
- Member count: 55
- Repeat build: byte-identical

Raw-image identities:

| Image | Raw size | SHA-256 |
|---|---:|---|
| `system.img` | 859,832,320 | `D539B740039D5DA938098787A60FEF28B3609788A7EF60E1CAC4749BBDEA5DEB` |
| `cache.img` | 132,120,576 | `E421AC0902F9C90DA56B0D078E8486F828AE4931358824E9F20839BBAFE9131B` |
| `userdata.img` | 837,812,224 | `B33B00B75643C5AD2FB0D62F493452CDAEF8C5A1AC16240CBFE9EE39AE4BCA7D` |

The raw `system.img` hash exactly matches P16's complete ANDROID physical
readback. Every non-transformed firmware member is byte-identical to the
accepted Innioasis-format package.

## Safety boundary

The public updater paths must be treated as full firmware installation paths
that can erase user data. Users must back up both storage volumes, the complete
`.rockbox` directory, themes, playlists, settings and databases before use.
They must verify checksums and retain the official Y2 3.1.7 recovery package.

The state-preserving five-target writer used during development remains a
controlled engineering tool. It is not represented as the behavior of every
public Updater CE or manufacturer-updater version.
