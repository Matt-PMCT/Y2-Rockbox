# Y2-RBOX Cross-Platform Development Roadmap

Created: 2026-08-04 11:09:28 AEST (+1000)  
Audit source: `/Volumes/Plex Server/Y2 RockBox`  
Active Mac repository: `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox`

## Authority and current command

This is the canonical forward-development roadmap. Version-specific Windows
documents remain evidence for the build and test result they recorded; their
old "next step" sections do not override this document.

Current restart status is maintained in
`../Y2_SESSION_HANDOFF_20260806_PROTECTED_READBACK.md`. On 2026-08-06 a
complete read-only capture proved the V95 device's protected ranges are intact
live data rather than zeroed cleanup output, so no recovery write was
performed. The Y2 is off and unplugged. The ordinary updater remains forbidden
because its logs still prove that unsafe cleanup was scheduled; future writes
require the guarded single-process path.

The preserved V95 Save & Restart delay is now diagnosed as a provider call
blocked until Android system readiness. Minimal V96 source gates Save on an
exact current-boot readiness property. The V96 APK and system image now pass
10/10 focused source/binary checks, including exact embedded payloads and
sparse filesystem validation. The complete package reproduced twice at
SHA-256 `15F818...CAD6B` and passes 12/12 package checks. Guarded-writer binding
against that archive now passes 10/10 with execution disabled. Creating the
execution-capable wrapper/launcher is complete and its offline gate passes
10/10, including a launcher `N` stop before execution. Starting the launcher
to its disconnected waiting prompt requires separate approval; no device
connection is authorized.

Run the unified Mac pipeline with:

```bash
python3 00_tools/y2_pipeline.py all --profile <immutable-profile-id>
```

The command builds or verifies one canonical Windows firmware ZIP, copies that
ZIP unchanged to the Windows distribution directory, and creates the Mac
`rom_y2.zip` from that exact ZIP.

## Goal

Move active SPYCE Y2-RBOX development to a controlled Mac build environment,
then produce two installer-specific artifacts from one canonical firmware
build:

```text
Y2 stock base + Rockbox source + SPYCE integration
                         |
                         v
              canonical firmware build
                    /             \
                   /               \
       Windows full firmware ZIP   Mac rom_y2.zip
       (SP Flash Tool format)       (MTKClient raw-image format)
```

Windows and Mac packages may differ in image container format and updater
support files. They must not contain independently maintained firmware.

In this document, **Mac shell development** means moving the build scripts,
toolchain orchestration, validation, and packaging workflow to the Mac. It does
not mean changing the Y2 runtime shell or shipping a shell to users.

## Audit findings

The supplied Windows project contains approximately 190,678 files. The largest
areas are `14_test_builds` (97,544 files), `00_tools` (53,168), extracted vendor
firmware (14,391), the Rockbox/Android area (10,697), project documentation
(10,575), and external tools (2,853). The review treated generated binaries,
decompiled source, firmware images, Git objects, and duplicate extracted trees
as inventories, then inspected the project-owned documentation, branch history,
build scripts, manifests, validation reports, and current release artifacts in
detail.

### Qualified baseline

The current public and physically qualified baseline remains V88:

```text
Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip
SHA-256: 40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE
Physical status: Windows flash, core regressions, and stock rollback passed
```

V88 is the only current release firmware. Later builds must not silently
replace it until they pass their own physical gate.

### Later development line

The Windows project contains a coherent V90-V93 development history. The exact
V93 parent and Rockbox commits are now checked out on the Mac integration
branch.

| Build | Status found in the project |
| --- | --- |
| V89 | Offline-only framebuffer experiment; not the beta |
| V90 | Physically rejected: time save, seeking, Bluetooth launch, and haptic setting failed; PictureFlow hold worked |
| V91 | Physically rejected because the new native core was left in the APK while Android loaded the old `/system/lib/librockbox.so` |
| V92R1 | Physical evidence is summarized as proving seeking and Bluetooth pairing; time saving, Bluetooth audio routing, and haptic propagation failed |
| V93 | Latest local candidate; 21/21 focused offline checks passed; no recorded physical acceptance |

