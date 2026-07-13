# Y2 Read-Only Backup Plan

Date: 2026-07-13

## Purpose

This is the device-backup plan to use before any custom firmware package is considered.

It is not approved for execution yet. It requires the Y2 to be physically connected in powered-off MediaTek/BROM/preloader mode.

## Current Offline Inputs

Official Y2 firmware package:

```text
Y2/y2_v3.1.7-20260601/y2_v3.1.7-20260601
```

Confirmed package shape:

- MT6582 scatter
- `eastaeon82_wet_kk` project marker
- official Y2 preloader
- MBR/EBR layout, not GPT
- full restore package validates in dry-run mode

Generated validation report:

```text
00_project_docs/Y2_FIRMWARE_PACKAGE_VALIDATION.md
```

## Safety Boundary

Allowed later, only after explicit approval:

```text
read-only detection
read-only partition table inspection
read-only small partition dumps
hash comparison
```

Not allowed:

```text
write
erase
unlock
format
flash
partition resize
bootloader modification
preloader modification
system/userdata modification
```

## Why This Must Be MBR/EBR-Aware

Earlier MTKClient work reached DA stage 2 and read eMMC info, but `printgpt` failed because this Y2 does not use a GPT layout.

The correct direction is to use:

- the official MT6582 scatter file
- MBR/EBR offsets
- scatter physical addresses
- small readbacks first

## Read-Only Sequence

### Stage 1 - Host Preparation

1. Confirm MTKClient environment is installed and isolated.
2. Confirm official Y2 preloader path:

```text
Y2/y2_v3.1.7-20260601/y2_v3.1.7-20260601/preloader_eastaeon82_wet_kk.bin
```

3. Confirm output directory exists:

```text
10_device_dumps/y2_readonly_YYYYMMDD
```

4. Record current battery level and stock firmware version before connecting.

2026-07-13 live-session update:

- BROM entry was repeatable with powered-off Y2 plus Volume Down while connecting USB.
- `VID_0E8D&PID_0003` appeared as `MediaTek USB Port (COM8)`.
- `VID_0E8D&PID_2000` appeared as `MediaTek PreLoader USB VCOM (Android) (COM7)`.
- `VID_0E8D&PID_2001` appeared as `MediaTek DA USB VCOM (Android) (COM9)`.
- The first read-only `ro 0x0 0x200` attempts did not produce a dump file.
- Next Stage 1 retry should explicitly use `MTK_DA_V5.bin`, because that path reached stage 2 farther than the standalone auto-selected `MTK_AllInOne_DA_mt6590.bin`.

### Stage 2 - Low-Level Connection Only

Goal:

```text
Prove the host can still reach the same BROM/preloader/DA path without writing.
```

Expected connection method:

- Y2 fully powered off.
- Use the known BROM/preloader connection method from earlier logs.
- Use the pinhole only if needed to keep the device fully powered off.

Hard stop:

```text
If a tool asks to format, erase, unlock, or flash, cancel.
```

### Stage 3 - Partition Layout Confirmation

Use the official scatter as the source of expected partition offsets.

Target first reads:

```text
MBR   offset 0x0       size 0x80000
EBR1  offset 0x80000   size 0x80000
```

Purpose:

- Confirm the physical device layout matches the official package.
- Compare hashes or parsed partition entries against official `MBR` and `EBR1`.

### Stage 4 - Small Partition Readbacks

Only after MBR/EBR match:

```text
lk.bin       UBOOT     offset 0x1d20000  size 0x60000
secro.img    SEC_RO    offset 0x3d80000  size 0x600000
logo.bin     LOGO      offset 0x4400000  size 0x300000
```

Purpose:

- Verify offset math before large reads.
- Compare hashes to official package.

### Stage 5 - Large Readbacks

Only after small partition reads match:

```text
boot.img      BOOTIMG   offset 0x1d80000   size 0x1000000
recovery.img  RECOVERY  offset 0x2d80000   size 0x1000000
system.img    ANDROID   offset 0x5180000   size 0x33400000
cache.img     CACHE     offset 0x38580000  size 0x7e00000
userdata.img  USRDATA   offset 0x40380000  size 0x32000000
```

Purpose:

- Preserve the device state before any future prototype package.
- Identify any device-specific drift from the official firmware package.

## Documentation Requirements

For every read-only command later executed, record:

- exact command
- timestamp
- device state
- output path
- byte count
- SHA-256
- comparison against official package
- any errors

## Exit Criteria

This plan is complete only when:

- MBR/EBR physical reads are confirmed.
- Small partitions are read and compared.
- Large reads are either completed or consciously deferred.
- No write/erase/format/flash command has been run.

Only after this should we discuss a modified Y2 firmware package.
