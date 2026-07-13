# Y2 Next Device Session Runbook

Date: 2026-07-13

Purpose:

- Find a safe stock Android route to install the harmless probe APK.
- Do not install Rockbox yet.
- Do not use firmware flashing, updater tools, `/system`, `/proc`, or launcher replacement.

## 2026-07-13 Powered-On USB Storage ADB Result

This test was run with the Y2 powered on and mounted as storage.

Result:

```text
Internal storage: F:\
MicroSD: G:\
Windows USB identity: USB Mass Storage Device / Linux File-CD Gadget USB Device
PNP ID: USB\VID_0BB4&PID_0001\0123456789ABCDEF
adb devices -l: no devices listed
adb get-state: error: no devices/emulators found
```

Probe APK state:

```text
F:\probe.apk: 12698 bytes, SHA-256 964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56
G:\probe.apk: 12698 bytes, SHA-256 964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56
```

Conclusion:

- Active USB storage mode is storage-only, not ADB.
- Do not run `adb install` in this state.
- Next ADB check requires stopping USB storage on the Y2 or reconnecting in a non-storage powered-on state.

## 2026-07-13 Session Result

This runbook was executed against stock firmware 3.1.7.

Result:

```text
Settings: opens, but only limited storage/version info was visible.
Developer options: not visible.
USB debugging: not visible.
Security / Unknown sources: not visible.
Applications settings: not visible.
USB mode: start USB storage only.
File Manager: browses internal storage and microSD.
probe.apk: cannot be opened.
PackageInstaller: did not appear.
Error message: none.
```

Conclusion:

- The visible stock UI did not expose an install or ADB route.
- Do not repeat this runbook unchanged unless a new hidden menu, button sequence, or support-provided route is found.

## Prepared Artifact

Use this APK only:

```text
12_build_outputs/y2-key-storage-probe/probe.apk
```

SHA-256:

```text
964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56
```

This is a copy of:

```text
12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk
```

## Host Check

Current workstation status:

```text
adb is not available on PATH.
No adb.exe found at the usual Android SDK platform-tools paths checked.
```

Before any ADB-based test, install or locate Android SDK Platform Tools and run:

```text
adb devices
```

Do not run `adb install` unless USB debugging has been explicitly enabled on the Y2 and `adb devices` shows the device.

## Device UI Inspection

On the stock Y2, inspect and record each item below.

```text
Date:
Firmware:
Battery level:
MicroSD inserted:
```

Settings checks:

```text
Settings opens:
About device present:
Build number visible:
Build number repeated-click unlock possible:
Developer options present:
USB debugging present:
USB debugging can be enabled:
Security settings present:
Unknown sources present:
Unknown sources can be enabled:
Applications settings present:
USB computer connection/settings present:
MTP option present:
PTP option present:
Mass storage option present:
Charge-only option present:
BICR/CD-ROM option present:
Notes:
```

App/menu checks:

```text
Separate File Manager app visible:
Separate File Manager looks different from stock launcher file browser:
File Manager can browse internal storage:
File Manager can browse microSD:
PackageInstaller appears when opening probe.apk:
Exact message if blocked:
Notes:
```

## Safe Install Attempts

Attempt in this order only.

1. If a separate File Manager app exists, use it to open `probe.apk`.
2. If Android shows PackageInstaller, record the screen before continuing.
3. If Android blocks unknown sources, record the exact message.
4. If Security -> Unknown sources exists and you choose to enable it, retry `probe.apk`.
5. If USB debugging can be enabled, connect to PC and run `adb devices`.
6. If ADB lists the Y2, install only:

```text
adb install probe.apk
```

Stop if any step asks for firmware update, formatting, factory reset, flashing, or privileged/system changes.

## Probe Validation

After probe install and launch, record keycodes:

```text
wheel/up movement:
wheel/down movement:
left / previous:
right / next:
back:
play / pause:
center / OK:
volume up:
volume down:
Unexpected keycodes:
Buttons that wake screen:
Buttons swallowed by Android/system:
```

Record storage visibility:

```text
/storage/sdcard0 exists:
/storage/sdcard0 readable:
/storage/sdcard0/Music exists:
/storage/sdcard1 exists:
/storage/sdcard1 readable:
/storage/sdcard1/Music exists:
Notes:
```

## Stop Conditions

Stop immediately and document if:

- PackageInstaller cannot be reached.
- ADB cannot see the device after USB debugging is enabled.
- The device asks to format, update, restore, or flash firmware.
- Any step requires root, `/system`, `/proc`, or replacing the launcher.
- Any Y1 package/tool appears to be involved.

## After Session

Update:

```text
00_project_docs/PROGRESS.md
00_project_docs/ROADMAP.md
00_project_docs/SAFE_INSTALL_PATH_NOTES.md
00_project_docs/PROBE_APK_DEVICE_TEST_CHECKLIST.md
```

Do not proceed to Rockbox until probe install, keycodes, and storage visibility are recorded.
