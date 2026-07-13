# Y2 Firmware Deep Research

Date: 2026-07-12

Scope:

- Reviewed files under `Y2`.
- Inspected the official `y2_v3.1.7-20260601` firmware package.
- Unpacked and inspected `boot.img` and `recovery.img` ramdisks.
- Rechecked extracted Android system apps relevant to APK install and ADB access.
- Inspected Innioasis updater installer metadata and strings.

## High-Level Finding

The Y2 firmware contains normal Android 4.4 package installation and ADB plumbing, but stock user-facing access is restricted or hidden.

The strongest next path is not firmware flashing. It is to find a way to launch one of these existing stock components:

- `com.android.settings.DevelopmentSettings`, to enable USB debugging.
- `com.mediatek.filemanager.FileManagerOperationActivity`, to fire a normal APK `ACTION_VIEW` intent.
- `com.android.packageinstaller.PackageInstallerActivity`, which can install APKs when given the correct intent.

## Firmware Package Inventory

Official firmware folder:

```text
Y2/y2_v3.1.7-20260601/y2_v3.1.7-20260601
```

Important files:

```text
MT6582_Android_scatter.txt
boot.img
recovery.img
system.img
cache.img
userdata.img
lk.bin
preloader_eastaeon82_wet_kk.bin
installed-files.txt
```

Scatter findings:

```text
platform: MT6582
project: eastaeon82_wet_kk
storage: EMMC
boot_channel: MSDC_0
block_size: 0x20000
```

Interpretation:

- This is a full MT6582 firmware restore/update package.
- It is useful for recovery confidence.
- It should not be used to install `probe.apk` or early Rockbox builds.

## Boot And Recovery Ramdisk Findings

Both boot and recovery ramdisks use MTK-wrapped gzip cpio content. The ramdisks were unpacked under:

```text
09_vendor_firmware_extracted/boot_recovery_unpack
```

Important `default.prop` values:

```text
ro.secure=1
ro.debuggable=0
ro.adb.secure=1
persist.sys.usb.config=mass_storage
```

Interpretation:

- Normal boot defaults to mass storage USB only.
- ADB is secure and disabled by default.
- This matches the physical observation that plugging in normally does not immediately expose ADB.

## ADB And USB Clues

`init.usb.rc` contains many ADB-capable USB configurations. Examples:

```text
on property:sys.usb.config=adb
    start adbd

on property:sys.usb.config=mass_storage,adb
    start adbd

on property:sys.usb.config=mtp,adb
    start adbd

on property:sys.usb.config=mass_storage,adb,acm
    start adbd
```

Also:

```text
on property:persist.sys.usb.config=*
    setprop sys.usb.config $persist.sys.usb.config
```

Interpretation:

- ADB support is compiled into the firmware and init scripts.
- The blocker is getting the device to set an ADB-containing USB configuration or `adb_enabled=1` through a permitted stock path.
- The correct support question is: how can a Y2 user enable USB debugging or switch USB config to an ADB mode?

## Settings Findings

The stock Settings APK contains a normal Android 4.4 Development Settings screen.

Manifest exposes:

```text
Settings$DevelopmentSettingsActivity
android.settings.APPLICATION_DEVELOPMENT_SETTINGS
activity-alias: DevelopmentSettings
exported=true
fragment: com.android.settings.DevelopmentSettings
```

`DevelopmentSettings.java` includes:

```text
enable_adb
clear_adb_keys
verify_apps_over_usb
development_settings_enabled
adb_enabled
```

The ADB checkbox behavior is standard:

```text
Settings.Global.putInt(contentResolver, "adb_enabled", 1)
```

after accepting the warning dialog.

Interpretation:

- The firmware likely can enable ADB if the Development Settings activity can be reached.
- The problem is whether the Y2 launcher exposes that screen or whether a hidden route exists.

Settings also exposes:

```text
Settings$UsbSettingsActivity
android.settings.STORAGE_USB_SETTINGS
activity-alias: UsbSettings
exported=true
fragment: com.android.settings.deviceinfo.UsbSettings
```

`UsbSettings` uses `UsbManager.setCurrentFunction(function, makeDefault)`.

However, `mtk_usb_settings.xml` only defines:

```text
usb_mtp
usb_ptp
```

and `UsbSettingsExts` dynamically adds mass storage, charge-only, and BICR depending on system properties. It does not expose an ADB checkbox.

Interpretation:

- USB Settings may help inspect/switch MTP, PTP, mass storage, charge-only, or BICR.
- It is less promising than Development Settings for enabling ADB directly.

## PackageInstaller Findings

PackageInstaller exists and has the correct Android install intent filters.

```text
package: com.android.packageinstaller
activity: com.android.packageinstaller.PackageInstallerActivity
actions: android.intent.action.VIEW, android.intent.action.INSTALL_PACKAGE
schemes: content, file, package
APK MIME: application/vnd.android.package-archive
```

Interpretation:

- The Y2 can install APKs through normal Android PackageInstaller if a reachable UI sends the right intent.
- The failed physical test does not mean PackageInstaller is absent.

## FileManager Findings

The standalone MediaTek FileManager is present:

```text
package: com.mediatek.filemanager
activity: FileManagerOperationActivity
intent: MAIN + LAUNCHER
```

On file click, it does:

```text
Intent("android.intent.action.VIEW")
intent.setDataAndType(fileUri, mimeType)
startActivity(intent)
```

It resolves MIME through `MediaFile.getMimeTypeForFile(fileName)`.

Interpretation:

- The standalone MediaTek FileManager should be capable of dispatching an APK to PackageInstaller if `.apk` resolves to `application/vnd.android.package-archive`.
- The stock File Manager UI already tested on-device may be the launcher-integrated `com.innioasis.filemanager`, not this standalone MediaTek app.
- A safe next physical test is to look for a separate File Manager app entry or any route that opens `com.mediatek.filemanager`.

## Innioasis Updater Installer Findings

File:

```text
Y2/InnioasisUpdater_Setup_1.1.2.exe
```

Metadata:

```text
Product: Innioasis upgrade tool (Chinese product string in EXE metadata)
Company: Innioasis
Description: Innioasis upgrade tool setup (Chinese description string in EXE metadata)
```

7-Zip could not open it as a simple archive. A string scan did not reveal clean ADB, fastboot, or sideload clues; most hits looked like compressed/noisy data.

Interpretation:

- This appears to be the vendor firmware upgrade tool, matching the flashing tutorial.
- No evidence found that it provides normal APK sideload or ADB access.

## Best Next Steps

Physical, safe UI checks:

1. In stock Y2 Settings, look for About device and try the standard Android build-number/developer-options unlock flow if available.
2. Look for Developer options, USB debugging, Security, Unknown sources, Applications, and USB computer connection screens.
3. Look for a separate File Manager app entry distinct from the launcher-integrated file browser. If found, try opening `probe.apk` there.
4. If USB debugging can be enabled, test only:

```text
adb devices
adb install probe.apk
```

Support question:

```text
The Y2 firmware appears to contain Android Development Settings and ADB-capable USB init configurations, but normal boot defaults to mass_storage and ADB is secure/off. What is the supported way to enable USB debugging/ADB, or to launch PackageInstaller/install a normal APK on the Y2?
```

Do not do yet:

- Do not use Innioasis Updater to install the probe or Rockbox.
- Do not flash modified boot/system/recovery images.
- Do not write `/system`.
- Do not write `/proc/tpd_keys_enable`.
- Do not replace the stock launcher.
- Do not install Y1 firmware, Y1 updater payloads, or Y1 helper packages on Y2.
