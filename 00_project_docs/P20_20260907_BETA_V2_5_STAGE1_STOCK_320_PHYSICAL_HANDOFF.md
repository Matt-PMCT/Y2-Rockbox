# P20 Beta V2.5 Stage 1 — Stock 3.2.0 Physical-Test Handoff

Date: 2026-09-07 (Australia/Sydney)

Status: **V2 PHYSICALLY WRITTEN/READ BACK; FIRST-BOOT PRESENTATION FAILED**

Publication: **BLOCKED**

> Superseded for the next test by
> `P20_20260907_BETA_V2_5_STAGE1_V3_FIRST_BOOT_REPAIR_HANDOFF.md`.
> This V2 document and package remain preserved as physical evidence.

## Physical result

The guarded write, three prewrite table probes and all five complete post-write
readbacks passed. The first boot then remained behind the SPYCE animation even
though captured evidence proves native Rockbox reached its title and root UI.
The second cold boot reached a clean Rockbox root in 28 seconds. Stock 3.2.0 is
therefore compatible; the failure is isolated to the first-boot presentation
watcher. Do not repeat V2. Use the focused V3 handoff above.

## Why Stage 1 exists

The first Beta V2.5 experiment changed the boot chain, Android base and FM
integration together. Although its five partitions wrote and read back, it
looped the SPYCE animation and never reached Rockbox. It is rejected.

Stage 1 now tests exactly one question: can the already accepted Beta V2 run
on official Stock 3.2.0?

This candidate keeps the exact accepted Beta V2:

- `lk.bin`
- `boot.img`
- `recovery.img`
- `logo.bin`
- `Rockbox.apk`
- `librockbox.so` and codec libraries
- boot animation, boot broker, keys, sleep/wake and USB behavior
- existing SD-card boot-log exporter

Only the Android `system` filesystem foundation changes to official Innioasis
Stock 3.2.0. The signed 3.2.0 Stock UI, launcher, FM app, audio HAL and FM
vendor libraries remain in that foundation. No new V2.5 FM broker or mailbox
code is present. The accepted Beta V2 APK's old dormant FM probe string remains
byte-exact; it is not the new integration and is outside this test.

FM integration work stays blocked until this isolated baseline passes.

## Locked candidate

Path:

`build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-baseline-v2-TEST.zip`

SHA-256:

`f3b64cafa50b14e6e63090974738ee8f66f0d060c1d9cb0fff2b4ee67a5cc1f5`

Identities:

- builder/source parent: `831e38f7f0984dd425963a4a63fddc8f485a65f9`
- accepted Rockbox source: `5073cc9d380f8d01016ace6dceea89e0684038c1`
- writer manifest: `edfd4dbd7a328ce0bc120571ace6f6593f5bab8ef003da2bdba38819a44b320e`
- decoded Android image: `bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1`
- Stock 3.2.0 table references: `646aab0f9350cbd86c0dabe93233fb3ebef598674a5977d2819f7640e1981a66`

## Offline results

- deterministic package rebuild: PASS, byte-for-byte
- ZIP hash, CRC, inventory and member order: PASS
- internal payload checksums: PASS
- mandatory beta safety-gate identity: PASS
- test-only and publication lock: PASS
- Android filesystem `e2fsck`, all five phases: PASS
- decoded system image hash: PASS
- complete Stock 3.2.0 tree delta: exactly the declared accepted V2 overlay
- accepted Beta V2 LK/boot/recovery/logo: byte-for-byte PASS
- accepted Beta V2 APK: byte-for-byte PASS
- new V2.5 FM broker/mailbox tokens absent: PASS
- guarded writer preflight repeated identically: PASS
- device accessed during this qualification: NO

## Write boundary

Exactly five EMMC_USER targets are permitted, in this order:

1. UBOOT
2. BOOTIMG
3. RECOVERY
4. LOGO
5. ANDROID

Before writing, the guard verifies the known eMMC identity and reads the live
MBR, EBR1 and EBR2 for exact comparison with separately pinned Stock 3.2.0
references. After writing, it fully reads back all five targets. The Android
comparison is against the pinned decoded raw image.

The ZIP does not contain and the writer cannot write PRELOADER, MBR, EBR1,
EBR2, SEC_RO, CACHE, USRDATA, NVRAM or protection data. Whole-user erase,
Format All, Firmware Upgrade, auxiliary reset and automatic retry are blocked.

## Exact entry point

Use the updater's pinned Python 3.10 runtime, not the Mac's Python 3.14 runtime:

```sh
cd '/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P20-beta-v2-5-fm'
../../y2-rbox-toolchains/innioasis-readback-venv/bin/python -B \
  00_tools/run_y2_beta_v25_stock_320_baseline_v2_guarded_flash.py --offline
```

Only after it passes unchanged:

```sh
../../y2-rbox-toolchains/innioasis-readback-venv/bin/python -B \
  00_tools/run_y2_beta_v25_stock_320_baseline_v2_guarded_flash.py --execute
```

The execution must stop at the live USB wait. Bryce performs one physical
action at a time. A process exit, timeout or failed guard cancels all previous
connection authority and must not be retried automatically.

## SD logging procedure

Do not add or change runtime logging for this test. Accepted Beta V2 already
exports its route/presentation log to both `/storage/sdcard0` and
`/storage/sdcard1` as:

`y2_p14_v8_presentation_latest.txt`

Keep the SD card out during the flash. After the guarded write and all five
readbacks pass, unplug the Y2 while it remains off, insert the SD card, then
perform one pinhole reset and cold boot. This collects evidence without adding
a new software variable.

After the observation window, power off normally, remove the SD card, mount it
on the Mac and preserve the log before any retry or new build.

## Stage 1 physical gates

1. Guarded write and all five full readbacks pass.
2. With SD inserted, one cold boot reaches Rockbox root within 30 seconds.
3. No persistent upper-right artifacts or looping animation.
4. Screen timeout, Centre wake and Power sleep/wake pass.
5. Playback, play/pause, track navigation, seeking and volume pass.
6. USB screen, USB on/off and clean return pass.
7. Boot Settings enters Stock; Stock 3.2.0 UI is responsive.
8. Boot Settings returns to Rockbox cleanly.
9. A second cold boot reaches Rockbox within 30 seconds.
10. Normal shutdown passes.
11. SD log is recovered and reviewed.

Do not test Rockbox FM during Stage 1. Stock FM may be observed later only
after the baseline and its logs pass; it is not a reason to alter this image.

## Mandatory stop conditions

Stop without retry if any identity probe, write or readback fails; if a target
outside the five listed targets appears; if formatting or protected/stateful
partition work appears; if the process exits; or if boot, artifacts,
sleep/wake, USB or Stock/Rockbox routing regresses.

## Release rule

This is a local physical-test image, not Beta V2.5 release material. Do not
rename, upload, publish, catalogue or announce it. A passing Stage 1 permits FM
work to resume as a separate Stage 2 delta; it does not itself authorize a
release.