V93 package recorded in the project:

```text
y2-v93-runtime-fixes-innioasis-full.zip
Size: 419,542,311 bytes
SHA-256: 8AB054B19B9D2C3B9E4EE0E8A6C291EC7BA6DBF307C2E60B46B34EB2C3F810AF
Parent commit: 934100DA301C854979CD524F3F99D813CE4EAF44
Rockbox commit: C10EF527D64A1C60081D4C70471174607650505D
```

The parent and Rockbox commits still exist in the local Git object databases.
The archived V90-V93 worktrees have broken `.git` pointers after being moved,
so they are references and build evidence, not suitable active worktrees.

### Repository condition

- The active checkout is on `development/mac-cross-platform` at exact V93
  parent commit `934100DA301C854979CD524F3F99D813CE4EAF44`.
- The Rockbox submodule is at exact V93 commit
  `C10EF527D64A1C60081D4C70471174607650505D`.
- Local Git bundles preserve the parent, Rockbox, and updater repositories.
- Immutable inputs live under ignored `local-inputs/`; generated intermediates
  and release candidates live under ignored `build-intermediates/` and `dist/`.
- Locked build identities live in `config/build-profiles/`; changing stock,
  Rockbox, or SPYCE integration requires a new profile ID.
- The external Windows project remains historical evidence and is no longer a
  runtime dependency for ordinary development.

### Build system found

The latest build chain is functional but heavily inherited and host-specific:

- Rockbox Android source is a Git submodule based on `rockbox-y1`.
- Android builds use an old Rockbox make system, Android API 19/build-tools
  19.1.0, NDK r10e, and Java 8.
- The inherited wrappers assumed WSL/Linux paths. The Mac entry point now
  supplies controlled paths and runs the legacy compiler in a pinned Linux
  container.
- System-image builders use `debugfs`, `e2fsck`, `simg2img`, `img2simg`, and
  Python sparse-image rewriting.
- Firmware assembly and most validators are Python and should be portable
  after hard-coded paths and inherited script-generation chains are removed.
- The legacy Java 8, SDK/API 19, build-tools 19.1.0, NDK r10e, and filesystem
  utilities are installed in a checksum-locked Linux/amd64 container that can
  be restored from an offline image archive.
- V93 scripts generate scripts by text-replacing V92, which text-replaces V84.
  This is fragile and should be replaced with parameterized build code before
  it becomes the permanent Mac pipeline.

### Mac work already completed

The Mac workspace already proves the packaging half of the migration:

```text
artifacts/mac-v88-owned/rom_y2.zip
SHA-256: C315B43A6212A7E5EFB366C4546867EBF225E3B1FE10013C8DAE1723F4D74558
```

- It is generated only from the released V88 firmware.
- `system.img`, `cache.img`, and `userdata.img` are converted to raw.
- ZIP integrity, partition fit, updater recognition, and command-plan
  generation pass offline.
- No Mac flash or rollback has been performed.
- Public Innioasis Updater 2.0.1 still disables direct Y2 MTKClient installs.
- The earlier six-partition manual example was incomplete. Deeper inspection of
  installed 1.1.7 confirms 12 downloads: nine firmware payload partitions plus
  `MBR`, `EBR1`, and `EBR2`. It preserves protected partitions and writes
  preloader last; the exact live plan still must be captured before writing.

### Mac migration update - 2026-08-04 12:00 AEST

- A clean APFS checkout now exists at `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox` on
  `development/mac-cross-platform`, at the exact V93 parent and Rockbox commits.
- V88, V90-V93, official stock recovery, the original stock RAR, test evidence,
  and release assets are stored locally with recorded hashes; the Plex volume
  is no longer required for ordinary development.
- Exact Git bundles preserve the parent repository, Rockbox submodule, and both
  inspected and current community-updater revisions.
- Native Mac prerequisites are installed and a pinned Linux/amd64 container
  supplies Java 8, Android API 19, build-tools 19.1.0, and NDK r10e.
- `python3 00_tools/check_y2_mac_dev_environment.py` passes 27/27 checks.
- The current signed and notarized manufacturer tool is installed separately as
  `/Applications/InnioasisUpdater.app` 1.1.7. Offline inspection confirms that
  its LEGACY path uses the full scatter-selected set and writes preloader last.
