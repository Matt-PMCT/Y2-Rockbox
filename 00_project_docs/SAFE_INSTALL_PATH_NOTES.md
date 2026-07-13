# Safe Install Path Notes

Newest updates go at the top of this file.

## 2026-07-13 - Innioasis Support Says No Third-Party App Install Support

Support exchange:

```text
Sent: 2026-07-13 16:17
Received: 2026-07-13 19:31
Support answer: "Currently, we can only provide firmware for flashing. The Y Player does not support the installation of other applications."
Follow-up answer: "Y2 does not support downloading third-party apps in APK format."
```

Safe consequence:

- Do not expect a vendor-provided ADB, Developer Options, PackageInstaller, File Manager APK-open, hidden settings, or sideload procedure.
- Treat third-party APK install as explicitly unsupported by Innioasis.
- Keep ADB/PackageInstaller as a future opportunistic path only if independent evidence appears.
- Continue treating probe/Rockbox APK installation through stock Android UI as blocked.
- Firmware-package work remains gated by stock restore confidence, package validation, and probe-only testing before Rockbox.

## 2026-07-13 - APK Load Routes Rechecked And Parked

Audit:

```text
Doc: 00_project_docs/Y2_APK_LOAD_ROUTE_AUDIT.md
Status page: 00_project_docs/Y2_PROJECT_STATUS_BRIEF.html
Y1 updater APK install path: requires ADB
Y1 Smart Drop APK path: requires ADB
Y1 Fast Update path: requires root/system preparation
Y2 PackageInstaller: exists
Y2 standalone MediaTek FileManager: exists
Reachable stock route: not found
```

Safe consequence:

- Do not keep repeating stock File Manager APK-open tests.
- Do not test ADB in powered-off preloader; it is a different interface.
- Keep the harmless probe APK as the first install target only if a real install route appears.
- Move active work to offline package validation and later read-only backup planning.

## 2026-07-13 - Y1-Style Installer Path Is Now Dry-Run Only

Offline result:

```text
Tool: 00_tools/y2_firmware_validator.py
Report: 00_project_docs/Y2_FIRMWARE_PACKAGE_VALIDATION.md
JSON: 12_build_outputs/y2-firmware-validation.json
Y2 SP Flash config: install_rom_sp_y2.xml
SP Flash command mode: format-download
Auto-format flag: FormatAll
Validated package shape: true
Device connected: no
Write command executed: no
```

Safe consequence:

- The Y1 installer model has been translated into a Y2 dry-run analysis path.
- The real Y2 installer path is a destructive full restore path, not an APK sideload route.
- Do not run SP Flash Tool, `mtk.py script`, or generated offset-write commands before read-only backup confidence exists.
- Use the analyzer only to compare and reject candidate firmware packages offline.

## 2026-07-13 - HTC Mass-Storage ADB Enable Did Not Expose ADB

Physical result:

```text
Device state: powered on
USB identity before test: USB\VID_0BB4&PID_0001\0123456789ABCDEF
Windows storage identity: Linux File-CD Gadget USB Device
Baseline adb devices -l: no devices listed
Command 1: usbscsi.py -vid 0x0bb4 -pid 0x0001 -htc
Command 2: usbscsi.py -vid 0x0bb4 -pid 0x0001 -htcums
Command errors: none printed
Final adb devices -l: no devices listed
Final USB identity: unchanged mass-storage/File-CD Gadget
```

Safe consequence:

- The newest Y1-derived non-flash ADB lead did not work in the tested state.
- Do not run `adb install`; there is still no ADB target.
- Do not treat this as evidence that Y1-style firmware install is safe to copy directly.
- Continue with dry-run installer/package analysis or an explicitly approved read-only MTKClient detection session.

## 2026-07-13 - Rockbox APK Built, Install Still Blocked

Build result:

```text
APK: 12_build_outputs/rockbox-android-y2-wsl/rockbox-y2-safe-debug.apk
ZIP: 12_build_outputs/rockbox-android-y2-wsl/rockbox-y2-safe.zip
Report: 00_project_docs/Y2_ROCKBOX_WSL_BUILD_REPORT.md
```

