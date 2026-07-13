# Y1 Rockbox Launch and Install Findings

Newest updates go at the top of this file.

## 2026-07-12 - Y1 Launch Model Compared to Y2 Goal

Status: documented

## Summary

The Y1 Rockbox path was not simply "copy an APK to storage and open it from File Manager."

The Y1 evidence points to two separate layers:

1. Install/provisioning layer:
   - Y1 Helper / Innioasis Updater, SP Flash Tool, MTKClient-style tooling, or ADB installs/provisions the Rockbox-enabled system.
   - Manual developer install uses ADB, root, `/system` keylayout edits, and `adb install`.
   - This is invasive and is not safe to copy directly to Y2.
2. Runtime launch/switching layer:
   - The Y1 Rockbox Android app is a normal APK package named `org.rockbox`.
   - It declares both `MAIN` + `LAUNCHER` and `MAIN` + `HOME` intent filters.
   - After install, Android can offer Rockbox as a launcher/home app.
   - Rockbox can return to stock through a Rockbox menu item.
   - Stock-to-Rockbox switching on Y1 is documented publicly as a long button chord, but that is a post-install installed-system behavior, not an APK install trigger.

## Local Source Evidence

Y1 Rockbox Android manifest:

```text
11_rockbox_android/rockbox-y1/android/AndroidManifest.xml
```

Key manifest behavior:

```text
package="org.rockbox"
RockboxActivity:
  android.intent.action.MAIN + android.intent.category.LAUNCHER
  android.intent.action.MAIN + android.intent.category.HOME + android.intent.category.DEFAULT
permissions:
  WRITE_EXTERNAL_STORAGE
  READ_PHONE_STATE
  VIBRATE
  ACCESS_SUPERUSER
  INTERNET
```

Y1 build/install behavior:

```text
11_rockbox_android/rockbox-y1/android/android.make
```

The build target creates `rockbox.apk`.

The `install` target runs:

```text
adb install -r $(APK)
```

The `launch` target runs:

```text
am start -a android.intent.action.MAIN -n org.rockbox/.RockboxActivity
```

Y1 runtime behavior:

```text
android/src/org/rockbox/RockboxActivity.java
android/src/org/rockbox/RockboxService.java
android/src/org/rockbox/Helper/ExternalAppsManager.java
```

Important runtime details:

- `RockboxActivity` starts `RockboxService`.
- `RockboxService` loads native Rockbox and uses `/sdcard/.rockbox`.
- `ExternalAppsManager` can list and launch installed Android apps.
- `RockboxService` contains root calls for shutdown and system time.
- `RockboxFramebuffer` contains a root `input keyevent POWER` path.

## Public Y1 Documentation Evidence

Public Y1 README / guide material confirms:

- Y1 recommended install path is Y1 Helper / Innioasis Updater.
- Linux/manual paths use SP Flash Tool or ADB.
- Manual developer install requires ADB enabled, root, `/system/usr/keylayout/Generic.kl` edits, `adb install`, and choosing Rockbox as launcher after reboot.
- Public switching flow is:
  - Rockbox to stock: `System > Reboot to Stock Firmware`
  - Stock to Rockbox: hold Back/Menu plus Play/Pause until the screen goes black

## Interpretation for Y2

Opening `probe.apk` from stock File Manager was only a low-risk first install-path test. It was not assumed to be how Y1 worked.

The Y2 project goal remains:

```text
Preserve stock firmware and add a safe Rockbox path that eventually allows stock/Rockbox switching.
```

However, the user-desired boot behavior:

```text
normal power-on -> stock
power-on with MENU held -> Rockbox
```

is not the same as the Y1 APK launcher model seen in the local source. That behavior likely requires boot/recovery/init/launcher-level integration, or a stock firmware component that already watches the button chord and chooses a mode. It should not be attempted until recovery, dump, and install paths are proven.

## Y2 Install Trigger Findings

Y2 firmware contains normal Android package installation components:

```text
/system/app/PackageInstaller.apk
/system/app/PackageInstaller.odex
/system/app/FileManager.apk
/system/app/DownloadProviderUi.apk
/system/app/DocumentsUI.apk
/system/priv-app/Settings.apk
```

Extracted `PackageInstaller.apk` manifest confirms it can receive normal Android APK install intents:

```text
com.android.packageinstaller.PackageInstallerActivity
  android.intent.action.VIEW
  android.intent.action.INSTALL_PACKAGE
  android.intent.category.DEFAULT
  data scheme: content
  data scheme: file
  data mimeType: application/vnd.android.package-archive
```

This means PackageInstaller exists and is capable of handling APK install intents. The current problem is that the stock File Manager path tested so far does not launch that intent.

The standalone MediaTek FileManager APK exists and has its own launcher activity:

```text
package: com.mediatek.filemanager
activity: FileManagerOperationActivity
intent: MAIN + LAUNCHER
```

This may be different from the launcher-integrated `com.innioasis.filemanager` UI already tested. If the standalone MediaTek FileManager is reachable from the stock app list or settings, it is a plausible next normal install trigger to test.

Extracted Settings manifest confirms activities exist for:

```text
android.settings.SECURITY_SETTINGS
android.settings.APPLICATION_SETTINGS
android.settings.APPLICATION_DEVELOPMENT_SETTINGS
android.settings.DEVICE_INFO_SETTINGS
```

These may expose unknown-sources or USB-debugging options if reachable through the Y2 stock UI.

## Next Safe Steps

1. Do not repeat the same launcher-integrated File Manager APK-open path.
2. On the Y2, inspect whether there is a separate stock File Manager app, app list, or settings screen that opens `com.mediatek.filemanager`.
3. Inspect stock Settings for:
   - Security / Unknown sources
   - Developer options
   - USB debugging
   - About device / build-number style developer-options unlock
4. If USB debugging is reachable and explicitly enabled, test:

```text
adb devices
adb install probe.apk
```

5. If ADB remains unavailable, continue offline investigation of the stock launcher and settings entry points before any device-modifying action.

## Safety Boundary

Do not use Y1 Helper, Y1 ROMs, Y1 installers, Y1 updater packages, SP Flash Tool writes, `/system` edits, root tools, launcher replacement, boot image modification, or firmware flashing on the Y2 at this stage.
