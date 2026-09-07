# P20 Beta V2.5 Stage 1 V3 — Stock 3.2.0 First-Boot Repair Handoff

Date: 2026-09-07 (Australia/Sydney)

Status: **PHYSICAL PASS — STAGE 1 CLOSED**

Publication: **BLOCKED**

FM integration: **AUTHORIZED OFFLINE; physical qualification remains separate**

## Final outcome

Stage 1 V3 R2 passed the guarded five-target write and complete readback, then
passed two clean cold boots to Rockbox in 28 seconds without upper artifacts.
Screen timeout, Centre wake, Power sleep/wake, playback, navigation, seeking,
volume long-hold, Centre context menu, USB storage on/off and return, Stock
routing and return to Rockbox all passed. SD evidence was recovered and the
independent Windows evidence review reported:

`PASS — STAGE 1 CLOSED; FM STAGE 2 MAY PROCEED OFFLINE`

Windows report:

`build-intermediates/beta-v2.5-stock-3.2.0-baseline-v3/physical-pass-20260907-sd-evidence/WINDOWS_V3_R2_PHYSICAL_RESULT_REVIEW.md`

The Y2 was left normally powered off and unplugged. The SD card was removed,
copied on Mac and safely unmounted.

Stage 1 V2 proved that accepted Beta V2 can run on the official Stock 3.2.0
filesystem. Its guarded write and complete readback passed for all five target
partitions. The first post-write boot visibly failed, but the SD/ADB evidence
proved Rockbox had actually reached its root UI behind the SPYCE animation. A
second cold boot reached Rockbox normally in 28 seconds with no artifacts.

The remaining fault is therefore a first-boot presentation timing problem, not
a Stock 3.2.0 kernel, filesystem, Rockbox core, or flash-layout incompatibility.

## V2 physical evidence and root cause

Failed first-boot ID:

`380e48ea-b81e-4966-ad07-d6d947599807`

Successful second-boot ID:

`f1eaa511-1fa2-49ec-8bbf-cc0516aa16be`

Preserved evidence:

`build-intermediates/beta-v2.5-stock-3.2.0-baseline-v2/physical-attempt-1-sd-evidence/`

Important observations:

- the failed boot route was accepted and dispatched for its current boot ID;
- native Rockbox published its first frame, title-ready state and root-ready
  state behind the animation;
- the title-ready SharedPreferences record exists at
  `/data/data/org.rockbox/shared_prefs/y2_boot_title_ready_ipc.xml` and contains
  protocol `3`, current boot ID, route `rockbox`, and title-ready `1`;
- Stock 3.2.0 can hold or reject Android's command-line `content query` while
  PackageManager/framework startup is not ready;
- a separate slow boot captured repeated `Attempt to launch content provider
  before system ready`, followed by query timeouts;
- the failed boot's internal presentation log stopped after its header and its
  SD export was zero bytes, so synchronous provider and SD operations were both
  treated as unsafe presentation-path dependencies;
- the second boot's provider query eventually succeeded and released the
  animation, explaining why the retry reached Rockbox in 28 seconds.

## V3 repair

V3 starts from the exact physically exercised Stage 1 V2 package. It changes
only `sbin/y2v40routeguard.sh` inside `boot.img` and `recovery.img`.

The replacement guard:

- never launches `/system/bin/content`;
- directly reads the same app-published title-ready record as root;
- accepts it only when protocol, current boot ID, Rockbox route and title-ready
  state all match;
- rejects stale records from earlier boots;
- uses actual `/proc/uptime` elapsed seconds;
- at 45 seconds, releases presentation from current-boot Rockbox dispatch
  without calling any Android service, so a framework command cannot strand
  the animation;
- moves SD export completely off the presentation critical path;
- allows only one asynchronous SD exporter at a time;
- writes a temporary SD file, renames it only after a complete copy, and
  removes the temporary file if rename fails;
- preserves the accepted persistent system-broker ready/poll lifecycle after
  presentation release.

The Stock/settings presentation branch remains the accepted Beta V2 behavior.
The Rockbox critical path before title release now contains no synchronous
Android service or SD-card operation.

## Locked V3 R2 candidate

Package:

`build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-baseline-v3-TEST.zip`

SHA-256:

`38269ad1e8788c3223ffeec2c5375b092335a76cf5b89a5bc4fd6404d887cd36`

Supporting identities:

- Stage 1 V2 physical base:
  `f3b64cafa50b14e6e63090974738ee8f66f0d060c1d9cb0fff2b4ee67a5cc1f5`
- sparse `system.img`, exact V2 bytes:
  `6dd013b90be3f3ee2c8b5d109f37dbd513c2b68e1ce0fbc72c827c4551bd4098`
- decoded Android image:
  `bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1`
- replacement guard:
  `bf512399d2c2b29915963a2992c6e45327b2f34238cf8605637c16b0c1acca15`
- candidate boot image:
  `489d3aee901b7d413e9b3050e5da0f72ebe68943c61ad0fecc7ed6c987db161d`
- candidate recovery image:
  `7bdab079ea40525b03b1264bfba975c35539a2dbd83e308b9a0f12fe104154f2`
- writer manifest:
  `4e15f2722aa9a9793f79d9a93ed23a1cb7b39be11a187a6691050a70ac6378a4`
- offline writer binding:
  `e43bc25261368ae6795b7f3e4a31755003c5bb0b9d1d6057e6c037ca6142d55f`
