# Y2 Rockbox Beta V2 Release

Date: 2026-09-01

Tag: `v0.2.0-beta`

Status: **release candidate; final P17 Now Playing navigation and owner
approval remain before publication**

## Release identity

Beta V2 is the exact physically accepted P15 V3 runtime reinstalled and
regressed during P16. P17 reconstructed those bytes twice from locked inputs
and passed the final offline validator `8/8` without device access.

Release ZIPs:

| Asset | Purpose | Size | SHA-256 |
|---|---|---:|---|
| `Y2-Rockbox-Beta-v0.2.0-InnioasisUpdater.zip` | Same sparse-image package type as Beta V1 | 362,416,571 | `D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5` |
| `rom_y2.zip` | Canonical Updater CE Y2 package with raw Android images | 370,918,897 | `C75168837BC64BA13BCE18C5D985B94411966AE583E57D41CC02977783B3AA90` |

The second ZIP is a deterministic packaging transform of the first. It does
not contain a different Rockbox build.

## Highlights since Beta V1

- Complete Bluetooth flow from Rockbox and Stock, including Settings access,
  discovery/pairing, A2DP playback, controls, disconnect and reconnect.
- Hold Previous/Next to seek within a track.
- Optional held-Volume track skipping with normal short-press volume behavior.
- Verified time/date and RTC persistence without UI freeze.
- Adjustable Rockbox wheel haptic intensity, including true-off, isolated from
  Stock's setting.
- Reliable first-connect and complete USB storage lifecycle on both routes.
- Stock overlay suppression during Rockbox USB and clean return/unplug/reconnect.
- Clean under-30-second SPYCE → Rockbox title → Rockbox root launch.
- Responsive Centre wake and improved Now Playing navigation/context controls.
- PictureFlow cache recovery and a functional album carousel.
- Reliable Boot Settings, saved Rockbox/Stock normal route and opposite-player
  Volume-Up route.
- State-preserving development updates plus physically proven Stock rollback,
  runtime recovery and protected-range integrity.

## Known limitations and Beta V3 direction

- The final power-down animation can render imperfectly. Shutdown itself is
  functional; presentation polish is a Beta V3 gate.
- FM is deferred until a Y2 vendor firmware baseline with demonstrably working
  radio is available.
- PictureFlow's branded missing-art slide and faster adjacent-cover loading are
  deferred polish.
- Beta V3 also targets lyrics/480x360 theme diagnostics, high-resolution FLAC
  stability, DAC and wired-audio qualification, Restart Rockbox/settings
  auditing, and database/playlist track-line presentation controls.
- Fastboot and a simultaneous-volume chord are not release features.

## Installation safety

Beta V2 is only for the Innioasis Y2 on the 3.1.7 firmware lineage. A Y1
package, another device's preloader, or another MediaTek scatter must never be
substituted.

Treat both public updater workflows as full firmware installs that can erase
the player:

1. Back up internal storage, microSD content, the complete `.rockbox` folder,
   settings, playlists, themes and database files.
2. Keep the official Y2 3.1.7 recovery package available.
3. Verify every release asset against `SHA256SUMS.txt`.
4. Charge the Y2, use a reliable data cable and avoid hubs.
5. Do not disconnect until the selected updater explicitly reports completion.

## Physical evidence

- P15 passed Rockbox boot, active/return USB, Stock isolation, three Boot
  Settings cold boots, saved-route dispatch and final sleep/wake.
- P16 passed official Stock rollback, protected-range comparisons, exact
  runtime reinstall with five complete readbacks, Stock regression and the
  complete final Rockbox/Stock/USB/route matrix.
- Final no-button boot reached a clean responsive Rockbox root in 28 seconds
  with no artifacts.
- Private device-unique protected hashes remain unpublished.

Evidence summaries:

- `Progress logs/p15-v3-physical-pass/evidence-summary.md`
- `Progress logs/p16-v2-physical-pass/evidence-summary.md`
- `Progress logs/p17-final-release-evidence/evidence-summary.md`
