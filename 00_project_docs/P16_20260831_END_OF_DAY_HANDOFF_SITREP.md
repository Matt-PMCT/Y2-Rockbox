# P16 Stock Rollback and Recovery — End-of-Day Handoff SITREP

Date: 2026-08-31 (Australia/Brisbane)

Completion date: 2026-09-01

Status: **physical pass; P16 accepted for Beta V2**

Final device state: **Rockbox root, unplugged, Rockbox saved as normal boot**

## Identity

- Worktree:
  `/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P15-stock-rollback-recovery`
- Branch: `beta2/15-stock-rollback-recovery`
- Physical-test source HEAD: `7720cab1ce9e478a424ad75b5625bd19e69640ad`
  (`Add P16 end-of-day recovery handoff`)
- Accepted `main` baseline: `f24999288f5d6968a2d49747a7395258fe54afdd`
- Rockbox submodule: `4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab`
- Exact accepted P15 runtime package:
  `build-intermediates/beta2-p15-stock-overlay-regression-v3-active-usb-suppression-test.zip`
- Accepted P15 package SHA-256:
  `d6c9319550b681db007ca0bd86f0ae4fa998b8b54e57db0d66796deb87983ba5`
- Current P16 V2 control package:
  `build-intermediates/beta2-p16-stock-rollback-recovery-v2-control-test.zip`
- P16 V2 package SHA-256:
  `52c3b0a6c18f64505266a91340f3dacc08140c801ad69c33575996be7fb2d6bc`
- V2 rebuilt byte-identically twice and passed focused validation `16/16` with
  `device_accessed: false`.

## P16 purpose and pass requirement

P16 proves that a user can safely return the Y2 to official Stock 3.1.7 and
then restore the exact accepted P15 Rockbox runtime without losing the recovery
path or damaging device-specific protected data.

The remaining proof must isolate each installer from normal operating-system
writes. A protected snapshot taken immediately before an installer and another
taken immediately after it, with no intervening boot, must be byte-identical
for `PROTECT_F`, `PROTECT_S`, and `EXPDB`. Immutable MBR/EBR/security sentinels
must also remain identical. Runtime-dependent Android content is deliberately
not an immutable sentinel.

After the isolated installer proof, the accepted runtime still requires the
complete Rockbox, Stock, Boot Settings, sleep/wake, playback, and USB route
regression before P16 can pass.

## Completed work and results

### 1. Initial protected snapshot — passed

- Read-only capture completed with zero writes, erases, formats, or resets.
- Private report:
  `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox/local-inputs/device-recovery/20260831-201059-protected-range-diagnostic/diagnostic-report.json`
- All three 10 MiB protected ranges and all required sentinels were captured.

### 2. Guarded official Stock 3.1.7 rollback — passed

- Exact Y2/eMMC identity passed.
- All 12 intended Stock targets were written and verified.
- Completed with `STEP:DONE` and `PROGRESS:100`.
- Protected auxiliary resets were suppressed.
- No protected-range overlap, whole-user format, or unintended userdata write
  occurred.

### 3. Immediate post-Stock protected snapshot — passed byte-identically

- Private report:
  `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox/local-inputs/device-recovery/20260831-201536-protected-range-diagnostic/diagnostic-report.json`
- Compared with the initial snapshot before Stock was booted.
- `PROTECT_F`, `PROTECT_S`, `EXPDB`, and immutable sentinels were all
  byte-identical.
- This proves the guarded official Stock writer itself preserved the protected
  evidence.

### 4. Official Stock physical regression — passed

- Official Stock UI booted and completed its media scan.
- SD music played through the Y2 speakers.
- Play/Pause and Next worked.
- Dedicated side volume keys worked. Wheel volume is not supported by Stock and
  was accepted as normal Stock behaviour.
- Short-Power sleep kept playback active; wake returned normally.
- USB Storage screen was clean.
- Enabling USB mounted both internal storage and `SD_CARD` on the Mac.
- Both volumes were safely ejected before USB Storage was disabled.
- Normal media scan and clean Stock root return followed.
- Cable unplug was clean.
- Stock powered off and cold-booted back to Stock successfully.

### 5. First exact accepted P15 reinstall — passed writer verification

- Five intended partitions only: UBOOT, BOOTIMG, RECOVERY, LOGO, and ANDROID.
- Exact Y2/eMMC identity, partition-table probes, payload hashes, and all five
  full post-write readbacks passed.
- The full 820 MiB Android readback matched the accepted image.
- Completed with `STEP:DONE`, `PROGRESS:100`, and exit code 0.
- No protected-range overlap, auxiliary reset, preloader write, userdata write,
  or whole-user erase occurred.

### 6. Post-reinstall snapshot — capture passed; old comparison failed

- The first two connection attempts entered Preloader rather than BROM. They
  were stopped without reading or changing device data.
- After a pinhole reset, the read-only capture completed successfully.
- Private report:
  `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox/local-inputs/device-recovery/20260831-210137-protected-range-diagnostic/diagnostic-report.json`
