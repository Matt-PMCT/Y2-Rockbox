# Mandatory Beta Release Updater and Firmware Package Safety Gate

Date established: 2026-09-01 (Australia/Brisbane)

Status: **MANDATORY REQUIRED READING — RELEASE BLOCKING**

Applies to: every Y2 Rockbox beta, release candidate, hotfix, public tester
build, recovery build, GitHub release asset, updater catalogue change, and
community-mirror input on Windows, macOS, and Linux.

This document must be read before compiling or packaging any build that may be
distributed outside the isolated development workspace. It must be read again
before any release asset, test asset, updater entry, mirror input, or download
link is made public.

No runtime acceptance, old filename, previous-release package shape, matching
hash, successful offline build, or successful development CLI flash can waive
this gate.

## The rule that must never be shortened

There are three separate things to approve:

1. **Runtime approval** — the software behaves correctly after it is installed.
2. **Package approval** — the archive has the intended images, formats,
   metadata, hashes, partition plan, and no unintended payloads.
3. **Installer approval** — the exact released archive, exact updater version,
   exact operating-system path, and exact erase/write mode work safely on a
   physical Y2.

All three must pass independently. Passing one does not prove either of the
others.

The Beta V2 incident happened because runtime approval through a guarded,
state-preserving CLI writer was incorrectly treated as installer approval for
a public updater that erased substantially more state.

## Mandatory release state

The default state of every new firmware artifact is:

```text
NOT FOR PUBLICATION
NOT FOR UPDATER CATALOGUES
NOT FOR COMMUNITY MIRRORS
NOT PHYSICALLY APPROVED OUTSIDE ITS EXACT TEST METHOD
```

Only the integration/release owner may change that state, and only after every
applicable gate in this document has an evidence-backed pass.

## Beta V2 incident: what happened

### 1. What was physically proven

The accepted Beta V2 runtime was installed with the guarded development writer.
That writer:

- did not format the whole eMMC;
- checked the Y2 identity and partition layout;
- wrote only five known targets;
- read back those targets completely; and
- left the stock foundation, partition tables, user files, protected data and
  other device state in place.

The five development targets were:

| Scatter target | Payload | Purpose |
|---|---|---|
| `UBOOT` | `lk.bin` | Little Kernel / early boot stage |
| `BOOTIMG` | `boot.img` | Android kernel and ramdisk |
| `RECOVERY` | `recovery.img` | Recovery kernel and ramdisk |
| `LOGO` | `logo.bin` | Early display images |
| `ANDROID` | `system.img` | Android/Rockbox system partition |

This proved that the runtime worked as an update over a known-good Y2. It did
not prove that the package could rebuild a blank or fully erased Y2.

### 2. Why the first Windows updater installation failed

The public Updater CE Windows Y2 path used SP Flash Tool configuration with:

```text
FormatAll
da-download-all
```

The automatically mirrored Beta V2 archive retained the five-target
development scatter. Windows therefore erased the device and restored only
the five enabled targets. Important erased state was not reconstructed. The
tester reported that the Y2 no longer booted or reached its bootloader.

The core mismatch was:

```text
development plan: preserve everything, replace five targets
public updater: erase everything, then replace five targets
```

The package was suitable only for its guarded update writer. It was unsafe in
the public full-format installer.

### 3. Why the attempted correction also failed

The attempted correction enabled twelve supplied firmware partitions:

- `PRELOADER`
- `MBR`
- `EBR1`
- `UBOOT`
- `BOOTIMG`
- `RECOVERY`
- `SEC_RO`
- `LOGO`
- `EBR2`
- `ANDROID`
- `CACHE`
- `USRDATA`

The corrected archives were deterministic and their payload files matched the
accepted source material. That proved package reproducibility, not a safe
full-device reconstruction.

The Windows installer still performed a whole-device format. The twelve-image
set did not prove restoration or safe regeneration of every erased runtime,
calibration, security, or device-specific region. It also wrote cache,
userdata, preloader and partition-table state that the successful five-target
physical test had deliberately preserved.

The tester then saw the SPYCE animation loop indefinitely while the scroll
wheel and buttons could start music. This means the device had booted far
enough for Android and playback to work. The visible SPYCE loop was Android's
native boot animation, not a bootloader loop.

Beta V2 deliberately kept that boot animation visible until a custom
Rockbox-readiness handshake set `y2.bootanim.titlegate`. After the full-format
installation, that release signal did not complete or its fallback did not
recover. The boot-animation surface therefore stayed above a functioning OS.
The exact missing state or failed handshake stage cannot be proven without the
tester's logs/readback, but the visible failure mechanism is established.