Safety check:

```text
HOME launcher replacement: not present
ACCESS_SUPERUSER permission: not present
Debug/self-signed APK: yes
Install approved: no
```

Safe consequence:

- The build blocker is resolved.
- The install blocker remains.
- Do not install Rockbox until the probe APK or another harmless install path is proven.

## 2026-07-13 - Powered-On Pinhole Press Reached PreLoader Window

Physical result:

```text
Device state: powered on
USB storage mode: off
Button state: brief pinhole press/release
Watch duration: 150 seconds
adb devices -l: no devices listed
MediaTek PreLoader USB VCOM observed: COM7, USB\VID_0E8D&PID_2000\5&3A2575D7&0&9
```

Safe consequence:

- Powered-on pinhole press is not an ADB or PackageInstaller route.
- It can force/reset the Y2 into a short MediaTek preloader window.
- Do not press pinhole while USB storage is mounted/readable.
- Use this only as low-level detection evidence, not for install.

## 2026-07-13 - Pinhole-Only Powered-Off Watch Did Not Expose USB

Physical result:

```text
Device state: powered off
Button state: pinhole held during plug-in
Watch duration: 150 seconds
adb devices -l: no devices listed
MediaTek VID_0E8D visible: no
File-CD/mass-storage visible: no
```

Safe consequence:

- Pinhole-only plug-in is not an ADB route.
- Pinhole-only plug-in did not expose PreLoader/VCOM in this test.
- Use the powered-off volume-button path for any future read-only MTKClient detection attempt.

## 2026-07-13 - Powered-Off Button Watch Found PreLoader, Not ADB

Physical result:

```text
Device state: powered off
Watch duration: 240 seconds
adb devices -l: no devices listed
MediaTek USB Port observed: COM8, USB\VID_0E8D&PID_0003\5&3A2575D7&0&9
MediaTek PreLoader USB VCOM observed: COM7, USB\VID_0E8D&PID_2000\5&3A2575D7&0&9
```

Safe consequence:

- This is not an APK install route.
- This is useful evidence for the MTKClient read-only detection plan.
- Do not run write, erase, unlock, or flash commands.
- First allowed future command should be read-only detection only, and only after explicit approval.

## 2026-07-13 - Powered-On Volume Button Plug-In Is Not ADB

Physical result:

```text
Button state: Volume Up + Volume Down held during plug-in
Watch duration: 120 seconds
USB reconnect observed: yes
USB identity after reconnect: USB Mass Storage Device / Linux File-CD Gadget
VID/PID: USB\VID_0BB4&PID_0001\0123456789ABCDEF
adb devices -l: no devices listed
MediaTek PreLoader/VCOM visible: no
```

Safe consequence:

- This powered-on button-held plug-in path is not an APK install route.
- Do not run `adb install`; no ADB device is present.
- A powered-off watch is a different test and should be treated separately.

## 2026-07-13 - Storage-Off Reconnect Still Is Not ADB

Physical result:

```text
Y2 powered on: yes
USB storage mode: turned off before reconnect
F: and G: visible: placeholders only
F: and G: filesystem/size/free space: not reported
USB identity: Linux File-CD Gadget disk devices, no media/size
adb devices -l: no devices listed
adb get-state: no devices/emulators found
```

Safe consequence:

- USB storage off does not create an ADB route.
- There is still no `adb install` target.
- Do not attempt Rockbox install or firmware writes from this state.

## 2026-07-13 - Powered-On USB Storage Is Not ADB

Physical result:

```text
Y2 powered on: yes
Internal storage: F:\
MicroSD: G:\
USB identity: USB Mass Storage Device / Linux File-CD Gadget
adb devices -l: no devices listed
adb get-state: no devices/emulators found
```

Probe APK confirmation:

```text
F:\probe.apk SHA-256: 964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56
G:\probe.apk SHA-256: 964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56
```

Safe consequence:

- Do not attempt `adb install`; there is no ADB target.
- Do not infer that the APK is bad; both storage copies match the expected probe hash.
- Next low-risk check is ADB after USB storage is stopped or after reconnecting in powered-on non-storage mode.

