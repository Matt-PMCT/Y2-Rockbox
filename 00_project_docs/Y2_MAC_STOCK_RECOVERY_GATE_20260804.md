# Y2 Mac Stock Recovery Gate

Created: 2026-08-04 13:32:45 AEST (+1000)
Status: Gates A and B passed; Gate C safe V88 reinstall preflight in progress

## Current Gate State

- Physical Gate A — calibrated readback and repeated BROM detection: **passed**
- Physical Gate B — first official-stock Mac restore: **passed after exact
  protected-range recovery, full readback, and complete stock regression**
- Physical Gate C — V88 reinstall and repeated stock restore: **offline safe
  launch-path preflight in progress; no Gate C device write started**

## Gate Authority

No V93 or later experimental firmware may be flashed until this gate passes on
the physical Y2. A build is recoverable only after the same Mac, cable, updater,
official stock package, BROM connection procedure, and stock boot have been
proved together.

This gate does not claim recovery from failed eMMC hardware or a device that
cannot enter MediaTek BROM.

## Locked Recovery Artifacts

Profile:

```text
config/build-profiles/y2-stock-3-1-7-recovery.json
```

Official stock source and unchanged Windows recovery ZIP:

```text
SHA-256: AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306
```

Mac stock recovery ROM:

```text
dist/y2-stock-3-1-7-recovery/mac/rom_y2.zip
SHA-256: DD4FE73D2417C26AE55069AAABC9C71DE2E4AE5AF85EB4FDCA34627F34630F3B
```

Original Innioasis archive retained as an independent source receipt:

```text
local-inputs/recovery/y2_v3.1.7-20260601.rar
SHA-256: 55BDFDE4DC034C945699DFF47FB6C0E7BA132687C4FFDFD58F0DCC12499CD46D
```

Rebuild and verify offline:

```bash
python3 00_tools/y2_pipeline.py all --profile y2-stock-3-1-7-recovery
python3 00_tools/verify_y2_stock_recovery.py
```

The verifier must report `offline-pass-physical-rollback-required`.

## Recovery Model

The official MT6582 scatter selects 12 downloads. Inspection of installed,
notarized InnioasisUpdater 1.1.7 shows that its macOS LEGACY path uses Download
Only semantics, writes the partition-table images in scatter order, preserves
protected partitions not covered by the package, and moves preloader to the end.

Expected live write order:

```text
MBR, EBR1, UBOOT, BOOTIMG, RECOVERY, SEC_RO, LOGO, EBR2,
ANDROID, CACHE, USRDATA, PRELOADER (EMMC_BOOT_1)
```

This is nine firmware payload partitions plus `MBR`, `EBR1`, and `EBR2`. The
exact live plan must be captured and compared with this list before approving
the first physical write.

The package intentionally contains no device-unique NVRAM, PROTECT_F, or
PROTECT_S data. The installed updater's otherwise-hidden runtime-reset path
would erase protected data. The first attempted separately guarded launcher did
not propagate its monkey patches into the spawned flash child and is retired.
A readback remains mandatory so those values exist locally if a later failure
reaches outside the intended download set.

## Physical Gate A - Readback Only

Do not begin with a write.

1. Back up all user-accessible music, themes, configuration, and microSD data.
2. Connect the Mac to power and use a known data-capable cable without a hub.
3. Verify InnioasisUpdater is version 1.1.7, accepted by Gatekeeper, and still
   has Team ID `B3CB9YD44P`.
4. Select the locked stock recovery package and run the updater's readback test.
5. Save its output directory outside `dist/` under a private dated recovery
   directory. Do not publish it: NVRAM and PROTECT data are device-unique.
6. Require a completed manifest and hashes for boot regions, the user-area
   partition-table head, NVRAM, PROTECT_F, PROTECT_S, and all other captured
   partitions/samples.
7. Power the Y2 off, repeat BROM detection once, and stop without writing.