### 4. Why matching bytes were not sufficient

The statement “these are the same runtime bytes that passed on the project
Y2” was true but incomplete. The installation methods changed the result:

```text
same payload + state-preserving writer = accepted runtime
same payload + whole-device erase      = unproven reconstruction
```

An archive is not safe merely because its changed partition is byte-identical
to a physically accepted readback. Erase scope, omitted partitions, image
format, write order, boot-region handling, updater cleanup and first-boot state
are part of the product and require their own validation.

### 5. macOS is not an automatic substitute

Updater CE hands the Y2 archive to the signed Innioasis manufacturer tool on
macOS. Inspection of that tool showed a different MTKClient-based path, but it
can still clean or zero omitted runtime/protected partitions during a full
system-and-boot operation. Its behavior is not equivalent to the guarded
five-target CLI writer and cannot be inferred from Windows results.

A package must pass each updater/platform path separately. A Windows pass does
not approve macOS, and a macOS pass does not approve Windows.

## Known rejected or restricted Beta V2 artifacts

These identities are retained so validators and release reviewers can reject
them. None may be restored to a public release, updater catalogue, mirror,
public prerelease, or public testing link.

| Artifact | SHA-256 | Classification |
|---|---|---|
| Accepted-runtime sparse ZIP previously published as `Y2-Rockbox-Beta-v0.2.0-InnioasisUpdater.zip` | `B9F0A4459B3C3DE0E9F5A6C99EC2F3246492EA065E43FF5996A5BEB0777D026E` | Runtime accepted only through the guarded five-target writer; rejected as a public updater asset |
| First project-owned Updater CE `rom_y2.zip` | `22195AB5EF775585D73929C05B2FED28BB497C150705A91CC484A02308EB2A46` | Offline reproducible; never physically approved through the public updater |
| Community-mirror `rom_y2.zip` that produced the no-boot report | `2F9E8C2C5D6EC1C426B00FE9FE2EDA25C9E5AAC2A11A0D3F5C7DBD6B5CB2302F` | Unsafe; five-target scatter combined with the Windows full-format path |
| Attempted corrected sparse ZIP | `0B75B26955F95AC23B28AD37D6CE5F0E83165A2CD67FA5CA91FF075216C6F1CA` | Failed installer qualification; do not flash or distribute |
| Attempted corrected TEST ONLY Updater CE `rom_y2.zip` | `6ACCB71DAA7ECE7EA25541401002F95EAF8A7AC48DD9E058134F4DAB887F8D46` | Physically failed with the boot-animation surface stuck above a working OS |

The exact official Stock 3.1.7 recovery source is a separate artifact and must
never be confused with a custom beta:

```text
Y2 official Stock 3.1.7-20260601 recovery ZIP
SHA-256 AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306
```

Its platform-specific qualification must still be checked from the current
locked recovery profile before use. An official Stock hash does not approve a
custom package derived from it.

## File types and what they mean

The filename extension alone says nothing about safety.

| File or type | Meaning | Release rule |
|---|---|---|
| `rom_y2.zip` | Canonical filename that Updater CE recognises as a Y2 full firmware input | Treat as capable of destructive full-device installation. Never publish until the exact updater paths have physically passed. Never use this name for a five-target overlay. |
| `Y2-Rockbox-...InnioasisUpdater.zip` | Legacy/previous-release-style firmware archive | Also flashable and dangerous. A familiar Beta V1 name or shape is not evidence of Beta V2 compatibility. |
| Source `.zip` | Source snapshot without flash payloads | Non-flashable only if inspection proves it contains no firmware images, scatter, DA or runnable flasher bundle. Name it clearly as source. |
| `system.img`, `cache.img`, `userdata.img` | Android filesystem images; may be Android sparse or raw | Record the format and decoded raw hash for each. Never silently convert formats. The consuming tool must be tested with the exact format. |
| `boot.img`, `recovery.img` | Kernel/ramdisk images | Include in an update only when deliberately changed or required by the locked five-target contract. Hash and read back completely. |
| `lk.bin`, `logo.bin` | Early boot/display payloads | Include only under an explicitly reviewed update plan. A failure can prevent normal boot or display. |
| `preloader*.bin` | Earliest MediaTek boot component | Must not be included in a normal Rockbox update. Use only in a separately qualified exact Stock recovery workflow, write it last, and require exact device/SoC/board checks. |
| `MBR`, `EBR1`, `EBR2` | Partition layout records | Must not be included or rewritten in a normal Rockbox update. Any change is a new high-risk recovery-class operation. |
| `secro.img` / `SEC_RO` | Security-related vendor partition | Must not be included or rewritten in a normal Rockbox update. |
| `cache.img`, `userdata.img` | Cache and user-data filesystem images | Must not be included in a normal state-preserving beta update. Writing them can erase settings, media state and first-boot assumptions. |
| `PROTECT_F`, `PROTECT_S`, `NVRAM`, `NVDATA`, `EXPDB`, `SECCFG`, `METADATA`, `PARA`, `KEYSTORE` and similar runtime/protected regions | Device-specific, security, calibration, diagnostics or runtime state | Never erase, zero, reset or overwrite as part of a beta update. If an updater cleans omitted partitions, that updater mode is rejected. |
| `MT6582_Android_scatter.txt` | Partition map and enabled-write description used by MediaTek tools | Treat as executable installation policy, not documentation. Validate every enabled flag, address, length, filename and storage region against the exact physical Y2. |
| Download Agent `.bin`, `history.ini`, updater XML | Tool configuration/support files | Their presence may be required by a specific updater, but it proves neither device compatibility nor safe erase/write behavior. Audit the code/config that consumes them. |
| `.json`, `.txt`, `.md`, `.png` | Manifest, checksums, notes and artwork | Normally non-flashable. They must accurately describe current downloadable assets and must be updated or withdrawn atomically with firmware assets. |
| Updater `.exe`, `.dmg` or application bundle | Installer/orchestrator | Must be version-pinned and its real commands audited. A UI label such as “install” does not reveal whether it formats, cleans or preserves the device. |

