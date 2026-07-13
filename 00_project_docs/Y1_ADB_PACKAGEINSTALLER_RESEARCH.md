# Y1 ADB and PackageInstaller Research

Date: 2026-07-13

## Question

Was there an ADB, PackageInstaller, or hidden app-install route on the Innioasis Y1 that can help unblock Y2 Rockbox bring-up?

## Short Answer

Y1 did have usable ADB and APK install workflows, but the evidence does not show a simple stock File Manager -> PackageInstaller route.

The useful finding is more specific:

- Y1 clean Rockbox installation was firmware/updater-level, not APK-open-from-storage.
- Post-install or prepared Y1 systems exposed ADB for remote control, screenshots, app install, Smart Drop, and Fast Update.
- A public "ADB enabled Y1 Stock ROM" exists, which strongly suggests ADB was enabled by firmware image preparation rather than a hidden stock UI trick.
- The Y2's stock USB identity is `VID_0BB4&PID_0001`, and the bundled MTKClient code contains HTC-style mass-storage ADB-enable commands for `f_mass_storage.c` devices. These were tested on the Y2 in the current powered-on storage state and did not expose ADB.

## Public Y1 Evidence

### Clean install path

The current public Innioasis guide installs both original firmware and Rockbox through Innioasis Updater using a powered-off install/restore flow:

- choose Y1
- choose Original Software or Rockbox ROM
- click Install / Restore
- power off the Y1
- connect USB
- let the updater install the ROM

Source:

```text
https://innioasis.app/guide.html
```

The guide documents PackageInstaller neither as the clean install route nor as the Rockbox install route.

### ADB after preparation

Innioasis troubleshooting says Updater uses three connection styles:

- USB Storage Mode for copying files
- ADB over USB or Wi-Fi for Smart Drop previews, screenshots, remote control, and Fast Update
- powered-off install/restore for full firmware or `rom.zip`, with no ADB required

Source:

```text
https://innioasis.app/Troubleshooting/
```

This means ADB is real in the Y1 ecosystem, but not necessarily present on a clean stock device.

### Y1 Remote Control / helper behavior

Local updater source includes `y1_helper.py`, which provides:

```text
adb install -r <apk>
adb shell monkey -p <package> -c android.intent.category.LAUNCHER 1
adb shell am start -n com.android.settings/.Settings
adb shell input keyevent ...
adb pull /dev/graphics/fb0
```

This confirms Y1 Helper could install APKs and launch apps, but only after ADB was already reachable.

Relevant local file:

```text
13_external_tools/Innioasis-Updater/y1_helper.py
```

### ADB-enabled stock ROM

A public repository describes an ADB-enabled Y1 stock ROM:

```text
https://github.com/ryan-specter/y1-stock-rom-type-b
```

Repository description:

```text
Y1 Helper / ADB enabled Y1 Stock ROM for those whose scroll wheel stopped working. - Can then be updated to 2.1.9 from Y1 Helpers apps menu, or by installing the 2.1.9 APK manually via adb.
```

The release contains a full `rom.zip`, not just an APK:

```text
boot.img
system.img
userdata.img
MT6572_Android_scatter.txt
preloader_g368_nyx.bin
```

Local inspected copy:

```text
13_external_tools/y1-stock-rom-type-b-1.7.6-rom.zip
13_external_tools/y1_stock_adb_rom_extract/
```

This supports the model that Y1 ADB enablement was baked into or enabled by a prepared firmware image.

## Y1 Firmware Findings

The inspected Y1 ADB-enabled ROM contains normal Android package install components:

```text
/system/app/PackageInstaller.apk
/system/app/PackageInstaller.odex
/system/app/Settings.apk
/system/app/Settings.odex
/system/app/com.innioasis.y1_1.7.6.apk
```

The Y1 PackageInstaller manifest accepts normal APK install intents:

```text
com.android.packageinstaller.PackageInstallerActivity
android.intent.action.VIEW
android.intent.action.INSTALL_PACKAGE
scheme: content
scheme: file
mimeType: application/vnd.android.package-archive
```

The Y1 Settings manifest exports the same useful activity surfaces we have seen on Y2:

```text
android.settings.DEVICE_INFO_SETTINGS
android.settings.APPLICATION_SETTINGS
android.settings.SECURITY_SETTINGS
android.settings.APPLICATION_DEVELOPMENT_SETTINGS
com.android.settings.APPLICATION_DEVELOPMENT_SETTINGS
Settings$UsbSettingsActivity
```

The Y1 stock app itself is privileged and requests:

```text
android.permission.WRITE_SETTINGS
android.permission.WRITE_SECURE_SETTINGS
android.permission.MOUNT_UNMOUNT_FILESYSTEMS
android.permission.WRITE_MEDIA_STORAGE
```

But its manifest does not expose an obvious public activity for ADB setup, PackageInstaller launching, or generic APK opening. The only normal exported launcher activity is:

