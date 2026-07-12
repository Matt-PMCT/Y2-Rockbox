# Probe APK Device Test Checklist

Newest updates go at the top of this file.

## 2026-07-12 - First Physical Y2 Test Script

Status: ready, not executed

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
