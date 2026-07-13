# Probe APK Device Test Checklist

Newest updates go at the top of this file.

## 2026-07-13 - USB Storage Off Reconnect ADB Check

Status: completed; ADB still not exposed

Host/device state:

```text
Y2 powered on: yes
USB storage mode: turned off before reconnect
F: visible: yes, placeholder only
G: visible: yes, placeholder only
F:/G: filesystem, size, free space: not reported
Windows USB identity: Linux File-CD Gadget USB Device entries still present
```

ADB result:

```text
adb devices -l: no devices listed
adb get-state: error: no devices/emulators found
```

Interpretation:

- Turning USB storage off removes readable storage access but does not expose ADB.
- The powered-on USB route has now been checked in both storage-on and storage-off states.
- Probe install remains blocked.

## 2026-07-13 - Powered-On USB Storage ADB Check

Status: completed; ADB not exposed while USB storage is active

Host/device state:

```text
Y2 powered on: yes
Internal storage mounted: F:\
MicroSD mounted: G:\
Windows USB identity: USB Mass Storage Device / Linux File-CD Gadget USB Device
PNP ID: USB\VID_0BB4&PID_0001\0123456789ABCDEF
F: filesystem: FAT32
G: filesystem: FAT32
```

ADB result:

```text
adb devices -l: no devices listed
adb get-state: error: no devices/emulators found
```

Probe APK confirmation:

```text
F:\probe.apk size: 12698 bytes
G:\probe.apk size: 12698 bytes
F:\probe.apk SHA-256: 964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56
G:\probe.apk SHA-256: 964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56
```

Interpretation:

- The powered-on USB storage mode exposes internal storage and microSD only.
- It does not expose ADB.
- `probe.apk` is correctly present on both volumes, but install remains blocked because File Manager will not dispatch APKs and ADB is absent.

Next:

- Stop USB storage on the Y2, or safely eject/disconnect and reconnect without starting USB storage, then rerun `adb devices -l`.
- Do not run `adb install` unless a device appears in `adb devices`.

## 2026-07-13 - Stock UI Inspection Results

Status: completed; no stock UI install/ADB trigger found

Device state:

```text
Date: 2026-07-13
Firmware: 3.1.7
Battery level: 69 percent
MicroSD inserted: yes, external SD card inserted
```

Settings results:

```text
Settings opens: yes
About/device info present: limited storage/version screen only
Reported storage/version text: total 124 GB, used 67.9 GB, available 56.6 GB, system version 3.1.7
Build number visible: no
Build number repeated-click unlock possible: no
Developer options present: no
USB debugging present: no
USB debugging can be enabled: no exposed control
Security settings present: no
Unknown sources present: n/a
Unknown sources can be enabled: n/a
Applications settings present: n/a
USB computer connection/settings present: only a control to start USB storage
MTP option present: unsure / not clearly exposed
PTP option present: unsure / not clearly exposed
Mass storage option present: yes, start USB storage exposes internal storage and SD card to computer
Charge-only option present: powered-off charge-only is possible, but it also exposes preloader behavior
BICR/CD-ROM option present: unsure / not clearly exposed
```

App/menu results:

```text
Separate File Manager app visible: only the main-menu File Manager section
Separate File Manager looks different from stock launcher file browser: no
File Manager can browse internal storage: yes
File Manager can browse microSD: yes
PackageInstaller appears when opening probe.apk: no
Exact message if blocked: no error message; probe.apk cannot be opened
```

Interpretation:

- The visible Settings UI is limited and does not expose the Android Development Settings, Security, Unknown sources, Applications, or USB debugging routes found offline in the firmware.
- The visible File Manager remains the same stock path already tested; it can browse storage but does not dispatch `probe.apk` to PackageInstaller.
- Probe install, keycode readout, and storage readout remain blocked.
- Do not repeat this stock UI path unless a new hidden menu, button sequence, or support-provided procedure is found.

Next:

- Send or adapt `00_project_docs/INNIOASIS_SUPPORT_ADB_INSTALL_EMAIL.md` with these concrete UI results.
- Continue offline research for hidden activity launchers, vendor button sequences, or support-provided ADB/APK access.
- Keep Rockbox install blocked.

## 2026-07-13 - Next Device Session Prepared

Status: ready for physical UI inspection

Prepared artifact:

```text
12_build_outputs/y2-key-storage-probe/probe.apk
SHA-256: 964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56
```

Current host status:

```text
adb is not available on PATH.
No adb.exe found at the usual Android SDK platform-tools paths checked.
```

Use the dedicated runbook:

```text
00_project_docs/Y2_NEXT_DEVICE_SESSION_RUNBOOK.md
```

Next physical sequence:

1. Inspect stock Settings for About device, Developer options, USB debugging, Security, Unknown sources, Applications, and USB connection settings.
2. Look for a separate File Manager app that may be the standalone MediaTek FileManager.
3. If PackageInstaller appears when opening `probe.apk`, record the screen before continuing.
4. If USB debugging can be enabled, install Android SDK Platform Tools on the host or otherwise locate `adb.exe`, then run `adb devices`.
5. If ADB lists the Y2, install only `probe.apk`.

## 2026-07-12 - File Manager Install Path Results

Status: tested and failed for the tried paths

Confirmed results:

```text
Date: 2026-07-12
Firmware: stock Y2 3.1.7
APK filename: probe.apk
Internal storage tested: yes
MicroSD tested: yes
Did File Manager see APK: yes
Internal storage + center/right/play-pause opened PackageInstaller: no
MicroSD + center/right/play-pause opened PackageInstaller: no
Unknown sources prompt/message: none
Install result: blocked; probe app not installed
```

Current interpretation:

- The File Manager path is no longer just unproven; it failed for both storage locations and the short filename.
- Key event and storage readout tests remain blocked until the probe app can be installed by another normal Android path.
- Do not keep retrying the same File Manager path unless a new stock UI interaction is discovered.

Next install-path checks:

1. Inspect stock Settings for `Unknown sources`, `Developer options`, or `USB debugging`.
2. If USB debugging is available and explicitly chosen, verify host visibility with `adb devices`.
3. If ADB sees the device, install only the harmless probe APK with `adb install probe.apk`.
4. If ADB is unavailable, pause device attempts and continue offline inspection of installer-related stock APKs.

## 2026-07-12 - First Physical Y2 Test Script

Status: partially executed; File Manager install path failed

This checklist is for the first session that uses the actual Y2. It assumes the device has not been modified and ADB is still unavailable.

## Pre-Test Rules

- Use only the probe APK:
  - `12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk`
- Do not install Rockbox yet.
- Do not run Y1 packages, Y1 installers, firmware updaters, or flashing tools.
- Do not write `/system`.
- Do not write `/proc/tpd_keys_enable`.
- Do not attempt launcher replacement.

## Install Path Test

The original File Manager APK-open path below has already failed for both internal storage and microSD using `probe.apk`. Keep this section only as historical procedure; do not repeat it unless a new interaction path is found.

1. Charge the Y2.
2. Copy `y2-key-storage-probe-debug.apk` to visible internal storage or microSD using normal USB mass storage/media transfer behavior if available.
3. On the Y2, open the stock File Manager.
4. Tap the APK.
5. Confirm whether PackageInstaller opens.
6. If Android blocks unknown sources, record the exact message and do not bypass anything unless the user explicitly chooses to enable that setting.

Record:

```text
Date:
Firmware:
Install source used:
Did File Manager see APK:
Did PackageInstaller open:
Unknown sources prompt/message:
Install result:
```

## Key Event Test

Status: blocked until the probe app can be installed and opened.

Open the probe app and press each control once.

Expected keycodes:

```text
wheel/up movement      -> 19
wheel/down movement    -> 20
left / previous        -> 21
right / next           -> 22
back                   -> 4
play / pause           -> 85
center / OK            -> 66
volume up              -> 24
volume down            -> 25
```

Record:

```text
19 observed:
20 observed:
21 observed:
22 observed:
4 observed:
85 observed:
66 observed:
24 observed:
25 observed:
Unexpected keycodes:
Buttons that wake screen:
Buttons swallowed by Android/system:
```

## Storage Visibility Test

Status: blocked until the probe app can be installed and opened.

Use the probe storage readout only. Do not modify files.

Expected paths:

```text
/storage/sdcard0
/storage/sdcard0/Music
/storage/sdcard1
/storage/sdcard1/Music
```

Record:

```text
/storage/sdcard0 exists:
/storage/sdcard0 readable:
/storage/sdcard0/Music exists:
/storage/sdcard1 exists:
/storage/sdcard1 readable:
/storage/sdcard1/Music exists:
MicroSD inserted:
Notes:
```

## Pass Criteria

- Probe installs through normal Android package installation.
- Probe opens as a normal app.
- All required Y2 keycodes are observed or any differences are documented.
- Internal storage visibility is confirmed.
- microSD visibility is confirmed if a card is inserted.
- No firmware, partition, launcher, `/system`, or `/proc` modification occurred.
