# Safe Install Path Notes

Newest updates go at the top of this file.

## 2026-07-12 - SD Card File Manager Test: APK Visible, Not Launchable

Physical Y2 test result:

```text
Date: 2026-07-12
Firmware: stock Y2 3.1.7
Install source used: root of microSD card
Did File Manager see APK: yes
Did PackageInstaller open: no
Unknown sources prompt/message: none
Install result: APK is visible on SD card but cannot be opened from File Manager
```

Additional input attempts:

```text
center press: did not open APK
play/pause: did not open APK
right arrow: did not open APK
```

Interpretation:

- Copying the APK to the SD card root and unplugging the Y2 was the correct first test.
- SD-card visibility is confirmed.
- Normal PackageInstaller launch from stock File Manager is not proven.
- This currently looks like a stock File Manager activation/file-association limitation, not proof that the APK itself is invalid.

Next safe tests:

- Try the same APK on internal storage if USB exposes it.
- Try a shorter filename such as `probe.apk`.
- Continue avoiding firmware updater paths, flashing, `/system`, `/proc`, and launcher replacement.

## 2026-07-12 - Probe APK Ready, Install Still Blocked

Built local artifact:

```text
12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk
```

Verified manifest properties:

```text
package: org.y2rockbox.probe
minSdkVersion: 19
targetSdkVersion: 19
permission: android.permission.READ_EXTERNAL_STORAGE
launch category: android.intent.category.LAUNCHER
```

Not present:

```text
android.intent.category.HOME
android.permission.ACCESS_SUPERUSER
```

Do not install yet unless the user explicitly approves a normal APK install test.

## 2026-07-12 - Offline Firmware Evidence

Current assumption:

```text
ADB is not available in normal powered-on USB mode.
APK installation from storage is not yet proven.
```

Offline firmware inventory shows:

```text
/system/app/PackageInstaller.apk
/system/app/PackageInstaller.odex
/system/app/FileManager.apk
/system/priv-app/DefaultContainerService.apk
/system/bin/installd
```

Interpretation:

- The firmware includes normal Android package-install components.
- The firmware includes a file manager APK.
- This suggests APK install from storage may be possible, but it is not proven from offline files alone.

Safe next investigation:

- With the Y2 powered normally, inspect whether stock File Manager can browse internal storage or microSD and open an APK.
- Do not use the official firmware updater as an APK install path.
- Do not flash, sideload firmware, write partitions, or replace the launcher.
- If Android shows an install confirmation screen, stop and document the exact screen before installing anything.

First APK to try, only after approval:

```text
12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk
```

This probe is intentionally harmless:

- no root permission
- no HOME intent
- no `/system` writes
- no `/proc` writes
- no firmware or partition access