- The historical V93 Windows candidate produces a deterministic Mac
  `rom_y2.zip`. Both rebuilds have SHA-256
  `53AD1BE4621A2043A87C0582F7A0F79E1126F2D9C0279AD5D1C0CDFB35956F3F`;
  12 unchanged payloads are byte-identical and all three sparse images pass
  raw conversion and partition-fit validation.
- The Mac-hosted V93 source chain completes and passes 21/21 offline checks.
  It is functionally reproducible but not byte-identical to the historical V93:
  `classes.dex` matches, while the native core, resource ZIP, signature, and
  resulting system image differ. The exact historical signing private key and
  incremental native object state were not present in the supplied folder.
- The current source-built V93 canonical Windows ZIP has SHA-256
  `B42AE2B9B8ABF1404F8C9EE8F234A91BA8AE747FEF526D54CF2D17ACB6AD2E41`;
  its derived Mac ROM has SHA-256
  `05E4432608306AAE0B3EBA08B35E8A1685F692C357077B21BA5D5AB4D340C31C`.
- No Y2 was connected, and V93 remains an offline-only candidate.

## Roadmap

### Phase 0 - Consolidate and preserve the source

Status: **complete on the Mac as of 2026-08-04**

1. Keep the local APFS clone at
   `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox`. The moved path includes
   spaces and has passed the complete Mac environment preflight.
2. Create a new integration branch from parent commit `934100d` and check out
   Rockbox commit `c10ef52` in the submodule.
3. Bring forward the reviewed Mac architecture, updater findings, and this
   roadmap without overwriting the V90-V93 history.
4. Copy any missing V92R1 physical evidence into a dated, read-only evidence
   directory and verify its hashes. Treat its summarized result as provisional
   until the underlying marker files are located.
5. Update the build index through V93 and label every artifact as released,
   accepted, rejected, partial, transport-failed, or offline-only.
6. Record a clean Git status before development. Do not make the archived
   `14_test_builds` worktrees the source of truth.

Exit gate:

- one reachable parent branch contains all intended source and documentation;
- its submodule points at the matching Rockbox commit;
- V88 and V93 can both be traced to exact parent/submodule revisions; and
- no required source exists only inside a generated or ignored directory.

### Phase 1 - Establish the Mac development shell

Status: **functional Mac build complete; historical byte mismatch documented**

1. Write a toolchain lock manifest containing download source, version,
   architecture, and SHA-256 for Java, Android SDK/API 19, build-tools 19.1.0,
   NDK r10e, e2fsprogs, and Android sparse-image utilities.
2. Test the old Android/Rockbox compiler path on Apple Silicon. Rosetta may be
   used for verified x86_64 Mac tools, but it must not be an undocumented
   dependency.
3. If the old SDK/NDK cannot run reliably on current macOS, use a pinned Linux
   container or VM from the Mac. The Mac remains the development host, while
   the legacy compiler runs in a reproducible Linux environment.
4. Replace WSL paths and host assumptions with a platform preflight. Detect
   required tools explicitly and stop with actionable errors.
5. Replace nested version-to-version text substitutions with parameterized
   scripts or Python modules. Build identity, timestamps, input paths, and
   output paths must be arguments or manifest values.
6. Replace non-portable shell details where practical: use Python hashing and
   ZIP APIs, portable temporary directories, and controlled filesystem-image
   helpers.
7. Reproduce a known artifact before changing firmware behavior. Target the
   exact V93 APK, `system.img`, Windows ZIP, validation counts, and hashes. If
   exact bytes are impossible because the host toolchain differs, document the
   first differing build stage and use the pinned Linux fallback.

Exit gate:

- one command on the Mac checks prerequisites and builds from a clean clone;
- all external tools are versioned and checksum-verified;
- the known V93 artifact is reproduced or the Linux fallback reproduces it;
- no source or output depends on a Windows drive letter, WSL home directory,
  moved worktree, or manually prepared hidden baseline.

### Phase 2 - Create one canonical firmware pipeline

