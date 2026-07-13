# Y1 Dev Mode, Pinhole, and Hidden Route Findings

Date: 2026-07-13

## Question

Can the Y1 Rockbox launch/update path tell us how to unblock the Y2?

Areas checked:

- hidden button/menu route to Developer Options or ADB
- hidden stock activity route to PackageInstaller
- standalone MediaTek FileManager route
- pinhole/reset-button role during firmware loading
- whether the Y2 needs the pinhole for the same kind of flow

## Public Y1 Route Findings

Public Y1 material points to three main transport paths:

- USB storage mode for ordinary file transfer and updater interaction.
- ADB over USB or Wi-Fi after ADB has already been enabled/prepared.
- Powered-off low-level install/restore mode for firmware images.

The Y1 Rockbox installation route was not primarily "open an APK from stock File Manager." Public Y1 flows usually use Y1 Helper, Innioasis Updater, SP Flash Tool, MTKClient, or an already-enabled ADB/rooted device.

Manual Y1 developer installation assumes ADB is already available. It does not provide a stock hidden-button method to enable ADB from a locked-down UI. The manual path includes root/system edits and `adb install`, so it is not directly safe or portable to the Y2.

Public Y1 switching instructions are post-install behavior:

```text
Rockbox -> stock: Rockbox System menu, then Reboot to Stock Firmware
stock -> Rockbox: hold Back/Menu plus Play/Pause until the screen goes black
```

That switching behavior is not evidence that the stock Y1 file manager launched a Rockbox APK. It is evidence that the Y1 Rockbox firmware/app integration had a working installed-state handoff.

## Y1 Dev Mode Interpretation

The public Y1 references to USB debugging, Wi-Fi ADB, Smart Drop, and Fast Update are best interpreted as:

```text
ADB can be used after the device has been prepared or ADB is already enabled.
```

They are not currently evidence of:

```text
a universal hidden build-number unlock route
a Y1/Y2 menu chord that opens Developer Options
a stock File Manager APK-install route
```

## Local Y2 Hidden Route Findings

The Y2 firmware still contains the useful Android components:

```text
com.android.settings.DevelopmentSettings
com.android.settings.SecuritySettings
com.android.packageinstaller.PackageInstallerActivity
com.mediatek.filemanager.FileManagerOperationActivity
```

However, the stock Innioasis launcher and visible settings UI do not expose them on the tested Y2 3.1.7 device.

Additional local search on 2026-07-13 found no obvious hardcoded route in the Innioasis launcher source to:

- Android Development Settings
- Android Security Settings
- Android PackageInstaller
- the `android_secret_code://4636` testing menu
- standalone `com.mediatek.filemanager`

The visible stock File Manager appears to be the launcher-integrated Innioasis file browser, not the standalone MediaTek FileManager that can dispatch normal Android file-open intents.

## Standalone MediaTek FileManager

Standalone MediaTek FileManager remains interesting because its manifest has a normal launcher activity:

```text
package: com.mediatek.filemanager
activity: FileManagerOperationActivity
intent: MAIN + LAUNCHER
```

Its decompiled click path builds a normal Android `ACTION_VIEW` intent with MIME type. If it can be launched, it should be a better APK-open test than the visible Innioasis file browser.

Current blocker:

```text
No stock Y2 UI route to launch com.mediatek.filemanager has been found.
```

## Pinhole / Reset Button Findings

The Y1 and Y2 pinhole appears to be a hardware reset or forced power-off helper used to make the device enter a powered-off low-level update/restore state when connected to USB.

The Y1 updater guide describes the paperclip/pinhole step only inside the Install / Restore flow. It says to power off the Y1 first; on Windows that is usually enough, while other operating systems may prompt the user to press the hidden bottom button until a click, then connect USB. The same wording is used for both stock restore and Rockbox ROM install.

The local Innioasis Updater code uses the same idea in its UI text:

```text
If it isn't already off, please turn off your device
(or insert paperclip in hidden button) and connect it via USB
```

and:

```text
Put your device into Download Mode (Use paperclip to power off)
```

MTKClient's own connection hint separates the low-level modes differently:

```text
For brom mode, press and hold vol up, vol dwn, or all hw buttons and connect usb.
For preloader mode, don't press any hw button and connect usb.
```

This supports the interpretation that the Y1/Y2 pinhole is primarily a forced-off/reset helper, while volume-button-held USB is the bootrom-style entry path.

For Y2, the vendor flashing tutorial says to fully power off the player, press the bottom reset/power-off pinhole if needed, then connect USB for Innioasis Updater firmware flashing.

This means the pinhole is relevant to:

- official firmware restore/update
- low-level MediaTek preloader/BROM style detection
- recovery confidence if the device will not stay powered off

It is not currently evidence of:

- a normal Android app install trigger
- a Developer Options unlock shortcut
- an ADB enable switch
- a safe way to launch PackageInstaller

## Do We Need the Pinhole?

For official Y2 firmware restore/update:

```text
Yes, possibly. Use it only if the updater procedure needs the device fully powered off or the device wakes during connection.
```

For normal APK install, ADB install, or probe-app testing:

```text
No. The pinhole bypasses the normal Android UI path and enters the firmware/update lane.
```

For future low-level read-only recovery work:

```text
Maybe. It may help reach the same powered-off MediaTek connection class already seen in earlier BROM/preloader work.
```

## 2026-07-13 Y2 Physical Observation

New user observation:

```text
Pinhole held while plugging in powered off:
- Y2 showed no signs of life while the pinhole was held.
- Screen lit only after releasing the pinhole.

Volume buttons held while plugging in powered off:
- Y2 screen lit as soon as USB was plugged in.
- Battery charging image appeared.
```

This matches the current model:

- pinhole likely holds the device in reset/off state while pressed
- releasing the pinhole lets the device resume normal charge/boot behavior
- volume-button-held plug-in lets the SoC enumerate low-level MediaTek USB briefly before normal charge UI

It does not suggest that the pinhole is an Android Developer Options, PackageInstaller, or ADB trigger.

Follow-up powered-on pinhole test:

```text
Device state: powered on
USB storage mode: off
Action: brief pinhole press/release while USB was connected
ADB: no devices listed
Observed USB: MediaTek PreLoader USB VCOM (Android), COM7, VID_0E8D&PID_2000
```

This refines the model:

- pinhole can force/reset the Y2 into a short MediaTek preloader window
- it still does not expose ADB or a normal Android app-install path
- it should not be used while USB storage is mounted/readable

## Current Conclusion

The Y1 research does not reveal a simple hidden stock-menu path that solves the Y2 install blocker.

The most likely practical unblockers are now:

1. Innioasis support provides the Y2 ADB/Developer Options/sideload procedure.
2. A physical hidden key/menu route is discovered by documentation or support, not random guessing.
3. A safe external launcher path is found for `com.mediatek.filemanager` or `com.android.settings.DevelopmentSettings`.
4. A later, explicitly planned firmware-level route is used only after recovery/dump confidence is complete.

## Sources

- Innioasis troubleshooting page: https://innioasis.app/Troubleshooting/
- Innioasis updater setup page: https://www.innioasis.com/pages/how-to-setup-innioasis-updater-and-rockbox-on-windows
- Y1 community Innioasis Updater README: https://github.com/y1-community/Innioasis-Updater/blob/main/README.md
- Rockbox Y1 repository: https://github.com/multiwirth/rockbox-y1
- Public Y1 Rockbox installation guide: https://www.reddit.com/r/innioasis/comments/1opsd8l/a_full_y1_rockbox_installation_guide_since_theres/