Gate A passes only when both readback and repeat detection complete with full
logs and the readback manifest is copied and independently hashed.

## Physical Gate B - Known Stock Restore

Perform this only with explicit approval after Gate A passes.

**Historical incident restriction:** do not reuse
`Launch Qualified Y2 Stock Restore.command`. Its in-process guard did not apply
inside the spawned flash child. The protected-range recovery and stock
regression recorded below subsequently passed and closed Gate B.

1. Re-run the offline verifier immediately before opening the qualified
   launcher. Do not start Physical Gate B from the unmodified updater entry
   point.
2. Select only the locked Mac stock `rom_y2.zip`; record its displayed source
   path and SHA-256.
3. Capture the proposed write list. It must match the 12-entry order above,
   target MT6582/eastaeon82_wet_kk, preserve NVRAM/PROTECT, and place preloader
   last. Stop if any item differs.
4. Start from the powered-off Y2 and follow the updater's BROM connection flow.
5. Do not disconnect, sleep the Mac, close the lid, change cable, or interrupt
   power while writing.
6. Preserve the complete updater/MTKClient log and final readback-verification
   results.
7. Disconnect only after the updater reports completion, then boot the Y2.

Gate B passes only when official stock boots normally and basic stock playback,
controls, storage, USB, sleep/wake, power-off, and reboot work.

## Physical Gate C - Recovery Repetition

Before experimental development resumes:

1. Reinstall the physically accepted V88 package only through the separately
   approved, hash-pinned `Launch Y2 V88 Gate C Flash.command` path recorded
   below. Do not use the unmodified updater UI or the retired Gate B launcher.
2. Confirm Rockbox and Stock boot routes still work.
3. Repeat the Mac stock restore from a powered-off state.
4. Confirm the second stock boot and retain both complete restore logs.

Gate C proves the process is repeatable rather than a one-time successful flash.

## Failure Handling

- If Android/Rockbox freezes but the device still enters BROM, power it off or
  use the documented pinhole reset, then use the locked stock recovery flow.
- If the updater loses the session before any confirmed write, preserve logs,
  reconnect from fully powered off, and do not change packages.
- If a write begins and fails, do not attempt a different firmware. Preserve
  logs and retry only the same locked stock recovery package after reviewing the
  failure stage.
- If BROM cannot be detected, stop. Try the proven cable/reset/powered-off
  detection procedure without writing. Software recovery is not yet proved for
  that state.
- If eMMC reports hardware errors, stop. Repeated writes can worsen recovery.

## Completion Record

Record:

```text
Mac model and macOS version
InnioasisUpdater and helper version/hash
Y2 original firmware and hardware details
Readback directory and manifest SHA-256
Stock Windows ZIP and Mac ROM SHA-256
Observed 12-entry write plan
Flash log SHA-256
First stock boot result
Second stock rollback result
Known limitations
```

Only after Gates A, B, and C pass may the roadmap return to freezing and
physically testing the V93 candidate.

## Gate A Completion Record — 2026-08-05

- Host: MacBook Pro `Mac17,2`, Apple M5, 32 GB
- macOS: 26.4.1 (`25E253`)
- InnioasisUpdater: 1.1.7, identifier `com.innioasis.updater`, Team ID
  `B3CB9YD44P`
- Locked Mac stock ROM SHA-256:
  `DD4FE73D2417C26AE55069AAABC9C71DE2E4AE5AF85EB4FDCA34627F34630F3B`
- First completed private readback:
  `local-inputs/device-recovery/20260804-213757-mac-readback/`
- First manifest SHA-256:
  `873FE960686410CC3D543FB3BC25737112A8BC0A5A42811F0AA624022B439DFC`
- Corrected completed private readback:
  `local-inputs/device-recovery/20260805-085000-mac-calibrated-readback/`
- Corrected manifest SHA-256:
  `5099DACBF8F023DF1525308E3C89B3B3819D319F37551ACFBE3586A881159292`
