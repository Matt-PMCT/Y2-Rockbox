# Y2 APK Load Route Audit

Date: 2026-07-13

## Current Result

No usable APK load route has been found on stock Y2 firmware 3.1.7.

This does not mean the Android package stack is absent. It means every reachable route tested so far fails before PackageInstaller can be launched.

## Confirmed Physical Results

- Stock File Manager can browse internal storage and microSD.
- `probe.apk` is visible on both storage roots.
- Opening `probe.apk` from the visible File Manager does not launch PackageInstaller.
- No unknown-sources prompt appears.
- No error message appears.
- Powered-on USB storage exposes `USB\VID_0BB4&PID_0001` / Linux File-CD Gadget only.
- `adb devices -l` is empty in powered-on storage mode and storage-off reconnect mode.
- HTC-style mass-storage ADB-enable commands `-htc` and `-htcums` did not expose ADB.
- Powered-off/preloader states are MediaTek low-level interfaces, not Android ADB.

## Firmware Components That Exist

PackageInstaller exists:

```text
package: com.android.packageinstaller
activity: com.android.packageinstaller.PackageInstallerActivity
actions: VIEW, INSTALL_PACKAGE
schemes: content, file, package
APK MIME: application/vnd.android.package-archive
```

Standalone MediaTek FileManager exists:

```text
package: com.mediatek.filemanager
activity: FileManagerOperationActivity
intent: MAIN + LAUNCHER
```

Android Settings contains useful exported activity surfaces:

```text
DevelopmentSettings
UsbSettings
SecuritySettings
ManageApplications
```

## Key Blocker

The useful Android components are present, but no stock Y2 UI route has been found that launches them.

The visible stock launcher is `com.innioasis.y2` and its integrated file manager activities are not exported as general external launch targets. The standalone MediaTek FileManager is launcher-addressable by manifest, but it is not visible/reachable from the tested stock UI.

## Y1 Updater Comparison

Y1 updater APK/Smart Drop features do not solve this first-access problem.

Evidence from the updater source:

- APK install worker uses `adb install -r`.
- Smart Drop installs APKs by calling the same ADB install path.
- Fast Update expects root/ADB and `/data/data/update/update.sh`.
- `update.sh` remounts `/system`, copies Rockbox into `/system/app`, changes keylayouts/init scripts, and reboots.

Interpretation:

- Y1 app/APK convenience features assume ADB or a prepared rooted system.
- Y1 first install is firmware-package level, not a stock File Manager APK load.
- Copying Y1 means building a Y2-specific firmware package path, not discovering a ready APK installer.

## Remaining Plausible APK Load Routes

These are the only app-first routes still worth considering:

1. Innioasis support provides a hidden stock key/menu sequence for Developer Options, USB debugging, PackageInstaller, or standalone FileManager.
2. A yet-unfound stock UI gesture opens `com.mediatek.filemanager.FileManagerOperationActivity`.
3. A future read-only dump reveals a vendor config/property that exposes Development Settings or FileManager without modifying firmware.

## Closed Routes

- Repeating visible File Manager APK open.
- Repeating powered-on USB storage `adb devices`.
- Repeating storage-off reconnect `adb devices`.
- Repeating HTC mass-storage ADB-enable commands in the same USB state.
- Testing ADB during powered-off preloader; that is not Android ADB.
- Running Y1 helper/updater APK install flows; they require ADB first.

## Safe Next Step

Continue offline package/installer analysis and prepare for a read-only physical backup session.

Do not flash, format, write partitions, install Rockbox, or run generated MTK/SP Flash commands until stock backup/restore confidence exists.