## Exactly two permitted installation classes

Every candidate must declare one class before it is built. If the class is
ambiguous, stop.

### Class A — state-preserving Rockbox update

Purpose: update a compatible, already-working Y2 with the required Rockbox
runtime changes while preserving the device foundation and user state.

Current proven boundary:

- exact Innioasis Y2 / MT6582 / `eastaeon82_wet_kk` identity checks;
- exact expected partition layout and baseline checks;
- no whole-device format;
- no automatic cleanup of omitted partitions;
- writes limited to `UBOOT`, `BOOTIMG`, `RECOVERY`, `LOGO` and `ANDROID` under
  the existing guarded plan;
- full readback and hash verification of every written target; and
- protected/runtime partitions excluded from every erase and write command.

For a future public update package, the archive should contain only the
payloads the updater is permitted to write, plus its signed/hash-bound manifest
and checksums. Do not include preloader, partition tables, security partitions,
cache or userdata “just in case.” Their presence expands the blast radius if a
tool ignores the intended flags.

The current Updater CE `rom_y2.zip` full-install contract is not an approved
Class A transport. A new guarded updater mode or separate update contract is
required.

### Class B — exact official Stock recovery

Purpose: return a damaged device to the known official Stock baseline.

Rules:

- use the locked, exact official Stock recovery source;
- do not mix custom Beta payloads into the recovery archive;
- use the separately proven guarded recovery plan;
- prohibit unreviewed protected/runtime cleanup;
- verify device identity, partition map, every input hash and every written
  range;
- write boot-region components only when the recovery plan explicitly
  requires them, with preloader last; and
- boot and physically prove Stock before applying any Class A update.

Custom Rockbox plus full recovery in one archive is not currently an approved
installation class. It remains prohibited until an entirely new clean-device
qualification proves every erased region, write, regeneration assumption and
first-boot behavior.

## Content rules for a Class A public update

### Must include

- a machine-readable manifest containing:
  - product and model (`Innioasis Y2`);
  - SoC and board identifiers;
  - required Stock lineage/baseline identity;
  - installation class;
  - explicit `format_all: false` and `clean_omitted_partitions: false` policy;
  - exact updater/writer version;
  - exact target names, regions, offsets and lengths;
  - stored-file SHA-256 and decoded raw-image SHA-256 where applicable;
  - expected complete post-write readback SHA-256;
  - source commit, Rockbox submodule commit and deterministic build identity;
  - release state and physical-evidence references;
- only the payload files explicitly allowed by that manifest;
- complete checksums generated from the final archive bytes;
- a Y2-only refusal guard;
- a baseline/layout mismatch refusal guard;
- a no-format/no-clean enforcement guard;
- complete readback verification; and
- recovery and interruption instructions appropriate to the exact writer.

### Must not include or permit

- `FormatAll`, `format-download`, whole-USER erase, whole-eMMC erase, or an
  equivalent hidden cleanup step;
- `da-download-all` when it implies a preceding destructive format or includes
  targets outside the approved manifest;
- preloader, MBR, EBR1, EBR2, SEC_RO, cache, userdata, protected partitions or
  device-specific state in a normal beta update;