Status: **immutable profiles and unified packaging entry point implemented;
canonical builder refactor remains**

Create a versioned build manifest with three explicit inputs:

```text
stock firmware version and hashes
Rockbox parent/submodule revision and build configuration
SPYCE integration revision and feature flags
```

The canonical build should emit:

```text
canonical/partition-images/
canonical/firmware-manifest.json
canonical/validation.json
canonical/SHA256SUMS.txt
```

Required behavior:

- verify the exact stock input before extraction;
- build Rockbox and the SPYCE Android/native integration once;
- install and read back the APK, `libmisc.so`, `librockbox.so`, broker, and
  other changed files;
- preserve permissions, SELinux labels, partition sizes, and sparse/raw
  equivalence;
- compare every partition with the selected qualified base;
- reject unexpected partition changes;
- make firmware identity independent of the installer platform.

Implemented now:

- `config/build-profiles/` locks the stock receipt, inherited integration base,
  Rockbox revision, SPYCE revision, build command, filenames, and qualification;
- `00_tools/y2_pipeline.py` verifies the locked profile and all hashed inputs;
- the canonical receipt inventories every member and hash in the firmware ZIP;
- the Windows artifact is a byte-preserving copy of that ZIP; and
- the Mac packager receives the same ZIP path and computed source hash.

The remaining refactor is to replace the inherited V84/V92/V93 script-generation
chain with a parameterized canonical image builder.

Exit gate:

- Windows and Mac packagers consume only the canonical manifest and images;
- neither packager edits firmware content;
- a clean rebuild produces the expected hashes.

### Phase 3 - Resume firmware feature development

Status: **paused behind Mac build migration**

Use V93 as the latest development candidate, not as a release baseline.

Before starting V94 or additional features:

1. Reproduce V93 through the Mac-hosted pipeline.
2. Run the V93 physical gate for time persistence, A2DP routing, haptic
   propagation, Centre/Menu behavior, short skip, held seek/release, normal
   boot, Stock boot, playback, sleep/wake, USB, themes, and power-off.
3. Recover and hash the complete microSD evidence.
4. Either accept V93 as the new canonical firmware or record its failures and
   branch the next repair from the exact V93 source.

New Bluetooth, FM, Wi-Fi, UI polish, or updater work must not be combined with
an unresolved V93 runtime repair unless the combined test scope is explicit.

### Phase 4 - Produce the Windows ZIP

Status: **unified V88/V93 packaging implemented; physical qualification remains**

Output shape:

```text
SPYCE-Y2-RBOX-<version>-Windows-InnioasisUpdater.zip
```

Requirements:

- package the canonical firmware in the complete 12-partition SP Flash Tool
  layout expected by InnioasisUpdater 1.1.2;
- retain the exact verified preloader, scatter, partition tables, restore
  images, and build metadata selected by the canonical manifest;
- validate all ZIP members, partition selections, image formats, sizes,
  hashes, and deterministic rebuild behavior;
- keep the Windows updater executable as a separate release asset unless a
  future distribution decision explicitly changes that;
- state clearly that the current Windows updater uses destructive
  `format-download` and erases user data;
- test the final Windows ZIP on hardware and prove stock rollback.

The Windows ZIP is a platform package, not the canonical firmware source.

### Phase 5 - Produce the Mac ROM

Status: **V88 and V93 deterministic offline packaging complete; physical gate pending**

Output name required by the updater:

```text
rom_y2.zip
```

Requirements:

- consume the same canonical firmware manifest as the Windows ZIP;
- convert required Android sparse images to raw without changing expanded
  content;
- add only generic updater support files such as the verified Download Agent
  and locally generated `history.ini`;
- never import firmware payloads from another Y2 ROM;
- validate ZIP CRC, member allowlist, partition fit, raw image hashes, scatter
  mapping, updater model detection, and the exact planned MTKClient writes;
- keep `00_tools/build_y2_mac_rom.py` generic and invoke it through the locked
  build profile and canonical receipt without weakening provenance;
- keep direct updater flashing unsupported while the upstream Y2 gate is off.

Exit gate:

