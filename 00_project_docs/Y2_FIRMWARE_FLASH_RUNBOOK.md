# Y2 Firmware Package Flash Runbook

Date: 2026-07-13

## Purpose

Use the Y1-style install method on the Y2, but with a Y2-specific package based on the official Y2 3.1.7 firmware.

This runbook is updated after the V9 package build and validation. V4 proved the package can flash and boot, but the stock launcher did not expose normal installed apps. V5 booted, but still opened the stock e-book UI because the generated flash zip contained a stale sparse `system.img`. V6 replaced stock `MyLauncher.apk` and then hung at the Innioasis logo on physical boot, so V6 is superseded and must not be reflashed. V7 preserved stock `MyLauncher.apk`, booted into stock UI, and wrote the boot marker from the system probe app. V8 preserved stock `MyLauncher.apk`, booted into stock UI, wrote the V8 launch marker, and automatically opened the probe UI after boot. V9 preserves stock `MyLauncher.apk` and expands input capture/logging.

The superseded v1/v2/v3/v4/v5/v6 prototype packages must not be used again for the next probe test. V7 and V8 are validated and physically passed. V8 proved the launch path, but hardware input capture remains unresolved. V9 is the current flash candidate for input capture.

```text
12_build_outputs/y2-probe-system-prototype-rom-v9-input.zip
```

V9 is not a Rockbox flash. It installs the harmless Y2 probe APK as a system app. V9 does not replace stock `MyLauncher.apk`; it keeps the V8 auto-launch behavior and writes input observations to `y2_probe_v9_input_marker.txt`.

## Current Flash Candidate

Prototype zip:

```text
12_build_outputs/y2-probe-system-prototype-rom-v9-input.zip
```

SHA-256:

```text
F9EDE166419A557DD8CDECCA4A108A7A811FC3247AAEB3E51356B3C9D5E58F0A
```

Validation report:

```text
00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V9_INPUT_VALIDATION.md
```

Validation result:

```text
Valid Y2 package shape: true
Y2 SP Flash config matches expected full-restore plan: true
Changed critical files vs official: none
Changed files vs official: system.img
```

Official stock `system.img` SHA-256:

```text
CA05F82CBB5374DC8C41163AA8C7276DE2F8AF4C56D7ADA7B6F2C581330A8455
```

Probe prototype `system.img` SHA-256:

```text
3676AF3337F6C57A1B1C96B56D0445F790BB5B06A5CF62E6199B704887616F0B
```

Injected system files:

```text
/app/Y2Probe.apk
```

Expected behavior:

```text
Stock UI should boot normally.
Boot receiver writes y2_probe_v9_input_marker.txt to shared storage.
After the 60-second boot marker, the probe service attempts to open the V9 probe UI.
Main menu entries remain unchanged; E-book is expected to remain the stock e-book UI.
The V9 screen title should be "Y2 V9 Input Capture Probe".
Input callbacks should be written to y2_probe_v9_input_marker.txt even if the visible screen cannot scroll.
```

Physical result:

```text
Stock UI booted.
Probe UI auto-launched.
F:\y2_probe_v8_launch_marker.txt confirmed BOOT_COMPLETED, 15s, 60s, launchActivity, and MainActivity:onCreate.
/storage/sdcard0 was visible, readable, and reported writable.
Hardware buttons and wheel did not visibly update the simple probe key log.
```

Dedicated result note:

```text
00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V8_PHYSICAL_RESULT.md
```

V7 verification hashes:

```text
Dumped V9 Y2Probe.apk: 81403A8BFFCC7F3C2FEAA475512F6B2F4238CCE9CE426C20A4D21A76B10AE4C9
Dumped MyLauncher.apk: AD39091E24CB0542FFEBF0D2E922860B3A51EA13B5A2F95233FED159F62CB1BD
Stock MyLauncher.apk:  AD39091E24CB0542FFEBF0D2E922860B3A51EA13B5A2F95233FED159F62CB1BD
```

## V7 Finding

V7 physically flashed after stock restore readiness, booted into the normal stock UI, exposed USB mass storage, and wrote `F:\y2_probe_v7_boot_marker.txt`. The marker confirmed `org.y2rockbox.probe` received `BOOT_COMPLETED` and wrote entries at boot start, 15 seconds, and 60 seconds with shared storage mounted.

## V8 Finding

V8 physically flashed after V7 success, booted into the normal stock UI, exposed USB mass storage, wrote `F:\y2_probe_v8_launch_marker.txt`, and auto-launched the visible probe UI. The marker confirmed `BOOT_COMPLETED:start`, `BOOT_COMPLETED:15s`, `BOOT_COMPLETED:60s`, `BootLogService:launchActivity`, and `MainActivity:onCreate` with `externalState=mounted`.

The visible probe screen confirmed `/storage/sdcard0` exists, is readable, and reports writable. Hardware key capture was not confirmed: button presses and wheel movement did not visibly update the probe key log, and the probe screen could not be scrolled by controls or touch.

## V9 Finding

V9 is built and validated offline, but not physically flashed yet. It keeps the V8 boot auto-launch behavior and adds broader input logging: `dispatchKeyEvent`, `onKeyDown`, `onKeyUp`, generic motion, touch, trackball, and media-button receiver paths. It writes to `y2_probe_v9_input_marker.txt` so physical testing does not depend on scrolling the visible UI.

## V6 Finding

V6 physically flashed but did not reach the normal UI. The device showed the Innioasis logo, then stayed on the logo after pinhole reset. ADB was not available from either local `adb.exe` copy while in that state. Treat V6 as failed and superseded.

## V5 Finding

V5 physically flashed and booted, but `E-book` still opened the stock e-book UI. Offline follow-up found the build script used the sparse compatibility tool with the wrong argument order:

```text
python3 y2_sparse_compat.py --rewrite-no-fill system.fill.img system.img
```

The tool expects the input image as the positional argument and the output after `--rewrite-no-fill`:

```text
python3 y2_sparse_compat.py system.fill.img --rewrite-no-fill system.img
```

Because the output directory had copied a base `system.img` before the rewrite step, V5 inspected the stale sparse image rather than replacing it. The modified raw image and dumped APK checks were real, but the flash zip's `system.img` stayed at SHA-256 `CEC46EF34288C11339E19DB98A7EBEB28612DCF4B8C9C12AE433E2C45F009A9F`. V6 force-removes stale sparse outputs before conversion and has a distinct `system.img` hash.

## Failed V2 Finding

Do not flash these superseded packages:

```text
12_build_outputs/y2-probe-system-prototype-rom.zip
12_build_outputs/y2-probe-system-prototype-rom-v2.zip
12_build_outputs/y2-probe-system-prototype-rom-v3-nofill.zip
12_build_outputs/y2-probe-system-prototype-rom-v4-nofill-0644.zip
12_build_outputs/y2-probe-system-prototype-rom-v5-ebook-probe.zip
12_build_outputs/y2-probe-system-prototype-rom-v6-ebook-activity-probe.zip
```

The v2 flash failed after `FormatAll` and early image download with:

```text
S_DA_SDMMC_WRITE_FAILED (3154)
```

Offline comparison showed all stock restore files matched except `system.img`. The likely package-format issue was sparse chunk compatibility:

```text
stock system.img: RAW + DONT_CARE chunks, no FILL chunks
v2 system.img:    RAW + FILL chunks
v4 system.img:    RAW + DONT_CARE chunks, no FILL chunks; probe APK mode 0644
```

See:

```text
00_project_docs/Y2_FAILED_PROTOTYPE_FLASH_ANALYSIS.md
```

## Safety Rules

Do not use any Y1 package, scatter, preloader, or updater output.

Do not flash Rockbox yet.

Do not continue if validation reports any changed critical file:

```text
preloader_eastaeon82_wet_kk.bin
MBR
EBR1
EBR2
lk.bin
boot.img
recovery.img
secro.img
```

Keep the official stock package ready before starting:

```text
Y2/y2_v3.1.7-20260601/y2_v3.1.7-20260601
```

## Pre-Flight

Run these from the repo root before plugging in the Y2:

```powershell
python 00_tools\y2_firmware_validator.py "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601" --official-root "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601" --fail-on-critical-diff
python 00_tools\y2_firmware_validator.py "12_build_outputs\y2-probe-system-prototype-rom-v9-input.zip" --official-root "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601" --out-md "00_project_docs\Y2_PROBE_SYSTEM_PROTOTYPE_V9_INPUT_VALIDATION.md" --out-json "12_build_outputs\y2-probe-system-prototype-v9-input-fullraw\validation.json" --fail-on-critical-diff
python 00_tools\y2_sparse_compat.py "12_build_outputs\y2-probe-system-prototype-v9-input-fullraw\system.img"
Get-FileHash "12_build_outputs\y2-probe-system-prototype-rom-v9-input.zip" -Algorithm SHA256
```

Expected hash:

```text
F9EDE166419A557DD8CDECCA4A108A7A811FC3247AAEB3E51356B3C9D5E58F0A
```

## Physical Session Outline

Only plug in the Y2 when ready to do the physical flash session.

1. Charge the Y2 sufficiently.
2. Confirm the official stock restore package and prototype zip are both present.
3. Open Innioasis Updater.
4. Use the same supported package-selection path from the Innioasis Y2 recovery PDF.
5. Select:

```text
12_build_outputs/y2-probe-system-prototype-rom-v9-input.zip
```

6. Start flashing only after verifying the selected filename is the probe prototype zip.
7. Fully power off the Y2.
8. Connect USB when the updater asks for it.
9. If the flasher does not detect the Y2, press the pinhole reset while the cable remains connected. This was the recovery sequence that made stock restore detection work.
10. Let the updater complete to 100%.
11. Do not interrupt the cable or app during flashing.

## Expected First Boot

After flashing, boot normally into stock UI.

Expected outcome:

- Stock UI still boots.
- Probe app is installed as a system app.
- Main menu entries remain visually the same.
- `E-book` remains the stock e-book UI.
- After boot/media scan, USB mass storage may expose `y2_probe_v9_input_marker.txt` at the root of shared storage.
- The probe UI should show `Y2 V9 Input Capture Probe`.

If V9 boots:

- Do not immediately flash Rockbox.
- Record whether the normal stock UI appears.
- Press each hardware button and rotate the wheel while the V9 probe UI is focused.
- Connect USB mass storage and check for `y2_probe_v9_input_marker.txt`.
- If the marker exists, copy or report its contents.
- If the marker does not exist, record whether USB storage still works and whether stock e-book/file-manager behavior is normal.

## Recovery If The Prototype Fails

Use the official Innioasis Y2 recovery PDF and official stock package:

```text
Y2/y2_v3.1.7-20260601/y2_v3.1.7-20260601
```

The stock restore package validation report is:

```text
00_project_docs/Y2_FIRMWARE_PACKAGE_VALIDATION.md
```

## Stop Conditions

Stop immediately if:

- Innioasis Updater selects the wrong package.
- The package name mentions Y1.
- The package validation fails.
- Windows repeatedly disconnects/reconnects outside the expected MediaTek flashing flow.
- The updater reports a scatter/preloader mismatch.
- The updater reports any format/download error.

Do not attempt a Rockbox package until a V9-style input probe proves how the Y2 buttons and wheel can be captured outside the stock launcher.