- Immutable MBR/EBR/security sentinels remained byte-identical.
- All three protected-range hashes differed from the earlier snapshots by
  small amounts.

This does **not** isolate a writer fault. The earlier post-Stock snapshot was
taken before Stock booted, while this snapshot was taken after the complete
Stock UI/media/playback/USB regression and the accepted reinstall. The most
likely source is normal Stock runtime metadata written during the physical
regression, but there was no snapshot immediately after Stock testing and
immediately before the accepted reinstall to prove that attribution.

The original cross-runtime comparison requirement was therefore too broad: it
mixed normal OS activity with installer preservation. P16 remains open and the
accepted installer must now be tested in isolation.

## Current isolated accepted-installer test

The `20260831-210137` snapshot is the valid immediate baseline for an isolated
repeat of the exact accepted P15 installer. Nothing has booted since that
snapshot.

Two retry connections were attempted tonight:

1. The guarded installer reached BROM and began legacy DA setup, then failed at
   stage-two DRAM configuration with
   `struct.error: unpack requires a buffer of 4 bytes`.
2. The Y2 was unplugged, pinhole-reset, and retried. It failed at the same DA
   setup point.

Both attempts failed with `CONNECTION_FAILED` **before any partition write
started**. The `20260831-210137` snapshot therefore remains a valid immediate
pre-installer baseline. The repeated failure is specific to forcing this writer
through BROM; the writer explicitly accepts both BROM and normal Preloader, and
the earlier successful accepted reinstall used the supported connection path.

## Exact morning resume point

Do not boot the Y2 before resuming the isolated proof.

1. Keep the Y2 unplugged and press the pinhole reset once to clear the failed
   loader state.
2. Arm:
   `python3 -B 00_tools/run_y2_beta2_p16_accepted_runtime_v1_guarded_flash.py --execute`
3. Connect the powered-off Y2 **without holding volume buttons**, allowing the
   writer to use normal Preloader mode.
4. Require exact Y2/eMMC identity, all five writes, five full readbacks,
   `STEP:DONE`, `PROGRESS:100`, and exit code 0.
5. Do not boot after the writer. Unplug and capture another read-only protected
   snapshot.
6. Compare that new snapshot directly with
   `20260831-210137-protected-range-diagnostic/diagnostic-report.json`.
7. The isolated accepted-installer proof passes only if all three protected
   ranges and immutable sentinels are byte-identical.
8. Only after that pass, run the final accepted-runtime physical regression:
   no-button Rockbox, clean boot/root and sleep/wake, playback, full Rockbox USB
   lifecycle, Volume-Up Stock isolation and USB, and Volume-Down Boot Settings
   route/save persistence.

Run the physical sequence one operator-confirmed step at a time. Do not merge,
mark P16 passed, or start P17 until every remaining item passes.

## 2026-09-01 completion result

Every remaining item passed.

- The exact accepted-runtime writer completed all five writes and all five full
  readbacks with exact Y2/eMMC identity, `STEP:DONE`, `PROGRESS:100`, and exit
  code 0. The full ANDROID readback matched the accepted image.
- The immediate post-writer read-only snapshot compared directly with the
  `20260831-210137` immediate pre-writer baseline. The comparator exited 0 with
  `pass-byte-identical-protected-ranges`; all three protected ranges and every
  immutable sentinel were byte-identical.
- The protected reader intentionally performs no reset and leaves the device
  in a DA/loader session. A Power boot attempted directly from that state was
  not treated as a cold-boot gate. After cable removal and one physical pinhole
  reset, the valid runtime regression began and passed.
- No-button Rockbox reached clean responsive root in 28 seconds. Animation,
  title, sleep/wake, timeout sleep, playback, volume, track skip and the full
  Rockbox USB lifecycle passed.
- Volume-Up Stock and its complete USB enable/eject/disable/unplug lifecycle
  passed cleanly.
- Three consecutive Volume-Down Boot Settings cold boots passed. Saved Stock
  and saved Rockbox dispatch passed, final sleep/wake passed, and Rockbox was
  left selected.
- The known imperfect power-down animation was observed and remains explicitly
  deferred to Beta V3.

Public evidence is recorded in
`Progress logs/p16-v2-physical-pass/evidence-summary.md`. Device-unique reports
remain private under ignored `local-inputs`. P16 may now be merged and P17 may
begin.

## Tooling notes

- Protected snapshot:
  `00_tools/run_y2_beta2_p16_protected_snapshot_v1.py`
- Corrected comparator:
  `00_tools/compare_y2_beta2_p16_protected_snapshots.py`
- Guarded Stock rollback:
  `00_tools/run_y2_beta2_p16_stock_v1_guarded_flash.py`
- Guarded accepted-runtime reinstall:
  `00_tools/run_y2_beta2_p16_accepted_runtime_v1_guarded_flash.py`
- Private protected evidence stays under ignored `local-inputs` and must never
  be committed or published.