## 2026-07-13 - Offline Phase Boundary Reached

Completed without the Y2 plugged in:

- local `adb.exe` installed and version checked
- Android build-tools 19.1.0 installed
- Android NDK r10e downloaded and extracted
- hidden-entrypoint map generated
- Y2 firmware package validator created and run
- validator hardened to flag Y1 markers
- official Y2 3.1.7 package validated as Y2-shaped
- read-only backup plan drafted
- read-only command sheet drafted
- MTKClient read-only help/preflight commands confirmed offline
- Y1 Rockbox source patched toward a Y2-safe first APK
- Rockbox `configure` reached successfully through standalone toolchain creation

Still requiring the Y2:

- `adb devices` checks
- any PackageInstaller/ADB install attempt
- any MTKClient read-only physical backup session

Still blocked:

- Rockbox APK build requires a compatible MSYS/WSL/Linux `make` plus host compiler environment. The staged Windows NDK `make.exe` cannot consume Git Bash `/r/...` paths.

Safety:

- Do not install Rockbox yet.
- Do not flash or write firmware.
- Next physical test should be powered-on ADB detection only.

## 2026-07-13 - Offline Fallback Execution Result

Completed without the Y2 plugged in:

- local `adb.exe` installed
- hidden-entrypoint map generated
- Y2 firmware package validator created and run
- official Y2 3.1.7 package validated as Y2-shaped
- read-only backup plan drafted
- Y1 Rockbox source patched toward a Y2-safe first APK

Still requiring the Y2:

- `adb devices` checks
- any PackageInstaller/ADB install attempt
- any MTKClient read-only physical backup session

Still blocked:

- Rockbox APK build requires a compatible MSYS/WSL/Linux build host. SDK, build-tools 19.1.0, and NDK r10e are staged, but the current Windows shell cannot complete the native `make` stage.

## 2026-07-13 - Fallback If Support Does Not Reply

Plan:

- Follow `00_project_docs/NO_SUPPORT_RESPONSE_FALLBACK_PLAN.md`.
- Start with controlled ADB checks after installing Android SDK Platform Tools.
- Continue hidden-entrypoint static analysis.
- Build a dry-run Y2 updater/package validator.
- Prepare an MBR/EBR-aware read-only backup plan before any firmware package prototype.

Safety:

- No flashing, formatting, unlock, erase, or write commands.
- No modified firmware package on real hardware until read-only recovery confidence and explicit approval.

## 2026-07-13 - Updater Route Is Firmware-Level, Not APK-Level

New finding:

- Y1 Rockbox installation through Innioasis Updater uses `rom.zip` full firmware packages for first install/restore.
- `update.zip` and Fast Update are later update mechanisms after preparation/ADB/installed support exists.
- The updater source already includes Y2 `install_rom_sp_y2.xml` and MT6582 package handling.

Safe consequence:

- A Y2 updater can be built first as a dry-run package validator and stock restore planner.
- A Y2 Rockbox updater would require a modified Y2 firmware package and should remain blocked until recovery/readback and a Y2-safe Rockbox payload are proven.
- This route is higher risk than normal ADB/APK installation and should not replace the current support-escalation path yet.

## 2026-07-13 - Y1 Hidden Route And Pinhole Research

Updated conclusion:

- Y1 public Rockbox material does not show that Rockbox was normally installed by opening an APK in stock File Manager.
- Y1 install/management routes were primarily Updater, Y1 Helper, SP Flash Tool, MTKClient, or ADB/root after the device was already prepared.
- Y2 local launcher search found no obvious hardcoded route to Android Development Settings, PackageInstaller, secret-code testing, or standalone MediaTek FileManager.
- The Y2 pinhole/reset button belongs to the powered-off firmware restore/update path. It may help Innioasis Updater detect a fully powered-off device, but it is not a normal Android APK-install trigger.

Safe consequence:

