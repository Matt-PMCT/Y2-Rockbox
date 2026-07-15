# Y2 V34 Physical Pass and V35 Test Build

Date: 2026-07-15

## Executive Result

V34 is the first physical proof of the required Unlaunch-style primitive on the Y2:

```text
power on -> LK reads a currently held key -> LK changes the boot destination
```

Physical results reported for V34:

| Power-on input | Result | Status |
| --- | --- | --- |
| No button held | Stock Y2 Android UI | Pass |
| Volume Down held before/during power-on | Stock LK fastboot mode | Pass |

This is not Android key capture. The decision occurs in LK before the normal Android kernel and launcher run.

## V34 Connected Inspection

Normal V34 boot enumerated as the expected Y2 composite device and root ADB remained online:

```text
0123456789ABCDEF device
uid=0(root) gid=0(root) context=u:r:init_shell:s0
SELinux: Enforcing
```

Therefore the answer to "do we have ADB access now?" is **yes on the normal Android route**. It is root ADB, not only a shell account.

ADB is not expected inside LK fastboot. Fastboot is a separate USB protocol and uses `VID_0BB4&PID_0C01`; Windows still lacks a matching driver for that interface. This does not invalidate root ADB on the normal `VID_0BB4&PID_0C03` route.

Captured V34 evidence is under:

```text
Progress logs/v34-physical-pass/
```

It includes `getprop`, boot command line, dmesg, logcat, process/package/input inventories, partition maps, USB-storage inventories, and a live read of the LK slot.

## Live LK Verification

The live 384 KiB LK partition was read through root ADB without modifying it.

| Item | Result |
| --- | --- |
| Live slot size | 393,216 bytes |
| V34 `lk.bin` size | 242,440 bytes |
| Live prefix equals V34 package `lk.bin` | True |
| Prefix SHA-256 | `F52FBB107A54804FBC0D7D8A72DA6C3A16A71B7D72FCF4693370965E4C643856` |
| Remaining partition bytes | 150,776 zero bytes |

This confirms the tested device is actually running the intended V34 LK binary.

## Marker and Storage Finding

Both exposed USB-storage volumes were searched before safe dismount. No V34/Y2/Rockbox marker or diagnostic files existed.

That is expected after inspecting the running firmware:

- V34 changes only LK and the root-ADB boot image.
- The running Android system is stock.
- Installed Y2 package: `com.innioasis.y2` from `MyLauncher.apk`.
- No Rockbox, probe, or earlier marker package is installed in the current stock system.
- V34 did not contain a marker writer.

The absence of marker files is therefore not a failed LK test. The two physical boot outcomes and the exact live LK match are the V34 evidence.

Both shared-storage volumes were unmounted after capture. ADB stayed online.

## What V34 Proves

V34 proves all of the following:

1. LK executes the in-place patch at `0x1672`.
2. LK can safely read MT6582 keypad register `0x10011004` on this hardware.
3. Active-low matrix bit 0 corresponds to held Volume Down early enough for power-on routing.
4. A held key can set `g_boot_mode` at `0x81e3c414` before Android.
5. `g_boot_mode=99` reaches the existing stock fastboot destination.
6. The no-key path remains bootable and preserves V33 root ADB.
7. The no-code-cave, fixed-size patch method is viable.

## What Still Needs Solving

The final Rockbox/stock/settings product is not complete yet.

- Volume Up matrix bit 1 has static proof but still needs a physical LK route test.
- LK currently selects stock boot modes, not Rockbox or Boot Settings payloads.
- The current stock `system.img` does not contain Rockbox or `Y2BootSettingsActivity`.
- A durable LK-to-payload handoff or separate boot image arrangement is still required.
- The front MENU/Centre/Left/Right/Play controls are behind the APT32F I2C controller, not the two-bit MTK matrix.
- Saved defaults and configurable mappings must wait until multiple fixed routes are reliable.
- Boot-logo changes are deferred and `logo.bin` remains stock.

## V35 Build

V35 expands only the proven early-routing foundation and adds firmware-level diagnostics.

Artifact:

```text
12_build_outputs/y2-v35-lk-dualkey-bootdiag.zip
SHA-256 4F3041CAC00BEA08B3D98683F613F51F2CD1D2E94E0A82067B635391775E87DE
```

Builder:

```text
00_tools/build_y2_v35_lk_dualkey_bootdiag.py
```

Intentionally changed files:

- `lk.bin`
- `boot.img`

Unchanged within the package:

- preloader
- partition tables
- recovery
- system
- secro
- logo
- cache
- userdata

## V35 LK Route Map

| Held before power | LK action | Test destination |
| --- | --- | --- |
| No volume key | Continue at stock charging detection | Stock Android |
| Volume Down | Set `g_boot_mode=99` | Stock fastboot |
| Volume Up | Set `g_boot_mode=2` | Stock recovery |
| Both volume keys | Volume Down wins | Stock fastboot |

The 38-byte patch occupies exactly `0x1672..0x1697`. It uses no code cave and does not change LK size. It replaces three unused diagnostic prints and the keyless 50 ms timer loop.

V35 deliberately uses stock recovery as the new Volume Up proof destination. It does **not** call that Rockbox yet. This keeps the next physical result attributable to one newly added matrix bit and one existing stock boot mode.

## V35 Diagnostic Files

V35 adds an init-owned one-shot service to the V33 root boot ramdisk. It starts only after normal Android reports `sys.boot_completed=1`. No APK or launcher is modified.

Persistent path:

```text
/data/local/tmp/Y2_V35_DEBUG/<session>/
```

When shared storage is mounted, the same files are mirrored to:

```text
/storage/sdcard0/Y2_V35_DEBUG/<session>/
/storage/sdcard1/Y2_V35_DEBUG/<session>/
```

