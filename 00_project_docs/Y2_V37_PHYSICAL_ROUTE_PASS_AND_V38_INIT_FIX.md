# Y2 V37 Physical Route Pass and V38 Init Fix

Date: 2026-07-15

## V37 Physical Result

V37 passed the no-key stock test and live partition verification. Its Volume Down test
also passed the firmware-owned selection and alternate-image stages:

```text
held Volume Down -> LK RECOVERY_BOOT -> corrected recovery.img -> full Android boot
```

The captured video contains a single uninterrupted logo/splash sequence followed by the
stock UI. Root ADB then proved the active ramdisk was V37 recovery because `/init.rc`
defined the fixed Rockbox route, not the stock route.

Rockbox did not become visible because Android init never registered the service. V37
used a 17-character Rockbox service name, while this Android 4.4 init accepts at most 16.
The 18-character Settings service had the same latent defect. The 15-character stock
service already worked.

Evidence:

```text
Progress logs/v37-physical-no-key-pass/
Progress logs/v37-physical-volume-down-rockbox-init-unregistered/
Progress logs/v37-physical-volume-down-stock-video/
```

## V38 Artifact

```text
12_build_outputs/y2-v38-init-service-name-fix.zip
SHA-256 0AB502D65CAAC1C355F9DFE7F6A92362CE5CEA5DDA2BAFC07EF4D3B3A08B2AE4
```

Changed images:

```text
boot.img
SHA-256 22BD0264B0DAAAD242D202ECCF498326D9FA5FA1D17CD0FC6AC98DDC515E10F1

recovery.img
SHA-256 FE6E6A03058B994430461C17975E1D135ED06BD55E797CAB90E370592B7116FA
```

## V38 Scope

V38 makes two service-name substitutions:

| Route | V37 name | V38 name | New length |
| --- | --- | --- | ---: |
| Rockbox | `y2v36rockboxroute` | `y2v38rbroute` | 12 |
| Settings | `y2v36settingsroute` | `y2v38setroute` | 13 |

Only these cpio entries change:

- `boot.img`: `factory_init.rc`
- `recovery.img`: `init.rc`

Unchanged from V37:

- LK and its fixed key map
- system image and Rockbox APK
- route shell script and broadcast behavior
- normal stock `init.rc`
- boot and recovery kernels
- boot addresses and outer image metadata
- V37 `RECOVERY` MTK container correction
- every other firmware file

## Validation

- Structural checks: 19/19 pass.
- Generic Y2 package shape: valid.
- Only `boot.img` and `recovery.img` differ from V37.
- Targeted cpio diff scope: exact.
- All relevant init service names are at most 16 characters.
- Both images fit their 16 MiB partitions.
- Consecutive builds produced the same ZIP SHA-256.

Evidence:

```text
Progress logs/v38-offline-validation/
```

## Physical Test Order

1. Flash the complete V38 ZIP using the same updater flow used for V36 and V37.
2. Cold boot with no button and confirm stock still appears. **Passed.**
3. Confirm root ADB, storage diagnostics, shortened Settings service, and exact live V38
   boot/recovery slots. **Passed.**
4. Fully power off.
5. Hold Volume Down before Power and through the first screen change.
6. Expected result: Rockbox becomes foreground after Android completes boot.
7. Connect USB only after the screen stabilizes and collect the V36-named Rockbox route
   diagnostics.
8. Test Volume Up / Boot Settings only after Rockbox passes.
