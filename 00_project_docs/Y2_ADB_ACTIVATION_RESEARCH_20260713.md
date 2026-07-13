# Y2 ADB Activation / PackageInstaller Research

Date: 2026-07-13

## Short Answer

The Y2 firmware contains ADB-capable USB gadget modes and the Android PackageInstaller APK, but stock Y2 3.1.7 currently boots with USB set to mass-storage only:

```text
persist.sys.usb.config=mass_storage
```

The missing piece is not ADB code. The missing piece is a reachable stock trigger that changes USB config to one of the ADB modes, such as:

```text
adb
mass_storage,adb
mtp,adb
mtp,mass_storage,adb
```

## Y1 Comparison

Public Y1 Rockbox material shows two distinct paths:

- first install / restore: full firmware or ROM package via Innioasis Updater, SP Flash Tool, or MTKClient against a powered-off MediaTek device
- later app/update convenience: ADB, Wi-Fi ADB, Smart Drop, remote control, screenshots, and `adb install`

The Y1 manual developer install explicitly assumes:

```text
have an Innioasis Y1 with ADB enabled
```

So Y1 does not currently prove a hidden stock File Manager -> PackageInstaller route. It proves that once ADB exists, APK installation is easy.

## Y2 Firmware Findings

Normal boot ramdisk:

```text
09_vendor_firmware_extracted/boot_recovery_unpack/boot_ramdisk/default.prop
```

contains:

```text
ro.secure=1
ro.debuggable=0
ro.adb.secure=1
persist.sys.usb.config=mass_storage
```

Normal boot USB init:

```text
09_vendor_firmware_extracted/boot_recovery_unpack/boot_ramdisk/init.usb.rc
```

contains working property handlers for ADB-capable modes. Examples:

```text
on property:sys.usb.config=adb
    ... functions adb
    start adbd

on property:sys.usb.config=mass_storage,adb
    ... functions mass_storage,adb
    start adbd

on property:sys.usb.config=mtp,adb
    ... functions mtp,adb
    start adbd

on property:sys.usb.config=mtp,mass_storage,adb
    ... functions mtp,mass_storage,adb
    start adbd
```

Recovery ramdisk:

```text
09_vendor_firmware_extracted/boot_recovery_unpack/recovery_ramdisk/init.rc
```

also defines `service adbd /sbin/adbd recovery`, but starts it only when:

```text
ro.debuggable=1
```

The recovery `default.prop` sets `ro.debuggable=0`, so recovery ADB is present but not automatically started by the stock recovery properties.

## PackageInstaller Finding

Y2 includes:

```text
com.android.packageinstaller.PackageInstallerActivity
```

with normal install intent support for APK files. The blocker is launchability: the visible Innioasis file browser does not dispatch APKs to PackageInstaller, and no visible UI route to the standalone MediaTek FileManager or Android Development Settings has been found.

## Current Physical/USB Result

ADB remains empty:

```text
adb devices -l
List of devices attached
```

Windows currently sees the device as:

```text
MediaTek USB Port (COM8)
USB\VID_0E8D&PID_0003
```

`VID_0E8D&PID_0003` is a MediaTek low-level USB port / BootROM-style identity, not Android ADB.

## Pinhole + Both Volume Buttons

The pinhole appears to hold or force reset/power-off. Both volume buttons while connecting USB already reaches the low-level MediaTek path. Combining both volume buttons with the pinhole is therefore plausible as another way to keep the SoC in reset or force BootROM timing, but it is unlikely to start Android ADB.

Expected outcomes:

- no enumeration while pinhole is held
- MediaTek USB Port / BootROM after release or during the volume-held connect window
- MediaTek PreLoader USB VCOM during normal powered-off/preloader timing
- no PackageInstaller
- no Android ADB unless Android boots and `sys.usb.config` changes to an ADB-capable mode

Interpretation:

```text
both volume buttons + pinhole is worth treating as a low-level MTK mode experiment,
not an ADB/package-installer activation sequence.
```

## Best Current Lead

The realistic ADB activation target is finding how stock Android can set:

```text
persist.sys.usb.config=mass_storage,adb
```

or another ADB-capable config from an already-running system. Candidate routes:

1. Innioasis support provides hidden USB debugging / developer settings instructions.
2. A hidden UI/key route launches Android Development Settings.
3. A route launches standalone `com.mediatek.filemanager`, which may dispatch APKs correctly.
4. A future firmware-level preparation package changes the USB default, after recovery/readback confidence exists.

## Safety Boundary

Do not use SP Flash Tool, MTKClient writes, Y1 ROMs, or modified Y2 firmware as an ADB activation shortcut until the Y2 stock backup/restore plan is proven.
