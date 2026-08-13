# SPYCE Y2-RBOX Architecture

Date: 2026-07-31  
Updated: 2026-08-04 12:50 AEST

Current implementation roadmap:
`Y2_CROSS_PLATFORM_DEVELOPMENT_ROADMAP_20260804.md`

This architecture and that cross-platform roadmap are authoritative for new
development. Version-specific Windows build/test documents remain the evidence
for how V1-V93 behaved; their old "next" instructions do not supersede this
Mac workflow.

## Purpose

SPYCE Y2-RBOX is the maintained firmware project for running Rockbox on the
Innioasis Y2 while retaining access to the stock Y2 player.

The project must make it possible to:

- update the Y2 stock firmware base;
- update the Rockbox build;
- maintain SPYCE-specific boot behavior, configuration, and other changes
  separately;
- build a Windows-compatible installation package;
- build a Mac/MTKClient-compatible installation package; and
- identify and reproduce the exact contents of every tested release.

The project, not a third-party repackaging repository, is the source of truth
for SPYCE Y2-RBOX releases.

## Component model

```text
                         SPYCE Y2-RBOX
                               |
              +----------------+----------------+
              |                |                |
       Y2 stock base       Rockbox build    SPYCE integration
              |                |                |
              +----------------+----------------+
                               |
                    Canonical tested build
                         /             \
                        /               \
             Windows package       Mac/MTKClient package
```

### Y2 stock base

The stock base provides the underlying Y2 Android firmware, hardware support,
stock player, partitions, and recovery foundation.

The stock base must be treated as a replaceable, versioned input. Moving to a
new stock version is not an automatic upgrade: it may change boot behavior,
drivers, storage, buttons, or the rollback process.

Use the latest stock version that has passed the project's physical test plan,
not simply the newest version available.

### Rockbox build

Rockbox is a separate, versioned input integrated into the Y2 firmware. It can
be updated without redefining the whole project, provided the new build remains
compatible with the selected stock base and the SPYCE integration layer.

Record the exact Rockbox version, build identifier, or source revision used in
every release.

### SPYCE integration layer

This layer contains the project-owned behavior that turns the two inputs into a
SPYCE Y2-RBOX release. It includes, where applicable:

- normal boot routing to Rockbox;
- button-controlled routing to the stock player and Boot Settings;
- saved boot-selection behavior;
- Y2-specific configuration;
- project branding and documentation;
- packaging rules;
- validation rules; and
- any future project changes that are independent of the stock or Rockbox
  version.

These changes should be kept separate from the stock and Rockbox inputs wherever
practical. This makes it easier to replace either input without losing or
manually rediscovering the project's changes.

## Canonical build and package outputs

The selected stock base, Rockbox build, and SPYCE integration layer must first
produce one canonical tested build. Windows and Mac packages must then be
generated from that same canonical build.

Do not maintain unrelated Windows and Mac firmware payloads. Platform-specific
packaging may differ, but the installed firmware content and project behavior
must remain traceable to the same canonical inputs.

### Windows output

The Windows output must remain compatible with the supported Windows updater or
SP Flash Tool workflow.

It may include a portable flashing tool where licensing and distribution allow
it, but the package must clearly state required drivers, supported Windows
versions, destructive-flash behavior, and rollback instructions.

### Mac/MTKClient output

The Mac output must use the updater-compatible name:

```text
rom_y2.zip
```

Its firmware images must be in the form required by the Mac updater and
MTKClient. Raw/desparsed image requirements must be validated rather than
assumed.

The community Innioasis Updater and MTKClient are installation tools. They may
consume the finished SPYCE package, but they are not the source of the firmware
or the authority for its release status.

### Community updater distribution

The community updater can point directly to the SPYCEMAGIC GitHub releases by
changing its Rockbox-Y2 entry in `slidia_manifest.xml`. This preserves the
intended ownership chain:

```text
SPYCEMAGIC builds, tests, and releases rom_y2.zip
                         |
                         v
Community updater manifest links to that release
                         |
                         v
Updater or manual tool installs the unchanged package
```

There is no need to move the firmware into a separately repackaged repository.
Do not request the manifest change until the project-owned package has passed a
physical Mac flash and official-stock rollback.

As of 2026-08-04, direct Y2 flashing inside the public Mac updater is not yet
enabled. The updater hands Y2 users to a separate MTKClient-based manual tool.
Direct updater support is planned, but it must be tested on real Mac hardware
before this project describes it as supported.

## Version identity

Every build and release must record at least:

```text
SPYCE Y2-RBOX release version
Y2 stock firmware version
Rockbox version or source revision
SPYCE integration revision
Windows package SHA-256
Mac package SHA-256
Build date
Physical test status
Rollback test status
Known limitations
```

