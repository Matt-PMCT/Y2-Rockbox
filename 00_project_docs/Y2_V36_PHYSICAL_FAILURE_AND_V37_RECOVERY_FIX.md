# Y2 V36 Physical Failure and V37 Recovery Fix

Date: 2026-07-15

## Result

V36 passed its no-key stock route, root ADB, USB storage, marker, and diagnostic tests.
Its Volume Down route failed reproducibly before Android or Rockbox started:

```text
Volume Down -> logo -> black reset -> logo -> splash -> stock UI
```

The live boot and recovery slots matched the packaged V36 images exactly. A monitored
repeat saw no transient ADB transport before the fallback normal boot.

Evidence:

```text
Progress logs/v36-physical-no-key-pass/
Progress logs/v36-physical-volume-down-fallback-stock/
```

## Cause

MediaTek wraps the gzip cpio ramdisk in a 512-byte header. The Y2 stock images use a
route-specific label:

| Partition image | Inner MTK label | Outer Android name |
| --- | --- | --- |
| Stock `boot.img` | `ROOTFS` | `1780305951` |
| Stock `recovery.img` | `RECOVERY` | blank |
| V36 `recovery.img` | `ROOTFS` | `1780305951` |

V36 constructed the alternate recovery payload from the proven V33 normal boot image,
but did not convert the container identity to the stock recovery form. The recovery-mode
loader reset before the V36 ramdisk reached ADB or its fixed Rockbox route.

## V37 Correction

Artifact:

```text
12_build_outputs/y2-v37-recovery-container-fix.zip
SHA-256 AC1E4A8DEC0A26AC156BD9CB86138A4BD62AA7AE66A26FEA6D5F494CAE321530
```

Corrected image:

```text
12_build_outputs/y2-v37-recovery-container-fix/recovery.img
SHA-256 3DBF287605FA5659AE92DD45EE6C8FABA5811E314F364ECBB3556ADCE56D7CEA
```

V37 changes only `recovery.img` relative to V36:

- Inner MTK label: `ROOTFS` -> `RECOVERY`.
- Outer Android image name: V36 boot build name -> stock recovery blank name.
- Android image ID: recomputed for the corrected container.
- Kernel: byte-identical to V36 and stock.
- Compressed V36 ramdisk payload: byte-identical.
- Fixed Rockbox route and root ADB: unchanged.
- All other firmware files: byte-identical to V36.

The Android payload remains V36, so successful device markers intentionally retain the
`Y2_V36_DEBUG` and `y2_v36_*` names.

## Validation

- Structural validation: 17/17 pass.
- Generic Y2 package shape: valid.
- ZIP integrity and output-member hashes: pass.
- Recovery image fits the 16 MiB partition: pass.
- Binary differences are confined to the outer name, recomputed image ID, and inner MTK
  name field.
- Consecutive package builds produced the same ZIP SHA-256.

Evidence:

```text
Progress logs/v37-offline-validation/
```

## Flash Scope from V36

Use SP Flash Tool:

```text
Mode: Download Only
Select only:
RECOVERY -> 12_build_outputs/y2-v37-recovery-container-fix/recovery.img
```

Do not select preloader, MBR, EBR, UBOOT, BOOTIMG, ANDROID, secro, logo, cache, or
userdata. Never use `Format All`.

## Physical Retest

1. After flashing, disconnect the flashing cable.
2. Cold boot once without holding a button and confirm stock still appears. **Passed.**
3. Confirm root ADB, both storage markers, and the live corrected recovery slot. **Passed.**
4. Fully power off.
5. Hold Volume Down before Power and through the first screen change.
6. Expected result: Rockbox without the logo/reset/fallback sequence.
7. Connect USB only after Rockbox is stable and collect the V36-named Rockbox marker and
   debug folder.

Stop if the route resets, enters stock recovery, fastboot, or the stock UI.