- payloads that are present but supposedly disabled only by a scatter flag;
- a Y1 preloader, Y1 scatter, Y1 payload or model-ambiguous filename;
- mutable `latest` dependencies without a pinned tag, asset identity and hash;
- silent sparse-to-raw or raw-to-sparse conversion;
- an auto-generated mirror package that replaces or edits the accepted scatter;
- a public test release, public prerelease, public issue attachment or public
  cloud link containing an unqualified flash archive;
- updater catalogue exposure before exact-asset physical approval;
- claims that deterministic reproduction or matching payload hashes prove a
  physical installer pass; or
- manifest/checksum files that continue to advertise withdrawn flash assets.

## Mandatory gates before any public beta compile/package

### Gate 0 — read and acknowledge this document

Record:

- this document's Git commit;
- this document's SHA-256 at the time of review;
- reviewer name/agent;
- date and timezone;
- intended installation class; and
- the exact platforms/updaters in release scope.

If that acknowledgement is absent from the release evidence, do not build the
public candidate.

### Gate 1 — define the installer before defining the archive

Document the real end-to-end path:

```text
release URL
-> downloader/catalogue/mirror
-> extracted archive
-> platform-specific updater
-> actual format/erase/clean commands
-> actual write order and ranges
-> readback/verification
-> first boot
```

Audit executable code and effective configuration. Do not infer behavior from
the GUI, README, archive name or scatter alone.

### Gate 2 — freeze source and baseline

- Pin parent and Rockbox commits.
- Pin the accepted input package and official Stock recovery hashes.
- Prove `main` ancestry and the accepted-baseline lock.
- Record every changed file and partition relative to both the last accepted
  beta and official Stock.
- Reject unexplained changes, inherited stale scatter files and mutable inputs.

### Gate 3 — inspect the archive as data and as instructions

- List every member, size, mode and SHA-256.
- Reject duplicate paths, traversal paths, symlinks, unexpected nesting and
  case-collision names.
- Detect sparse versus raw images from bytes, not extensions.
- Validate decoded filesystem/raw hashes.
- Parse the scatter and compare every address/length to the locked Y2 layout.
- Compare enabled targets with actual updater commands.
- Prove that no omitted region is formatted, cleaned, zeroed or reset.
- Prove that no included payload can be written outside its intended range.

### Gate 4 — reproduce and deny known-bad identities

- Build twice in independent output directories.
- Require byte-identical final archives or document and remove every source of
  nondeterminism before proceeding.
- Reject every known-bad hash in this document.
- Generate checksums only after the final filenames and bytes are frozen.
- Validate the exact archive again after any rename, upload or mirror step.

### Gate 5 — dry-run the actual platform paths

For every supported updater/platform:

- capture the resolved erase, format, clean and write plan;
- require the plan to match the declared installation class exactly;
- fail closed if a command cannot be inspected;
- fail closed if omitted partitions may be cleaned;
- fail closed if the updater substitutes another scatter, package or release;
- test interruption handling without touching a real device where possible;
- verify that the updater refuses a wrong model, wrong baseline, wrong layout,
  wrong file format, wrong hash and incomplete archive.

A generic ZIP validator is insufficient. The validator must model the commands
the real updater will execute.

### Gate 6 — physical qualification of the exact distribution path

Each platform/updater combination needs its own result. At minimum:

1. Start from the documented compatible Stock baseline.
2. Record the device state and protected-range evidence required by the current
   recovery policy.
3. Download or stage the exact release candidate through the same path a user
   will use.
4. Verify its final SHA-256 immediately before installation.
5. Run the exact updater version and exact mode intended for users.
6. Capture the updater's effective action log.
7. Require complete readback verification for every written target.
8. Cold boot with no key held and verify the complete boot presentation.
9. Verify Rockbox root, Stock route, Boot Settings, controls, playback,
   sleep/wake, USB lifecycle, microSD/database state and persistence.
10. Power off and cold boot again to expose first-boot-only success.
11. Perform the separately approved recovery exercise when the release plan
    requires it.

Testing payload-equivalent bytes through the guarded CLI does not qualify the
Windows or macOS public updater. Testing a locally rebuilt archive does not
qualify a different GitHub or mirror archive.

### Gate 7 — make publication atomic and catalogue last

Use this order:

1. Prepare non-flash documentation and source privately/local-only.
2. Put the exact flash candidate somewhere access-controlled for named testers;
   do not use a public prerelease.
3. Physically qualify that exact hash through every claimed updater/platform.
4. Create the public release with immutable checksums and manifest.
5. Re-download every public asset and verify its server-side size/digest.
6. Add the updater catalogue entry only after the release asset is verified.
7. Enable any community mirror only after confirming it copies bytes without
   regenerating the package or scatter.