- Do not use the pinhole while trying to install `probe.apk`.
- Use the pinhole only if performing the documented official firmware restore/update flow, or in a separate explicitly planned low-level read-only recovery session.
- Keep waiting for Innioasis support guidance on ADB, Developer Options, or supported sideloading.

## 2026-07-13 - Stock UI Inspection Did Not Expose Install Or ADB Route

Physical result:

```text
Firmware: 3.1.7
Battery: 69 percent
External SD: inserted
Settings opens: yes
Visible device info: storage/version only
Build number: not visible
Developer options: not visible
USB debugging: not visible
Security / Unknown sources: not visible
Applications settings: not visible
USB mode: start USB storage only
File Manager: can browse internal storage and microSD
probe.apk open result: cannot be opened
PackageInstaller: did not appear
Error message: none
```

Interpretation:

- The stock Y2 UI does not expose the normal Android controls needed to enable ADB or allow unknown-source APK install.
- The offline firmware evidence remains valid, but the visible stock UI does not provide a route to those components.
- Repeating the same visible Settings/File Manager path is not useful.

Next safe investigation:

- Ask Innioasis for the supported hidden/developer route.
- Search offline for hidden launcher actions, button sequences, secret-code equivalents, or other ways to reach exported Settings/FileManager/PackageInstaller activities without firmware writes.
- Keep all firmware updater/flashing paths out of scope for the probe APK.

## 2026-07-13 - Implementation Prep For Next Safe Install Attempt

Prepared:

```text
Runbook: 00_project_docs/Y2_NEXT_DEVICE_SESSION_RUNBOOK.md
Support email: 00_project_docs/INNIOASIS_SUPPORT_ADB_INSTALL_EMAIL.md
Probe APK: 12_build_outputs/y2-key-storage-probe/probe.apk
Probe SHA-256: 964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56
```

Host state:

```text
adb is not currently available on PATH.
No adb.exe found in the usual Android SDK Platform Tools locations checked.
```

Interpretation:

- The ADB route is still valid if USB debugging becomes reachable, but the Windows host needs Android SDK Platform Tools first.
- The physical Y2 session should focus on stock UI discovery and should not repeat the already-failed launcher file-browser APK open path.

## 2026-07-12 - Deep Firmware Research: Best Remaining Safe Triggers

Confirmed from Y2 firmware files:

```text
Development Settings exists and can write adb_enabled=1.
init.usb.rc has ADB-capable USB configs that start adbd.
PackageInstaller accepts normal APK install intents.
Standalone MediaTek FileManager can send ACTION_VIEW for clicked files.
Normal boot defaults to persist.sys.usb.config=mass_storage.
```

Interpretation:

- The firmware appears capable of normal Android ADB and APK installation behavior.
- The active blocker is finding a reachable stock UI path or supported vendor procedure.
- The physical APK-open tests likely failed because the tested file browser did not dispatch APK `ACTION_VIEW` intents.

Best safe triggers to look for on-device:

- About device -> build number developer unlock.
- Developer options -> USB debugging.
- Security -> Unknown sources.
- Applications settings.
- USB computer connection/settings.
- A separate `File Manager` app that may be `com.mediatek.filemanager`, not the launcher-integrated file browser.

If ADB becomes available, use only:

```text
adb devices
adb install probe.apk
```

Do not use the firmware updater, flashing, modified images, `/system`, `/proc`, launcher replacement, or Y1 packages for this install step.

## 2026-07-12 - Vendor Flashing Tutorial Is Recovery Path, Not APK Install Path

Reviewed:

```text
Flashing-tutorial-y2_v3.1.7-20260601.pdf
```

Finding:

- The PDF documents firmware flashing through Innioasis Updater on Windows.
- It uses the official `y2_v3.1.7-20260601` firmware zip.
- It requires the player to be fully powered off, optionally using the bottom reset/power-off pinhole, then connected over USB for auto-detect/format/update.

Interpretation:

- This is useful as an official firmware restore/update path.
- It does not describe an ADB path.
- It does not describe a PackageInstaller or APK sideload path.
- It should not be used for the harmless probe APK or first Rockbox app test.

Support question to ask:

```text
Does the Y2 have a supported or hidden way to enable USB debugging/ADB, launch PackageInstaller, or install a normal APK without reflashing firmware?
```

## 2026-07-12 - PackageInstaller Exists; File Manager Is the Trigger Problem

Offline analysis:

- Extracted Y2 `PackageInstaller.apk`, `FileManager.apk`, and `Settings.apk` from `system_raw.img`.
- Decompiled PackageInstaller and FileManager with local JADX.
- Settings mostly decompiled; manifest inspection was sufficient for install-path routing.

Findings:

```text
PackageInstaller package: com.android.packageinstaller
Install activity: com.android.packageinstaller.PackageInstallerActivity
Accepted actions: VIEW, INSTALL_PACKAGE
Accepted schemes: content, file, package
Accepted APK MIME: application/vnd.android.package-archive
```

Interpretation:

- Y2 has a normal Android PackageInstaller capable of receiving APK install intents.
- The failed physical test does not mean PackageInstaller is missing.
- The failed physical test means the launcher-integrated File Manager path used so far is not dispatching APK files to PackageInstaller.
- The standalone MediaTek FileManager package `com.mediatek.filemanager` exists and may be a distinct app from the launcher-integrated `com.innioasis.filemanager` UI already tested.

Next safe tests:

- Look for a separate File Manager app entry or settings route that opens `com.mediatek.filemanager`.
- Inspect Settings for Security/Unknown sources and Developer options/USB debugging.
- If ADB becomes visible, install only `probe.apk` through normal `adb install`.

## 2026-07-12 - Internal and SD `probe.apk` File Manager Test Failed

Physical Y2 test result:

```text
Date: 2026-07-12
Firmware: stock Y2 3.1.7
Install source used: internal storage and microSD card
APK filename used: probe.apk
Did File Manager see APK: yes
Did PackageInstaller open: no
Unknown sources prompt/message: none
Install result: APK was visible but could not be opened from File Manager in either location
```

Additional input attempts:

```text
internal storage + center press: did not open APK
internal storage + right button: did not open APK
internal storage + play/pause: did not open APK
microSD + center press: did not open APK
microSD + right button: did not open APK
microSD + play/pause: did not open APK
```

Interpretation:

- Internal storage visibility and microSD visibility are confirmed enough for file placement.
- The short filename test rules out long filename handling as the likely blocker.
- Stock File Manager does not appear to launch APK/package install flows through the tested controls.
- PackageInstaller may still exist on the firmware, but File Manager is not currently a working trigger for it.
- The probe APK itself is not proven invalid; only this install trigger has failed.

Next safe investigation:

- Stop repeating the same File Manager APK-open path unless a new UI interaction is discovered.
- Inspect stock Settings for `Unknown sources`, `Developer options`, or `USB debugging`.
- If USB debugging can be enabled safely, use normal Android tooling only:

```text
adb devices
adb install probe.apk
```

- If ADB remains unavailable, inspect standalone `FileManager.apk` and `PackageInstaller.apk` offline before more device attempts.
- Continue avoiding firmware updater paths, flashing, `/system`, `/proc`, and launcher replacement.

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

- Superseded by the later `probe.apk` internal storage and microSD test above.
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

## 2026-07-13 - Offline System-App Insertion Smoke Test

Result:

- `probe.apk` was inserted into a disposable raw ext4 copy of the Y2 system image at `/system/app/Y2Probe.apk`.
- The APK dumped back out of the image had the same SHA-256 as the source APK.
- Read-only `e2fsck` on the modified copy completed without repair.

Interpretation:

- A system-app firmware prototype is plausible without changing preloader, MBR, EBR1, `lk`, boot, recovery, or secro.
- This does not create a safe install path by itself.
- There is still no approved reason to flash the Y2.

Current blockers:

- The sparse `system.img` rebuild path now works offline through the project-local toolchain.
- A read-only physical backup of the Y2 has not been completed.
- Restore confidence has not been proven on this exact device.
- The official flashing XML remains a full `FormatAll` restore flow, so any real device use must wait for backup and validation.