- Independent address validation SHA-256:
  `54175A8F636AD0EB7EE3ADC8CFB9AFF5F15D66274FF2FC29041BCC2B273E61DF`
- Corrected readback log SHA-256:
  `CEBC7579D68FF5B42DD2001E00F79D1A89BE5CCA5A8E7BFFC9D0277EB487C00F`
- Final manifest: `complete`, nine dumps, 15 covered partitions
- Live calibration: physical bias `0xB80000`, proved by unique `MBR`, `EBR1`,
  `SEC_RO`, and `EBR2` anchors
- Independent V88 validation: eight exact anchors and all dump hashes passed;
  manifest classified `already_calibrated`
- Boot1 and boot2 again matched the earlier qualified live-capture hashes
- BROM/LEGACY DA/eMMC detection completed in both preserved readback sessions
- No flash, erase, format, unlock, or eMMC write ran during Gate A

Gate A is closed. The next permitted work is an offline Gate B preflight and
exact 12-entry write-plan comparison. A physical stock restore remains a
separate destructive action requiring explicit approval.

## Gate B Offline Preflight — 2026-08-05

The locked package chain passed and the installed 1.1.7 worker produced the
expected visible order with nothing skipped:

```text
MBR, EBR1, UBOOT, BOOTIMG, RECOVERY, SEC_RO, LOGO, EBR2,
ANDROID, CACHE, USRDATA, PRELOADER
```

The visible plan also disabled whole-user formatting, retained Download Only
semantics, targeted PRELOADER at EMMC_BOOT_1 last, and used the calibrated
`0xB80000` physical mapping.

However, the installed worker marks the package as `safe_full_flash` and
unconditionally invokes `_reset_runtime_partitions_before_flash()` before the
12 image writes. For this scatter, that schedules four additional format or
zero-fill operations:

```text
PROTECT_F  0x1480000 + 0xA00000
PROTECT_S  0x1E80000 + 0xA00000
SECCFG     0x2880000 + 0x020000
EXPDB      0x5300000 + 0xA00000
```

The calibrated private readback proves `PROTECT_F` contains 15,963 nonzero
bytes and `PROTECT_S` contains 11,305 nonzero bytes. Both are device-unique
protected partitions that the gate requires the updater to preserve. These
auxiliary operations also violate the exact 12-entry write boundary.

The offline preflight was repeated unchanged and reproduced the same blocker.
Both runs accessed no device and exited fail-closed with status
`blocked-protected-runtime-reset`.

Reports:

```text
build-intermediates/y2-stock-recovery/gate-b-preflight/preflight.json
SHA-256: 99A0D920BBB9A882E76DF6C3BEAE9B6CDE8F1C108C438B426A8DC105387F67A3

build-intermediates/y2-stock-recovery/gate-b-preflight/preflight.md
SHA-256: 79B661B5F1A80DEA97B328993966AB08C8FBD1E1B8F44CE38CA277EF97A9B2C1
```

This was the fail-closed discovery state. No device was accessed and no write
was authorized.

### Historical qualified-launcher remediation

A separate launcher now wraps the installed 1.1.7 worker without modifying the
signed application:

```text
../y2-rbox-toolchains/run_innioasis_y2_stock_restore_ui.py
SHA-256: 6344485A26EAB93986A3BE09E69EFFEA419827DE8F8E537A65D24232ACE2DBFA

../y2-rbox-toolchains/Launch Qualified Y2 Stock Restore.command
SHA-256: DEF1D28B1D56BF1FBC54E60BA1ABF03B631F689146A2ADE751378E5760EB55B2
```

The guard pins the locked package and scatter, the completed Gate A evidence,
the `0xB80000` calibration, the exact MT6582 LEGACY/BROM/eMMC profile, every
calibrated USER start, the final 12-entry order, and PRELOADER in EMMC_BOOT_1
last. It suppresses only the exact four known runtime resets and fails closed
if any prerequisite, range, order, profile, package, or evidence hash differs.