8. Re-download from the final catalogue/mirror path and verify again.
9. Publish announcements last.

If any flash asset is withdrawn, remove or correct its manifest/checksum
references, updater catalogue entries, mirror copies and announcement links in
the same containment operation.

### Gate 8 — release sign-off

The release record must answer all of these with evidence, not assumptions:

- Which installation class is this?
- Which exact archive hash was tested?
- Which exact updater version and OS were tested?
- Does any step format, erase, clean or zero more than the approved targets?
- Which partitions are written, in what order and to what regions?
- Which partitions and device state are explicitly preserved?
- Are image formats correct for each consuming tool?
- Did the exact distribution download pass on physical hardware?
- Did first and second cold boots pass?
- Did Stock recovery remain available and proven?
- Are catalogue and mirror outputs byte-identical to the accepted asset?
- Is every failed and superseded hash blocked from publication?

Any missing answer means **RELEASE BLOCKED**.

## Immediate stop conditions

Stop the build, test or publication immediately if:

- `FormatAll`, whole-device erase or protected-partition cleanup appears in a
  custom beta path;
- the archive is being repurposed for a different updater than the one that
  physically passed;
- an updater/platform path cannot reveal its actual commands;
- an auto-mirror rebuilds instead of copying the accepted bytes;
- scatter targets do not match actual updater writes;
- a package contains dangerous unused payloads;
- a file format is inferred from its name rather than inspected;
- a required hash, baseline, source commit, readback or physical result is
  missing;
- the device boots differently after first-install versus second boot;
- the screen appears stuck even if sound or controls work behind it;
- a tester reports a no-boot, boot loop, permanent animation, missing UI,
  unexpected reset or data loss; or
- a release asset becomes public before qualification is complete.

After a stop condition, withdraw every accessible flash copy first. Diagnose
offline second. Do not publish a guessed correction merely because it builds
reproducibly.

## Required release acknowledgement template

Copy this into the release evidence and complete every field:

```text
Beta release:
Candidate source commit:
Rockbox submodule commit:
Safety-gate document commit:
Safety-gate document SHA-256:
Read by:
Read date/timezone:
Installation class: Class A update / Class B exact Stock recovery
Exact archive filename:
Exact archive size:
Exact archive SHA-256:
Updater + exact version:
Operating system + version:
Actual format/erase/clean plan reviewed:
Actual ordered write plan reviewed:
Protected/runtime regions preserved:
Offline validator result:
Exact distribution-path physical result:
First cold boot result:
Second cold boot result:
Recovery result:
Catalogue download hash:
Mirror download hash or NOT ENABLED:
Known-bad hash denylist checked:
Release owner approval:
```

No blank field may be interpreted as a pass.

## Current Beta V2 containment

As of 2026-09-01:

- both project-owned Beta V2 flash ZIPs are withdrawn;
- the public TEST ONLY release and tag are deleted;
- the earlier Updater CE catalogue PR is closed and its branch deleted;
- the community-mirror Beta V2 archive remains subject to urgent deletion
  request `y1-community/rockbox-y2-rom#1`; and
- emergency Updater CE PR `y1-community/Innioasis-Updater#44` removes the Y2
  Rockbox catalogue entry while the installer is unsafe.

Until both upstream containment actions land, Updater CE must be considered an
unsafe source for Rockbox Y2 Beta V2.

## Safe route toward the fix

The preferred fix is not another larger `rom_y2.zip`. It is a guarded,
state-preserving public update mode that reproduces the successful development
writer's safety boundary.

Work should proceed in this order:

1. Keep all Beta V2 flash assets and catalogue entries offline.
2. Add the rejected hashes above to automatic release validation.
3. Capture and model the exact Windows and macOS erase/write behavior.
4. Design a Class A package that contains only approved update payloads.
5. Modify the public updater paths to enforce no-format, no-clean, Y2 identity,
   baseline/layout, range, hash and complete-readback guards.
6. Keep exact official Stock recovery as a separate Class B operation.
7. Add an independent bounded boot-animation fail-open so a broken readiness
   handshake cannot cover a working UI indefinitely.
8. Pass offline negative tests and interruption simulations.
9. Physically test the exact Windows distribution path from known Stock.
10. Physically test the exact macOS distribution path separately.
11. Re-test recovery, first/second cold boot and the full Beta regression.
12. Publish the exact accepted asset, then catalogue, then mirror, then public
    announcements.

Beta V2 remains installer-blocked until that sequence is complete.