- expanded partition content matches the Windows package/canonical build;
- only container format and updater support files differ;
- the final Mac ROM rebuilds reproducibly and has a published SHA-256.

### Phase 6 - Platform-specific physical qualification

Status: **Windows V88 passed; Mac not started**

Windows and Mac require separate qualification even when firmware content is
equivalent.

Windows gate:

- flash the final Windows ZIP;
- pass the build-specific runtime regression suite;
- restore official stock successfully.

Mac gate:

- create and hash a complete readback before writing;
- inspect the actual manual/updater MTKClient command;
- capture and confirm all 12 scatter-selected downloads, including `MBR`,
  `EBR1`, `EBR2`, `PRELOADER`, `SEC_RO`, and `CACHE`, before any write;
- flash the final `rom_y2.zip` while preserving complete logs;
- pass the same runtime regression suite;
- restore official stock from a documented Mac-capable recovery path;
- repeat through the direct Innioasis Updater only after an upstream version
  enables Y2 and that exact version has been reviewed.

One platform passing does not imply the other passed.

### Phase 7 - Release both platform artifacts

Status: **blocked by Phases 2-6**

Publish one release record containing:

```text
SPYCE release version
stock firmware version and hashes
parent and Rockbox revisions
SPYCE integration revision
canonical firmware manifest hash
Windows ZIP name, size, and SHA-256
Mac rom_y2.zip size and SHA-256
Windows physical-test result
Mac physical-test result
stock rollback results
known limitations
complete corresponding source
```

Release labels must be explicit:

- `Windows supported / Mac unsupported` is valid while Mac qualification is
  pending.
- `Windows beta / Mac beta` is valid only after both platform gates pass.
- Offline validation alone is never described as physical support.

Only after Mac qualification should the project request that the community
updater manifest point its Rockbox-Y2 entry directly at the SPYCEMAGIC release.

## Immediate work order

1. Complete `Y2_MAC_STOCK_RECOVERY_GATE_20260804.md`: read back the physical
   Y2, restore locked official stock on the Mac, reinstall V88, and prove the
   stock restore a second time. No experimental flash precedes this gate.
2. Treat the immutable V88 and V93 build profiles as the current packaging
   baselines and retain their canonical receipts.
3. Complete the parameterized canonical builder so a new stock or Rockbox
   version is introduced through a new profile instead of script copying.
4. Physically qualify V93 runtime behavior on Windows before promoting its
   firmware status.
5. Only then create the next profile for an accepted Innioasis or Rockbox
   update and qualify both platform artifacts independently.

No build, packaging, or monitoring command may trigger a physical flash. Each
physical gate is a separately reviewed manual operation with a verified
readback and rollback package.

## Upstream monitoring and version adoption

A weekly report-only check is installed through the macOS LaunchAgent
`com.spycemagic.y2-upstream-check`. It runs:

```bash
python3 00_tools/check_y2_upstreams.py
```

The report records the Innioasis Y2 support-page label, the Y1-specific Rockbox
branch, official Rockbox stable/master, and the community updater. It writes
ignored local reports under `local-state/upstream-checks/` and never downloads
firmware, changes source, edits a build profile, builds, or flashes.

An observed upstream change is only a review signal. Adoption requires:

1. obtain the candidate from an authoritative source and record its SHA-256;
2. preserve the existing locked profile and create a new profile ID;
3. diff partitions, build Rockbox against the target-specific port, and pass
   offline validation;
4. build the Windows ZIP and Mac ROM from the same canonical ZIP; and
5. run separate Windows and Mac physical qualification and stock rollback.

This check is useful because the relevant pages and branches can change without
an announcement. Automatic upgrading is intentionally prohibited because a new
official Rockbox release is not automatically compatible with the Y1/Y2
Android port, and an Innioasis version label alone does not prove a retrievable
or compatible firmware package.

## Deferred work

The following remain behind source consolidation, build reproducibility, and
platform install safety:

- additional Bluetooth behavior beyond the V93 gate;
- FM radio;
- Wi-Fi;
- new themes and cosmetic polish;
- non-destructive/update-in-place flashing;
- a custom SPYCE desktop flasher; and
- direct public Mac updater enablement.
