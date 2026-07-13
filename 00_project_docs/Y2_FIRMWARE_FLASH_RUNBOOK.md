# Y2 Firmware Package Flash Runbook

Date: 2026-07-13

## Purpose

Use the Y1-style install method on the Y2, but with a Y2-specific package based on the official Y2 3.1.7 firmware.

This runbook is updated after the V5 physical result and V6 offline rebuild. V4 proved the package can flash and boot, but the stock launcher did not expose normal installed apps. V5 booted, but still opened the stock e-book UI because the generated flash zip contained a stale sparse `system.img`.

The superseded v1/v2/v3/v4/v5 prototype packages must not be used again for the next probe test. The current offline candidate is:

```text
12_build_outputs/y2-probe-system-prototype-rom-v6-ebook-activity-probe.zip
```

It is not a Rockbox flash yet. It installs the harmless Y2 probe APK as a system app and patches stock `MyLauncher.apk`. V6 keeps the V5 main-menu patch and adds a fallback hook in `com.innioasis.y1.ebook.ui.main.MainActivity.onResume()` so the stock e-book activity immediately opens the probe if the visible `E-book` route reaches that activity.

## Current Package

Prototype zip:

```text
12_build_outputs/y2-probe-system-prototype-rom-v6-ebook-activity-probe.zip
```

SHA-256:

```text
52252350743E9599845B39BAA1D89E58BBC46748A328B4FF0B464655FFAE137D
```

Validation report:

```text
00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V6_EBOOK_ACTIVITY_PROBE_VALIDATION.md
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
3E811FEF52DF0C1031D7760D465A27C6732B88D9F9514A3E3365F3AF30D9ABD2
```

Injected system files:

```text
/app/Y2Probe.apk
/priv-app/MyLauncher.apk
```

Expected launcher behavior:

```text
Main menu -> E-book opens org.y2rockbox.probe.MainActivity
Fallback path: stock E-book activity onResume also opens org.y2rockbox.probe.MainActivity and finishes itself
```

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
python 00_tools\y2_firmware_validator.py "12_build_outputs\y2-probe-system-prototype-rom-v6-ebook-activity-probe.zip" --official-root "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601" --out-md "00_project_docs\Y2_PROBE_SYSTEM_PROTOTYPE_V6_EBOOK_ACTIVITY_PROBE_VALIDATION.md" --out-json "12_build_outputs\y2-probe-system-prototype-v6-ebook-activity-probe-fullraw\validation.json" --fail-on-critical-diff
python 00_tools\y2_sparse_compat.py "12_build_outputs\y2-probe-system-prototype-v6-ebook-activity-probe-fullraw\system.img"
Get-FileHash "12_build_outputs\y2-probe-system-prototype-rom-v6-ebook-activity-probe.zip" -Algorithm SHA256
```

Expected hash:

```text
52252350743E9599845B39BAA1D89E58BBC46748A328B4FF0B464655FFAE137D
```

## Physical Session Outline

Only plug in the Y2 when ready to do the physical flash session.

1. Charge the Y2 sufficiently.
2. Confirm the official stock restore package and prototype zip are both present.
3. Open Innioasis Updater.
4. Use the same supported package-selection path from the Innioasis Y2 recovery PDF.
5. Select:

```text
12_build_outputs/y2-probe-system-prototype-rom-v6-ebook-activity-probe.zip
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
- Selecting `E-book` opens the Y2 key/storage probe instead of the stock e-book reader.

If `E-book` does not open the probe:

- Do not immediately flash Rockbox.
- Record exactly what is visible.
- Record whether the launcher crashes, returns to the main menu, or opens the original e-book UI.
- Next step is to inspect whether Android rejected the patched launcher, whether package scan failed, or whether the target activity name differs.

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

Do not attempt the Rockbox package until the probe prototype result is documented.