A release name should make the important versions easy to identify. The exact
format can be finalised later, but it should follow this general pattern:

```text
SPYCE-Y2-RBOX-vX.Y.Z-Stock-<version>-Rockbox-<version>
```

## Immutable build profiles

Each stock/Rockbox/integration combination is selected by a JSON file under
`config/build-profiles/`. A profile records the three component revisions,
canonical source/build command, platform filenames, and qualification state.
`config/build-profiles/LOCKS.json` pins each profile's SHA-256.

Existing locked profiles are never retargeted. A future stock or Rockbox
version gets a new profile id, even when it is only an evaluation build. Lock a
new profile once with:

```bash
python3 00_tools/y2_pipeline.py lock-new-profile --profile <new-profile-id>
```

The single Mac entry point is:

```bash
python3 00_tools/y2_pipeline.py all --profile <profile-id>
```

It verifies the profile and stock hash, runs the selected canonical build,
records every ZIP member hash, copies the canonical ZIP unchanged as the
Windows artifact, and builds the Mac `rom_y2.zip` from that exact same ZIP.
The current wrapper is a controlled facade over the inherited V93 scripts;
Phase 2 of the roadmap still replaces those nested version substitutions with
parameterized build modules.

## Update workflow

### Updating the stock base

1. Detect a new official label, then obtain the actual firmware manually from
   Innioasis or a verified owner channel; never ingest a web result directly.
2. Archive it read-only and record source, version, size, SHA-256, scatter,
   partition layout, hardware identifiers, and rollback image.
3. Create and lock a new build profile; do not edit the qualified profile.
4. Apply the existing SPYCE integration layer.
5. Integrate the currently selected Rockbox build.
6. Build both packages through `y2_pipeline.py all`.
7. Run offline package validation and compare every partition with the prior
   qualified stock base.
8. Physically test boot routes, controls, playback, storage, power behavior,
   flashing, and stock rollback.
9. Mark the combination supported only after the required tests pass.

### Updating Rockbox

1. Select and record the Y1/Y2-compatible Rockbox source revision. An official
   Rockbox release tag is a review signal, not proof that the Android port can
   consume it.
2. Keep the currently supported stock base unchanged unless a stock update is
   intentionally part of the same milestone.
3. Apply the existing SPYCE integration layer.
4. Build both platform packages from the same result.
5. Run offline validation and the physical test plan.
6. Record new behavior, fixes, and regressions before release.

### Updating SPYCE-specific behavior

1. Change the integration layer rather than silently modifying stored input
   firmware.
2. Document the reason for the change.
3. Rebuild both platform packages.
4. Test all affected behavior and rollback.
5. Record the integration revision in the release manifest.

## Test and release rule

A combination of stock firmware, Rockbox, and SPYCE integration is a new build,
even if only one component changed.

No build should be described as supported until its required physical tests
pass. In particular, Mac support remains unsupported until the Mac updater
detects the project-built package and a physical Y2 flash plus official-stock
rollback have succeeded on macOS.

Before any V93 or later experimental write, the physical Mac recovery gate in
`../Y2_MAC_STOCK_RECOVERY_GATE_20260804.md` must pass. The locked
`y2-stock-3-1-7-recovery` profile produces an unchanged official-stock Windows
ZIP and a deterministic Mac `rom_y2.zip`; offline verification alone does not
qualify the recovery path.

## Current baseline

The current canonical firmware is the physically tested V88-based public beta:

```text
Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip
SHA-256: 40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE
```

This is the firmware payload source for the current Mac packaging work.
Third-party `rom_y2.zip` releases may be inspected as packaging references, but
they must not replace this canonical tested input.

As observed on 2026-08-04, Innioasis advertises `Y2 7.21` on its official
support page but exposes no package link in the page markup. Official Rockbox
has a `v4.0-final` tag, while the Y1-specific upstream head is `8584feb`. None
of these observations changes the qualified V88/stock 3.1.7 baseline.

`00_tools/check_y2_upstreams.py` checks these sources weekly and reports only.
It must never download firmware, advance a source revision, edit a profile, or
start a build automatically.

## Immediate implementation direction

The profile facade now accepts three clearly identified inputs:

```text
stock firmware input
Rockbox input
SPYCE integration input
```

It should then produce:

```text
canonical build manifest
Windows installation package
Mac updater rom_y2.zip
validation reports
SHA-256 records
```

The build must fail when required inputs are missing, unexpected files differ,
or the output cannot be traced back to its recorded component versions.

The remaining architecture work is to make the canonical partition builder
itself version-parameterized. Until that refactor is complete, a new stock
base or major Rockbox port requires a new reviewed build command referenced by
its new profile; changing JSON alone cannot prove binary compatibility.