- execution wrapper:
  `266ed624b489ff45338c98ff658da96bab30803e3a0c4f9b7d39cde776f294e4`
- Stock 3.2.0 table references:
  `646aab0f9350cbd86c0dabe93233fb3ebef598674a5977d2819f7640e1981a66`

## Mac offline qualification

- deterministic rebuild: byte-for-byte PASS
- outer ZIP hash, CRC, inventory and order: PASS
- internal checksums and manifest identities: PASS
- candidate delta from physical V2: only boot, recovery and metadata
- boot/recovery ramdisk delta: only `sbin/y2v40routeguard.sh`
- kernels, second stage, DT and MTK wrappers outside length metadata: unchanged
- LK, logo, scatter and Stock 3.2.0 system: exact V2 bytes
- accepted Beta V2 APK/native runtime: inherited exact V2 bytes
- shell syntax: PASS
- direct current-boot title-ready simulation: PASS
- stale boot-ID rejection simulation: PASS
- 45-second current-boot hard-bound simulation: PASS
- blocking content-client absence: PASS
- single asynchronous atomic SD export simulation: PASS
- Stock 3.2.0 `/system/bin/cp`, `mv`, and `grep`: toolbox-backed and present
- inherited Stage 1 V2 full filesystem/e2fsck qualification: PASS
- guarded execution plan before device connection: PASS
- package permits exactly UBOOT, BOOTIMG, RECOVERY, LOGO and ANDROID
- MBR/EBR probes are read-only; all five targets receive full readback
- PRELOADER, tables, SEC_RO, CACHE, USRDATA and protected/stateful data absent
- whole-user erase, format, Firmware Upgrade and automatic retry blocked
- device accessed during V3 offline work: NO

## Windows delegation

A session-only, key-only SSH connection was established to
`LAPTOP-DIMQMHB3` as `SPYCE`. Windows showed no updater, ADB, fastboot, Flash
Tool, MediaTek or Y2 process before review. The first independent review proved
both package identities, CRCs, member deltas, safety manifest, and guard-only
boot/recovery ramdisk changes. It also identified the synchronous SD/fallback
edge cases addressed in R2.

R2 was transferred to a separate folder with hash verification:

`C:\Rbox Y2 Windows\BETA-V2.5-STAGE1-V3-R2-OFFLINE`

The prior Windows folder is preserved as superseded evidence. Windows first
passed the package, partition allowlist, exact system image, and guard-only
boot/recovery delta, then stopped because the earlier Mac physical
compatibility capture had not been supplied. That evidence was transferred
directly over the session-only SSH link and independently reviewed.

Windows recomputed all eight preserved raw-evidence hashes, correlated the
current boot ID with the direct readiness XML and successful route/presentation
logs, confirmed the Stock 3.2.0 toolbox links, rechecked the frozen candidate,
and reported:

`PASS FOR MAC PHYSICAL TEST`

Windows result:

`build-intermediates/beta-v2.5-stock-3.2.0-baseline-v3/WINDOWS_CODEX_EVIDENCE_ADDENDUM.md`

SHA-256:

`83a738efb1de35c6a0dc0a7cfba6094a11443d2282e48ec872cfa10ae7cfae93`

The Windows review was offline only and does not authorize publication or a
Windows physical operation.

## Guarded physical entry point

Use the pinned Python 3.10 updater runtime. Python 3.14 cannot load the pinned
Updater bytecode and is not an approved substitute.

Offline boundary:

```sh
cd '/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P20-beta-v2-5-fm'
../../y2-rbox-toolchains/innioasis-readback-venv/bin/python -B \
  00_tools/run_y2_beta_v25_stock_320_baseline_v3_guarded_flash.py --offline
```

Physical execution, only after the Windows R2 result is accepted:

```sh
../../y2-rbox-toolchains/innioasis-readback-venv/bin/python -B \
  00_tools/run_y2_beta_v25_stock_320_baseline_v3_guarded_flash.py --execute
```

The operator must perform one physical action at a time. Any process exit,
identity mismatch, probe failure, unexpected target, timeout, write/readback
failure, or automatic retry cancels connection authority.

## Physical test order

1. With the Y2 unplugged, SD inserted and fully powered off, start the guarded
   writer and stop at its live USB wait.
2. Connect once without pressing buttons.
3. Require exact CID/storage identity, three table probes, all five writes and
   all five complete readbacks to pass naturally.
4. Unplug only after explicit completion.
5. Pinhole once while unplugged, then perform the first no-button cold boot.
6. Require a clean animation-to-Rockbox handoff within 30 seconds. The
   45-second hard bound is a safety escape, not an acceptance pass.
7. Verify no upper artifacts, screen timeout, Centre wake and Power sleep/wake.
8. Power off normally and perform a second no-button cold boot under the same
   30-second/no-artifact gate.
9. Recover and review the SD presentation log before broader playback, USB and
   Stock/Boot Settings regression testing.

Do not test or add Rockbox FM until this entire Stage 1 baseline is accepted.

## Current physical state

Last observed: Stage 1 V3 R2 passed and the Y2 was shut down normally. It is
powered off and unplugged. The SD card is physically in the Mac but safely
unmounted. No firmware operation is active.

## Release boundary

V3 remains local qualification material. Do not upload, rename as a release,
catalogue, announce, or publish it. Its pass authorized isolated FM Stage 2
development only.
