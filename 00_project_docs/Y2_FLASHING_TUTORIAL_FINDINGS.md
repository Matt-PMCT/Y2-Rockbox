# Y2 Flashing Tutorial Findings

Newest updates go at the top of this file.

## 2026-07-12 - Vendor Flashing PDF Reviewed

Source:

```text
Flashing-tutorial-y2_v3.1.7-20260601.pdf
```

## What It Confirms

- The vendor-supported Y2 firmware load path uses a Windows application called Innioasis Updater.
- The package selected in the updater is the Y2 firmware zip:

```text
y2_v3.1.7-20260601
```

- The procedure is:
  1. Install Innioasis Updater on Windows.
  2. Click `Choose Package`.
  3. Select the `y2_v3.1.7-20260601` zip file.
  4. Click `Start Flashing`.
  5. Fully power off the player.
  6. Press the bottom reset/power-off pinhole if needed.
  7. Connect USB.
  8. Let the updater detect the device, format, and update firmware to 100%.

## Interpretation

- This is a full firmware flashing/restore path, not a normal Android APK install path.
- It likely uses the same low-level MediaTek/BROM/preloader style connection class as the earlier recovery work, hidden behind Innioasis Updater.
- The tutorial confirms that Innioasis expects the Y2 to be recoverable by reflashing the official firmware package.
- The tutorial does not mention ADB, Developer Options, USB debugging, PackageInstaller, app sideloading, or any stock UI route for APK installation.

## Project Impact

- Keep this as the current best vendor-supported recovery/restore path.
- Do not use it to install Rockbox or the probe APK.
- Do not use firmware flashing as the next step for the app-first path.
- It is reasonable to ask Innioasis support specifically whether the Y2 has:
  - a hidden Developer Options / USB debugging path
  - a supported ADB mode
  - a supported APK sideload/install path
  - a way to open Android PackageInstaller from stock UI

## Safety Boundary

The flashing tutorial involves formatting and updating firmware. It should only be used for official firmware restore/update with the matching official Y2 package, not for experimental Rockbox bring-up.

## 2026-07-13 - Pinhole Interpretation

The bottom pinhole/reset step in the tutorial should be treated as a forced power-off or low-level update-entry helper.

Practical consequence:

- It may be needed when following the official Innioasis Updater firmware restore/update procedure.
- It does not help with normal Android APK install unless Innioasis support provides a specific sideload/ADB procedure involving it.
- It should not be used as part of the harmless `probe.apk` install attempt.
