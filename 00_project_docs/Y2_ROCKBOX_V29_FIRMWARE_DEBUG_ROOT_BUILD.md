# Y2 Rockbox V29 Firmware Debug Root Build

Date: 2026-07-15

## Status

Built and package-shape validated.

This is a firmware-level debug/root foothold build. It is not another Android boot-key approximation, and it is not the final Unlaunch-style selector.

## Artifact

- Flash package: `12_build_outputs/y2-rockbox-v29-firmware-debug-root.zip`
- SHA-256: `19E2CBF9163E5652DD924F382D1E0CDE3B860EEF9E0FEF5B5012069E10CE63F4`
- Build script: `00_tools/build_y2_v29_firmware_debug_root.py`
- Output folder: `12_build_outputs/y2-rockbox-v29-firmware-debug-root/`
- Validation report: `12_build_outputs/y2-rockbox-v29-firmware-debug-root-validation.md`
- Validation JSON: `12_build_outputs/y2-rockbox-v29-firmware-debug-root-validation.json`

## Intent

The user clarified that the goal is firmware-level control:

```text
preloader or LK -> read held button -> choose Rockbox/stock/settings
```

V28 showed that aggressive LK code-cave/raw-MMIO probing can break normal power-on. V29 firmware debug root takes a different path:

1. Keep preloader stock.
2. Keep LK stock.
3. Patch `boot.img` ramdisk properties to try to expose ADB/root-style diagnostics.
4. Keep the V29 Rockbox-capable `system.img` available.
5. Use the resulting access, if it works, to improve the next LK/preloader selector build.

## Intentional Stock Differences

```text
boot.img
system.img
```

Stock and unchanged:

```text
preloader_eastaeon82_wet_kk.bin
lk.bin
MBR
EBR1
EBR2
recovery.img
secro.img
logo.bin
cache.img
userdata.img
MT6582_Android_scatter.txt
```

Important validation note:

- Package-shape validation passes.
- `--fail-on-critical-diff` fails because `boot.img` intentionally differs from stock.
- This is expected for this build and must not be treated as a surprise.

## Boot Image Work

The stock `boot.img` is a standard Android boot image with a MediaTek-wrapped ramdisk:

```text
Android boot image
  kernel
  ramdisk
    512-byte MTK ROOTFS wrapper
    gzip-compressed cpio payload
```

The build script:

1. Parses the Android boot image.
2. Extracts the MTK `ROOTFS` ramdisk wrapper.
3. Decompresses the gzip cpio payload.
4. Patches `default.prop`.
5. Rebuilds the cpio.
6. Recompresses the gzip payload.
7. Updates the MTK wrapper payload size.
8. Rebuilds `boot.img`.
9. Recomputes the Android boot image ID.

## default.prop Patch

Before:

```text
ro.secure=1
ro.debuggable=0
ro.adb.secure=1
persist.sys.usb.config=mass_storage
```

After:

```text
ro.secure=0
ro.debuggable=1
ro.adb.secure=0
persist.sys.usb.config=mass_storage,adb
```

## Expected Physical Test

Flash with the normal Y2 firmware flasher.

Expected:

1. Device powers on normally because preloader and LK are stock.
2. USB may expose ADB alongside mass storage if the boot properties are honored.
3. Rockbox should still be available through the V29 system route.

After flashing, check from Windows:

```powershell
adb devices
adb shell id
adb root
adb shell getprop ro.secure
adb shell getprop ro.debuggable
adb shell getprop ro.adb.secure
adb shell getprop persist.sys.usb.config
adb shell getprop sys.usb.config
```

If ADB appears, preserve command output in `Progress logs/`.

If ADB does not appear:

- Record whether mass storage still appears.
- Record USB VID/PID.
- Record whether Rockbox starts.
- Preserve V29 marker/debug files from storage if present.

## Physical Test Result

Test date: 2026-07-15.

Observed:

```text
adb devices -l
List of devices attached
0123456789ABCDEF       offline transport_id:19
```

```text
adb get-state
error: device offline
```

Windows PnP:

```text
USB Mass Storage Device
USB\VID_0BB4&PID_0C03&MI_00\...

Y2
USB\VID_0BB4&PID_0C03&MI_01\...

USB Composite Device
USB\VID_0BB4&PID_0C03\0123456789ABCDEF
```

Mounted storage:

```text
D: Y2 internal FAT32 storage
F: SD_CARD FAT32 storage
```

Collected files:

```text
Progress logs/y2_rockbox_v29_firmware_debug_root_marker_latest.txt
Progress logs/y2_rockbox_v29_firmware_debug_root_snapshot_latest.txt
```

Result:

- The device boots.
- Rockbox launches.
- The `default.prop` USB change is honored far enough to expose a composite mass-storage plus ADB USB device.
- ADB remains unusable because the device stays `offline`.
- `adb shell`, `adb root`, and `getprop` tests cannot run until the offline state is fixed.

The stock UI appearing during USB storage is explained by the existing Rockbox Android marker log:

```text
BootState:usbStorageWindow
Y2StorageReceiver:skip reassert reason=usb-storage-access
RockboxActivity:onPause no foreground reassert in v25
RockboxActivity:onStop no foreground reassert in v25
```

That is app-layer foreground behavior. It does not test the final firmware-level selector.

## Follow-Up Debug Direction

The next debug/root build should keep preloader and LK stock again, then patch the boot ramdisk more aggressively around ADB startup.

Candidate work:

- inspect ramdisk `init*.rc` files for `adbd`, `usb`, `persist.sys.usb.config`, and `sys.usb.config` handling
- force `service.adb.root=1` if supported by this Android 4.4 build
- check whether `adbd` is compiled secure regardless of `default.prop`
- preserve `mass_storage,adb` because the composite interface is confirmed working
- add a boot marker that records USB and ADB properties into storage before Android UI launch

Do not interpret this as a reason to move the final selector back into Android. The target remains an early boot selector:

```text
preloader or LK -> read held button -> choose Rockbox / stock / settings
```

## Why This Is Still Useful For The Unlaunch Goal

This build does not solve held-button routing directly. Its purpose is to create a better diagnostic foothold without touching LK/preloader code again immediately.

The final target remains:

```text
power on
early boot layer reads held button
saved setting maps button to Rockbox / Stock / Boot Settings
selected route launches without a visible chooser
```

The next selector build should use V27's proven inline LK hook pattern and stock boot-mode state, not V28's code-cave/raw-MMIO method.
