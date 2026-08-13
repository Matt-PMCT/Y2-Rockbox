# Y2 Version and Build Profile Policy

Created: 2026-08-04 12:53:56 AEST (+1000)

## Purpose

Keep all active development on the Mac while making stock firmware, Rockbox,
and SPYCE integration independently replaceable and fully traceable.

## One Build, Two Platform Packages

Every build is selected by an immutable JSON profile under
`config/build-profiles/`:

```text
untouched Y2 stock receipt
+ qualified integration base, when inherited
+ exact Rockbox source revision
+ exact SPYCE integration revision
                    |
                    v
          canonical Windows firmware ZIP
                 /             \
                /               \
      unchanged Windows ZIP    Mac rom_y2.zip
```

Run:

```bash
python3 00_tools/y2_pipeline.py list
python3 00_tools/y2_pipeline.py verify --profile y2-v88-release
python3 00_tools/y2_pipeline.py all --profile <profile-id>
```

The pipeline verifies the profile lock, stock firmware SHA-256, inherited base
SHA-256, exact Git revisions, updater Download Agent, validation result, and ZIP
integrity. It writes a canonical member-by-member receipt, copies the Windows
ZIP without changing its bytes, and gives that emitted Windows ZIP and hash to
the Mac ROM builder.

## Creating a New Version Combination

Never edit a profile already listed in `config/build-profiles/LOCKS.json`.

1. Copy the closest profile to a new, descriptive ID.
2. Change only the intended stock, Rockbox, integration, build, and status
   fields.
3. Record authoritative source locations and SHA-256 for every binary input.
4. Lock it once:

```bash
python3 00_tools/y2_pipeline.py lock-new-profile --profile <new-profile-id>
```

5. Run the full offline build and validation.
6. Compare every partition with the previous qualified profile.
7. Physically qualify Windows and Mac separately, including stock rollback.

A new Innioasis release, Rockbox revision, or SPYCE change always creates a new
profile. A profile is not promoted merely because it is newer.

## Upstream Check

The Mac LaunchAgent `com.spycemagic.y2-upstream-check` runs weekly and writes:

```text
local-state/upstream-checks/latest.md
local-state/upstream-checks/latest.json
```

Run it manually with:

```bash
python3 00_tools/check_y2_upstreams.py
```

It observes:

- the official Innioasis Y2 support-page label;
- the Y1-specific Rockbox upstream branch;
- the latest official Rockbox final tag and master revision; and
- the community Innioasis Updater revision.

The check is intentionally report-only. It cannot download firmware, fetch a
working tree, edit profiles, build, package, publish, connect to a Y2, or flash.
An upstream change creates a human review task, not an upgrade.

## Adoption Rules

For new Innioasis firmware:

- obtain the actual package from an authoritative channel;
- archive it read-only and record origin, size, SHA-256, scatter, hardware
  identifiers, partition layout, and recovery method;
- diff it against the last qualified stock release before integration; and
- require complete offline, Windows physical, Mac physical, and rollback gates.

For new Rockbox:

- begin from a Y1/Y2-compatible port revision, not an official tag alone;
- document any porting required from official Rockbox;
- keep the stock version fixed unless the combined upgrade is intentional; and
- rerun runtime behavior and both platform gates.

## Current Baselines at Creation

- Qualified stock receipt: `3.1.7-20260601`, SHA-256
  `AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306`.
- Locked Mac recovery profile: `y2-stock-3-1-7-recovery`; deterministic Mac
  ROM SHA-256
  `DD4FE73D2417C26AE55069AAABC9C71DE2E4AE5AF85EB4FDCA34627F34630F3B`.
- Released Windows integration: V88, SHA-256
  `40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE`.
- Latest development profile: V93, offline 21/21 only.
- Innioasis page observation: `Y2 7.21`; no package was automatically obtained.
- Official Rockbox observation: `v4.0-final`; compatibility is not assumed.

Current release authority remains V88. V93 and any newer upstream observation
stay unqualified until their explicit gates pass.