The complete preflight was then run twice. Normalized reports were
byte-identical. Both runs produced exactly the 12 approved image writes and
zero auxiliary resets. Negative tests rejected a wrong package, unarmed
worker, old `0x800000` address, changed order, and changed MTK profile; the
start wrapper also proved the guard is armed before delegation to any
device-connection code.

Current reports:

```text
build-intermediates/y2-stock-recovery/gate-b-preflight/preflight.json
SHA-256: 695658FB5ECD4FAEBE5860FD39983E1307A5218C17B2C7F65E88B27601031809

build-intermediates/y2-stock-recovery/gate-b-preflight/preflight.md
SHA-256: 1E4B1AB270C6041A659F2DBBB828CEF6302BC875D4355B23EADF2E5CD09636BA

00_tools/verify_y2_mac_gate_b_preflight.py
SHA-256: B01B73037025729B8CCB5EFC1D63FC0F93C8FD798BA0FE84BCD372C7585195F3
```

The offline model passed with status
`offline-pass-explicit-physical-approval-required`, but the physical run proved
that model incomplete: the updater performs hardware access in a fresh child
process that did not inherit these monkey patches. The launcher must not be
reused.

## Gate B Physical Guard-Bypass Incident — 2026-08-05

The first physical run initially exposed two missing child-environment modules,
then connected successfully. The spawned flash child used the correct locked
stock package, calibrated `0xB80000` mapping, MT6582 LEGACY/eMMC profile, and
12-entry order. It nevertheless ran the original cleanup path before the stock
writes:

```text
PROTECT_F, PROTECT_S, SECCFG, EXPDB
```

The same session completed all 12 official-stock writes, sample readback checks,
partition-table verification, and final PRELOADER write. The final log reports
`Flash complete!` at 10:13:06 AEST:

```text
local-inputs/device-recovery/20260805-101306-gate-b-stock-restore/flash_4dgo9afh.log
SHA-256: CF353EE9C17F2B665AFC9E104D0998B5767AD3FB8D72A9B016FFA1A943BD4629
```

The Y2 was not booted. A complete calibrated post-flash readback was captured
before first boot:

```text
local-inputs/device-recovery/20260805-102050-post-gate-b-readback/
manifest SHA-256: 390EAAFA17DBF4E13C33863F982CAE0D17953C3AE5999C14C5CECF02F5FB8B00
USER-head SHA-256: 054128694D22278E3F51AB1667E2C9DA2B7351192EC8E2AE2812E1084D5F273E
```

The comparison proved:

```text
PROTECT_F  15,963 nonzero bytes -> 0
PROTECT_S  11,305 nonzero bytes -> 0
SECCFG          0 nonzero bytes -> 0, byte-identical
EXPDB       7,023 nonzero bytes -> 0
```

The exact pre-flash bytes remain preserved. A standalone recovery now passes
offline verification twice and does not import the updater flash worker:

```text
../y2-rbox-toolchains/restore_y2_protected_ranges.py
SHA-256: F93FFD777561DF63483557F79E0315E2747AEF57AB25017B467D3E6277C44450

../y2-rbox-toolchains/Launch Y2 Protected Range Recovery.command
SHA-256: 7E790FD8B21D2B3302EBC10D3C33E474505B710EB9E0CBDE455018E783A915F4
```

Its allowlist is exactly three 10 MiB writes at `0x1480000`, `0x1E80000`, and
`0x5300000`; it contains one direct `writeflash` call and no format, erase, or
updater-flash-worker path. It accepts only all-zero or exact-backup states,
requires the exact Y2 BROM/MT6582/LEGACY/eMMC/CID profile, verifies sentinels,
and performs full readback hashing after each restored range.

The signed application verifies again after removal of disposable Python cache
files. Read Test now launches with `-B` to prevent recurrence.

