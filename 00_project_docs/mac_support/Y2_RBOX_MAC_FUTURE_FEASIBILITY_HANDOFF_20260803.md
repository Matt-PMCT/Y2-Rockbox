# Y2-RBOX Mac Future Feasibility Handoff

Date: 2026-08-03  
Updated: 2026-08-04

## 2026-08-04 Windows project audit result

Assessment: **Yes for a self-contained Mac-hosted offline workflow; physical
Mac support remains unqualified.** Firmware packaging, the Rockbox Android
compile, and the system-image build now run from Apple Silicon macOS. Native Mac
tools handle orchestration and validation, while a pinned Linux/amd64 container
supplies the legacy Java/Android SDK/NDK and filesystem-image toolchain.

The exact V93 parent and Rockbox revisions are now checked out on the Mac
integration branch. Local inputs, Git bundles, the pinned toolchain image, and
qualified Windows evidence have also been preserved locally, so the former
Windows/Plex workspace is no longer required for ordinary development.

The complete audit and phased implementation plan is:
`Y2_CROSS_PLATFORM_DEVELOPMENT_ROADMAP_20260804.md`

## Task for the next agent

Determine whether the complete SPYCE Y2-RBOX project can be developed,
built, packaged, tested, and released from a Mac without relying on a Windows
or WSL development machine.

Do not flash a Y2 or publish anything while performing this assessment.

## Project goal

SPYCE Y2-RBOX combines three separately maintainable parts:

```text
Y2 stock firmware + Rockbox build + SPYCE integration changes
                              |
                              v
                 Windows and Mac packages
```

The long-term goal is to be able to update either the stock firmware or
Rockbox, apply the SPYCE boot/configuration changes, and produce both platform
packages from the same tested build.

The SPYCEMAGIC project must remain the source of truth. Community updater
repositories are installation tools or packaging references, not the source
of the firmware.

## Current Mac workspace

This workspace already contains:

```text
artifacts/windows-release-v0.1.0-beta/
artifacts/mac-v88-owned/
artifacts/stock-recovery-reference/
downloads/Innioasis.Updater.for.Mac.dmg
00_tools/build_y2_mac_rom.py
upstream/Innioasis-Updater/
```

Important documents:

```text
SPYCE_Y2_RBOX_ARCHITECTURE.md
Y2_MAC_FLASH_NEXT_STEPS_20260731.md
Y2_MAC_SUPPORT_CODEX_HANDOFF_20260731.md
```

The complete corresponding source for Beta v0.1.0 is stored in:

```text
artifacts/windows-release-v0.1.0-beta/Y2-Rockbox-Beta-v0.1.0-Source.zip
```

Much of its historical build automation is named `*_wsl.sh`. This is the main
area that must be assessed and, if practical, replaced with native macOS build
instructions or platform-neutral tooling.

## Proven on this Mac

- The released V88 Windows firmware is present and hash-verified.
- A project-owned Mac package has been created entirely from that release.
- `system.img`, `cache.img`, and `userdata.img` are converted from sparse to raw.
- The Mac package passes ZIP, image-size, partition-fit, and offline updater
  validation.
- The Mac packaging script runs with native macOS Python and `simg2img`.

Current Mac package:

```text
artifacts/mac-v88-owned/rom_y2.zip
SHA-256: C315B43A6212A7E5EFB366C4546867EBF225E3B1FE10013C8DAE1723F4D74558
```

No physical Mac flash or stock rollback has been proven.

## External updater clarification received 2026-08-04

Ryan Specter clarified the present and planned Mac updater behavior:

- Direct Y2 flashing inside Innioasis Updater on Mac is a future feature.
- The current public updater hands Y2 users to a separate manual flashing tool
  that already uses MTKClient.
- The planned direct path should support both custom and official-stock
  firmware through the same MTKClient back end.
- Ryan has not tested the updater on Mac hardware because he currently has no
  working Mac. His Windows/Linux results do not prove the Mac route.
- MTKClient generally prefers raw images. The current project candidate already
  uses raw `system.img`, `cache.img`, and `userdata.img`.
- The community updater can link directly to SPYCEMAGIC GitHub releases by
  changing the Rockbox-Y2 entry in `slidia_manifest.xml`. Another ROM repository
  does not need to become the project's source of truth.

Ryan's approximate MTKClient command writes six partitions:

```text
logo, uboot, bootimg, recovery, android, usrdata
```

The original local offline validation identified nine firmware payload writes:

```text
PRELOADER (boot1), UBOOT, BOOTIMG, RECOVERY, SEC_RO, LOGO, ANDROID, CACHE, USRDATA
```

Inspection of installed InnioasisUpdater 1.1.7 resolves the offline mismatch:
its LEGACY flow selects nine firmware payload partitions plus the `MBR`, `EBR1`,
and `EBR2` partition-table images, for 12 downloads. It preserves protected
partitions and writes preloader last. The exact live plan still must be captured
and stopped before the first physical write. Treat package readiness and
flash-path proof as separate issues.

## Questions the assessment must answer

1. Can the Rockbox Android APK be built natively on Apple Silicon macOS?
2. Can the Y2 Android system image be unpacked, modified, rebuilt, and
   validated natively on macOS?
3. Can all WSL-specific scripts be ported to macOS or replaced with Python or
   portable shell scripts?
4. Are any required tools Windows-only, x86-only, or dependent on an old
   Android toolchain that will not run on current macOS?
5. Can new stock firmware versions be imported and transformed safely on Mac?
6. Can new Rockbox revisions be integrated and reproduced on Mac?
7. Can the same canonical build generate both the Windows/SP Flash Tool package
   and the Mac/MTKClient `rom_y2.zip`?
8. Can all existing offline validators and release-assembly tools run on Mac?
9. What files or build inputs from the original development workspace are
   missing from this Mac?
10. Which parts require a Linux virtual machine, container, or remote build if
    native macOS support is impractical?
11. Which future updater version or commit actually enables direct Y2 flashing
    on Mac, and does it pass a physical custom-flash and stock-rollback test?
12. Does the live tool reproduce the inspected 12-download plan: the original
    nine payloads plus `MBR`, `EBR1`, and `EBR2`?

## Safety and scope

- Read and inspect files first.
- Work from copies when extracting large source or firmware archives.
- Do not alter the canonical V88 release artifacts.
- Do not enable the updater's blocked Y2 MTKClient path.
- Do not connect or flash a physical Y2 during the feasibility assessment.
- Do not publish releases or change the public updater manifest.

## Expected handoff result

Produce a short report containing:

- `Yes`, `Partly`, or `No` for full Mac-based development;
- which stages already work on Mac;
- which stages do not yet work and why;
- missing tools or source inputs;
- the smallest practical migration plan;
- whether a Linux virtual machine or container is still required; and
- the exact next safe implementation step.