The storage root also receives:

```text
y2_v35_normal_android_boot_marker.txt
```

The collector creates separate text files for:

- route/build summary and root/SELinux status
- kernel command line and MTK boot profile
- all Android properties
- partition map and LK environment
- input devices and `getevent -lp`
- mounts, storage, block devices, processes, and packages
- Android USB identity and active functions
- boot/power properties and relevant sysfs clues
- dmesg and logcat
- previous-boot crash/apanic sources when present
- Rockbox/Y2 package and marker audit

The exact script passed an on-device syntax and execution dry run under:

```text
uid=0(root) gid=0(root) context=u:r:init_shell:s0
SELinux: Enforcing
```

It generated all 19 expected text files. Evidence is under `Progress logs/v35-offline-validation/`.

## V35 Validation

- Valid Y2 package shape: true.
- Reproducible ZIP SHA-256 across consecutive builds: true.
- ZIP integrity: passed.
- LK size unchanged: true.
- All 38 changed LK bytes are inside `0x1672..0x1697`: true.
- Boot image fits the 16 MiB partition: true.
- Kernel, second stage, and device tree match V33: true.
- V33 `default.prop` and patched root `adbd` remain exact: true.
- Ramdisk changes are only modified `init.rc` plus added `sbin/y2v35diag.sh`: true.
- Recovery, system, and preloader match stock: true.

Validation files:

```text
12_build_outputs/y2-v35-lk-dualkey-bootdiag-validation.md
12_build_outputs/y2-v35-lk-dualkey-bootdiag-validation.json
Progress logs/v35-offline-validation/v35-structural-validation.json
```

## V35 Flash Scope

Use SP Flash Tool:

```text
Mode: Download Only
Select: UBOOT/lk.bin and BOOTIMG only
```

Do not select preloader, partition tables, recovery, system, secro, logo, cache, or userdata. Never use `Format All` or the Innioasis full-restore XML for this incremental test.

## Next Physical Tests

Run these separately.

### Test A Result: Passed

The no-button V35 boot reached stock UI smoothly. Root ADB and all diagnostic outputs worked. Both internal and SD storage mirrors were complete, and live reads confirmed that the device is running the exact V35 LK and boot images. Evidence: `Progress logs/v35-physical-no-key-pass/`.

### Test A: No Button and Diagnostics

1. Flash only V35 `UBOOT` and `BOOTIMG`.
2. Disconnect the flashing cable and cold boot without holding a volume key.
3. Wait for the stock UI to finish loading.
4. Connect USB and expose storage.
5. Confirm `y2_v35_normal_android_boot_marker.txt` and `Y2_V35_DEBUG` appear.
6. Leave the Y2 connected for root ADB capture.

Expected: stock UI, normal composite USB, root ADB, and diagnostic text files.

### Test B: Volume Up

1. Power the Y2 off fully.
2. Hold Volume Up before pressing power and keep it held through the first screen change.
3. Record exactly what appears: recovery UI, recovery error, reboot, black screen, or normal stock UI.
4. Use the pinhole reset or long power hold if necessary.

Expected: stock recovery route. This is the new V35 question.

### Test B Result: Passed

Held Volume Up reached stock Android recovery. The supplied video shows the Innioasis logo followed by a stable red-triangle Android recovery screen. A later long Power hold revealed the red `Android system recovery <` text header. This is the stock recovery UI, not a brick. Evidence: `Progress logs/v35-physical-volume-up-recovery-video/`.

### Test C: Volume Down Regression

Repeat the proven held Volume Down boot only after Tests A and B are recorded.

Expected: stock fastboot and USB `0BB4:0C01`.

### Test C Result: Passed

Held Volume Down displayed `FASTBOOT mode`. Windows enumerated `USB\VID_0BB4&PID_0C01\MT6582_PHONE`, confirming the stock LK fastboot destination. Windows still lacks a bound fastboot driver, so `fastboot devices` remains empty. Evidence: `Progress logs/v35-physical-volume-down-fastboot-pass/`.

### Test D Result: Both Volumes Passed

Both Volume Up and Volume Down held before Power displayed `FASTBOOT mode`. This confirms the V35 Volume Down priority rule and completes physical coverage of all four states of the two-bit active-low keypad matrix. Evidence: `Progress logs/v35-physical-both-volume-fastboot-pass/`.

## Path to the Final Three Options

V35 provides three early outcomes, but not yet the final three named payloads. The likely implementation path is:

```text
LK no key / selected default -> normal boot image -> stock UI
LK Rockbox key -> alternate boot image or durable LK handoff -> Rockbox payload
LK settings key -> separate mode/handoff -> Boot Settings payload
```

The payload layer may still use Android because the working Rockbox port is Android-hosted, but Android must execute a route already selected by LK; it must not sample the power-on keys or display the selector. That preserves the requested Unlaunch-style ownership model.

## V36 Follow-Up Built

V36 now implements the fixed payload version of that design:

```text
no key      -> normal boot.img -> stock UI
Volume Down -> RECOVERY_BOOT -> recovery.img -> Rockbox
Volume Up   -> FACTORY_BOOT -> factory_init.rc -> Boot Settings
both        -> FASTBOOT safety route
```

The V29 Android `BOOT_COMPLETED` selector is disabled and the Rockbox key-capture activity is no longer a HOME activity. LK owns the button decision; the selected init file sends only a fixed execution handoff.

Artifact: `12_build_outputs/y2-v36-firmware-routes.zip`
SHA-256: `FFEE50A1EC7EE34987C890D4CFAF25CDD63C9A571C9F4BF4724FDE516D157E5D`

Detailed design and isolated physical tests: `00_project_docs/Y2_V36_FIRMWARE_ROUTE_BUILD_AND_TEST.md`.