## Gate B Protected Recovery and Stock Regression — 2026-08-05

The standalone recovery completed at 10:52:44 AEST. It wrote only the three
backed-up 10 MiB ranges and performed a complete readback of each. All three
readback hashes exactly match their pre-flash targets:

```text
local-inputs/device-recovery/20260805-105011-protected-range-restore/restore-report.json
Status: complete-full-readback-passed

PROTECT_F: 260372A57BB001DBA9BEDECBDAA8E09E8B92FD2BA0F3367E5C8C4D46F6D748B3
PROTECT_S: 5D1541B82E8E2EEE29F7B41F5D111D3A9249142656C958782C35C15306FD5DC4
EXPDB:     EA947240E7F003A47B8B1E0439C06F1EB7EA3BAB8782FFB8C03119CA82B5FCC0
```

MBR, EBR1, EBR2, SECCFG, the Android head, and both boundary sentinels were
byte-identical before and after recovery. The Y2 then cold-booted into the
stock language flow and stock root UI. The user physically confirmed stock
controls, microSD detection, music playback, USB read access, sleep/wake,
normal power-off, and reboot. Gate B is passed.

Gate C must not reuse `Launch Qualified Y2 Stock Restore.command`: that UI
launcher cannot constrain the fresh writer child. The locked V88 profile and
both V88 package hashes verified offline before work began on a direct,
single-process, fail-closed Gate C writer.

## Gate C V88 Safe Preflight — 2026-08-05

The direct Gate C writer passes repeated offline verification:

```text
../y2-rbox-toolchains/run_y2_v88_gate_c_flash.py
SHA-256: 7AB27A426F8755090CE5AC2A024ECB2CD0198F855A52B54F95646C2550CB2486

../y2-rbox-toolchains/Launch Y2 V88 Gate C Flash.command
SHA-256: DFA3367C70A35817D8996C3E604D408788D787C74BA43BBF85CF77461A536457

build-intermediates/y2-v88-gate-c/offline-preflight.json
```

It pins the immutable V88 Mac ROM, external manifest, scatter, inspected
`flash_service.pyc`, signed-app identifier/team/CDHash, and exact 12-image
order. It executes `_flash_via_mtkclient_core` in the guarded process instead
of spawning the unguarded writer child. After extraction and before USB access,
it rehashes every downloadable image. The runtime gate requires the exact
MT6582 BROM/LEGACY/eMMC profile and Download Only strategy, verifies the
updater's original reset set is exactly `PROTECT_F`, `PROTECT_S`, `SECCFG`, and
`EXPDB`, then returns an empty reset set. Its approved partition ranges have
zero overlap with those ranges, PRO_INFO, or NVRAM. It accepts either BROM or
the updater-supported normal Preloader transport only after matching the exact
Y2 hardware code, LEGACY loader, eMMC type, USER/BOOT geometry, and CID.

Two normalized offline runs were identical. Direct-core inspection, strategy
simulation, wrong-package rejection, exact-original-reset simulation,
suppression simulation, full extracted-image rehash, launcher syntax, and
signed-bundle checks all passed without device access. Physical V88 writing
still requires separate explicit approval.

The first approved connection attempts did not write. Both-volume attempts
enumerated but did not handshake. A Volume-Up-only attempt connected through
normal Preloader and uploaded the DA, then the initial BROM-only guard stopped
before strategy construction, erase, or partition write. The preserved log
contains no write/erase/cleaning start:

```text
local-inputs/device-recovery/20260805-1200-gate-c-v88-attempt1-preloader-guard-stop/flash__zxt_qnv.log
SHA-256: E54A7A944318CB22D8E83DF1D6D38C3C0AB43C60F162B4C21AC6858252820346
```

The strengthened guard subsequently passed repeated offline output checks,
both BROM and Preloader exact-identity simulations, and a wrong-CID negative
test. No retry has started.