```text
com.innioasis.y1.activity.MainActivity
```

## Updater Source Findings

The modern Innioasis Updater detects and consumes ADB; it does not appear to enable ADB from nothing.

Key behavior:

- lists `adb devices`
- prefers device ID `0123456789ABCDEF` for USB ADB
- accepts Wi-Fi ADB devices on `:5555`
- checks root with `adb shell su -c id`
- pushes `update.sh` to `/data/data/update/update.sh`
- checks `/storage/sdcard0/.fastupdate`

Relevant local file:

```text
13_external_tools/Innioasis-Updater/firmware_downloader.py
```

No match was found in the updater source for a generic:

```text
settings put global adb_enabled
persist.sys.usb.config=...,adb
setprop service.adb.tcp.port
stop adbd / start adbd
```

Interpretation:

The updater can prepare Fast Update after ADB exists. It is not the missing first ADB trigger.

## New Y2 Lead: HTC-Style Mass-Storage ADB Enable

The Y2's normal powered-on USB storage identity has been recorded as:

```text
USB\VID_0BB4&PID_0001\0123456789ABCDEF
Linux File-CD Gadget USB Device
```

`0BB4` is HTC's USB vendor ID. The bundled MTKClient code includes a mass-storage SCSI command path named `send_htc_adbenable`.

Relevant local files:

```text
13_external_tools/Innioasis-Updater/mtkclient/Library/Connection/usbscsi.py
13_external_tools/Innioasis-Updater/mtkclient/Library/Connection/usblib.py
```

The code comment says:

```text
Len 0x6, Command 0x16, "HTC" 01 = Enable, 02 = Disable
Flag values:
  1: Enable adb daemon from mass_storage
  2: Disable adb daemon from mass_storage
```

The CLI shape is:

```text
$env:PYTHONPATH=(Resolve-Path "13_external_tools\Innioasis-Updater").Path
python "13_external_tools\Innioasis-Updater\mtkclient\Library\Connection\usbscsi.py" -vid 0x0bb4 -pid 0x0001 -htc
python "13_external_tools\Innioasis-Updater\mtkclient\Library\Connection\usbscsi.py" -vid 0x0bb4 -pid 0x0001 -htcums
```

Result on 2026-07-13:

```text
Baseline adb devices -l: no devices listed
Both helper commands returned without an error message.
Final adb devices -l: no devices listed
Final Windows USB identity: unchanged mass-storage/File-CD Gadget
```

Interpretation:

The HTC-style mass-storage ADB-enable commands did not expose ADB on this Y2 in the tested powered-on USB storage state. Do not repeat the same test unless the Y2 is in a meaningfully different USB state or Innioasis support provides a specific reason.

## Risk Interpretation

The HTC-style command is not a partition write, firmware flash, or APK install. It is still an active USB command to the device's mass-storage gadget, so it should not be treated as read-only.

Possible outcomes:

- no effect
- transient ADB interface appears
- USB mass-storage disconnects/re-enumerates
- the device ignores the command
- the device resets or exits storage mode

Known safety constraints before any attempt:

- do not run while Windows has open file handles on Y2 storage
- safely eject/stop USB storage first if possible
- have `adb devices -l` watch ready
- have Windows USB device watch ready
- do not run `adb install` automatically after the command
- first ADB action, if ADB appears, should be `adb devices -l` only

## Recommended Next Physical Test

1. Connect the Y2 powered on in the same stock USB storage state that presents `VID_0BB4&PID_0001`.
2. Confirm ADB is still empty:

```text
00_tools/android-sdk/platform-tools/adb.exe devices -l
```

3. Confirm the storage gadget is present:

```powershell
Get-PnpDevice -PresentOnly | Where-Object {
  $_.InstanceId -like 'USB\VID_0BB4&PID_0001*' -or
  $_.FriendlyName -like '*Linux File-CD Gadget*'
}
```

4. Safely eject/close Explorer windows for the Y2 storage volumes.
5. If explicitly approved and a different USB state is being tested, run only the HTC mass-storage ADB-enable command.
6. Immediately rerun:

```text
00_tools/android-sdk/platform-tools/adb.exe devices -l
```

7. If a device appears, stop and document authorization state. Do not install Rockbox.

## Current Conclusion

Y1 does not reveal a normal stock PackageInstaller route that we can copy directly.

The practical Y1 lesson is:

```text
ADB was available after preparation, and once ADB existed, APK install was easy.
```

The best Y2-specific non-flash lead, the `0BB4:0001` mass-storage ADB-enable possibility, has now been tested in the normal powered-on storage state and did not expose ADB.

The remaining practical lesson from Y1 is that its installer path is firmware-level preparation first, then ADB/app management after preparation. Copying Y1 means building a Y2-specific firmware-package installer, not simply reusing an APK installer.
