# Development Roadmap

Newest updates go at the top of this file.

## 2026-07-16 - V43 Stock Power Isolation Is the Next Candidate

Status: built twice reproducibly; 31/31 structural checks passed; physical test pending

Completed:

- Stopped V42 after its initial stock/Rockbox/USB checks passed but stock power-button
  sleep/wake failed after the Rockbox transition and again after a full no-key boot.
- Audited Android Java and hosted paths for wake locks, screen-timeout writes, power-key
  handlers, window flags, service restoration, HOME routing, and delayed launch work.
- Removed every Rockbox-app acquisition of `TURN_SCREEN_ON`, `SHOW_WHEN_LOCKED`, and
  `KEEP_SCREEN_ON`; both Rockbox and the HOME shield now clear those flags.
- Added route authority checks to Rockbox storage wait, service start, new-intent, and
  resume paths so a restored task finishes on stock.
- Changed RockboxService from sticky to non-sticky.
- Added ordered stock cleanup: block launch, cancel delayed work, start stock, then stop
  an existing Rockbox runtime.
- Preserved the V42 USB-session fix, V41 theme/database work, V40 route guards, all
  boot-critical files, and all 42 native Rockbox libraries.
- Built `12_build_outputs/y2-v43-stock-power-isolation.zip` with SHA-256
  `D24D9887397A822BDD1616DB565DA8D4F9346C46BE11DC261A59BC71F0DD131E`.

Next, in strict gates:

1. Flash the complete V43 ZIP with the proven `Download Only` workflow. Never use
   `Format All`.
2. Prove stock across an initial boot, a full power-off/no-key boot, three sleep/wake
   cycles on each, and one complete stock USB cycle.
3. Cold boot Volume Down, require stable Rockbox for 60 seconds, and run three Rockbox
   sleep/wake cycles.
4. Power off fully, no-key boot stock, and repeat three sleep/wake cycles. This is the
   direct V42 regression gate.
5. Prove the stock Restart path and another three sleep/wake cycles.
6. Only then select SNAZZ3 and run two complete Rockbox USB enable/disable cycles.
7. Re-prove stock sleep/wake after USB, then test Volume Up and both-volume FASTBOOT.

Test details: `00_project_docs/Y2_V42_PHYSICAL_STOCK_POWER_FAILURE_AND_V43_BUILD.md`.

## 2026-07-16 - V42 Boot-Scoped USB State Is the Next Candidate

Status: built twice reproducibly; 22/22 structural checks passed; physical test pending

Completed:

- Stopped V41 after a clean stock boot was followed by a Volume Down
  `Storage is not ready for Rockbox` failure and then unreliable stock sleep/USB.
- Isolated the cold Rockbox failure to persistent, route-agnostic V41 USB-return state.
- Added one firmware-session boundary per physical boot/route and cleared stale return
  state before RockboxActivity can evaluate its storage gate.
- Made non-Rockbox storage broadcasts side-effect-free for Rockbox routing.
- Required a Rockbox session to reach native main before any USB export can arm an
  automatic return.
- Made ordinary mounted broadcasts and `UMS_DISCONNECTED` unable to manufacture or
  cancel a return transition.
- Removed the stock route's firmware-shield `TURN_SCREEN_ON` request.
- Preserved V41 theme/database safeguards and all V40/V41 boot-critical payloads.
- Built `12_build_outputs/y2-v42-boot-scoped-usb.zip` with SHA-256
  `EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A`.

Next, in strict gates:

1. Prove restored official stock sleeps/wakes and exposes USB storage normally before
   flashing another prototype.
2. Flash V42 with the proven complete-ZIP `Download Only` workflow. Never use
   `Format All`.
3. Re-prove V42 no-key stock, three sleep/wake cycles, and one complete stock USB cycle.
4. Only then cold boot Volume Down with no cable and require stable Rockbox for 60
   seconds with no storage error.
5. Return to stock and repeat one sleep/wake plus USB-control check to prove route
   switching did not disturb stock.
6. Only after those gates pass, select SNAZZ3 and run the two Rockbox USB cycles.
7. Defer Volume Up and FASTBOOT until the stock/cold-Rockbox/USB gates all pass.

Test details: `00_project_docs/Y2_V41_PHYSICAL_COLD_BOOT_FAILURE_AND_V42_BUILD.md`.

## 2026-07-16 - V41 USB/Theme Stability Is the Next Physical Candidate

Status: built twice reproducibly; 19/19 structural checks passed; physical test pending

Completed:

- Stopped V40 testing safely after the second USB return produced a Rockbox/database
  relaunch loop.
- Proved V40's route isolation worked for no-key stock and Volume Down Rockbox, with no
  language chooser, stock root UI, scan/rescan popup, or stock status-strip artifact.
- Identified and fixed the exact theme-reset defect: Rockbox-owned `config.cfg` files
  are no longer mistaken for outdated Y2 defaults.
- Disabled automatic tagcache updates in the Y2 default and added conservative cleanup
  for empty temp headers while preserving payload-bearing temp databases.
- Added a five-second quiet/readiness gate for USB return and removed
  `UMS_DISCONNECTED` as a standalone return signal.
- Added a same-boot rapid-relaunch circuit breaker and richer V41 evidence markers.
- Preserved every V40 firmware file except `system.img` and kept all 42 native Rockbox
  libraries byte-identical.
- Built `12_build_outputs/y2-v41-usb-stability.zip` with SHA-256
  `83D5DB334C569290DA2FF2EEEE13149E6094402352976A1E2FFDC2011B3790E2`.

Next:

1. Flash V41 with the same proven complete-ZIP `Download Only` workflow. Never use
   `Format All`.
2. Prove no-key stock, then Volume Down Rockbox with no overlays or database prompt.
3. Select SNAZZ3, wait 30 seconds, and run two USB enable/disable cycles.
4. Require one stable Rockbox return per cycle, no database prompt, and persistent
   SNAZZ3 configuration. Allow roughly 5-15 seconds for the deliberate remount gate.
5. Safely eject/disable, unplug only after Rockbox returns, and require Rockbox to remain
   foreground.
6. If the focused USB test passes, complete Volume Up Boot Settings, final no-key stock,
   and both-volume fastboot checks.
7. After the route/USB baseline passes, continue the pre-release USB theme-installation
   workflow, then Bluetooth, Wi-Fi, FM radio, and centre-press wake investigations.

Test details: `00_project_docs/Y2_V41_USB_STABILITY_BUILD_AND_TEST.md`.

## 2026-07-16 - V40 Route Isolation Is the Next Physical Candidate

Status: built twice reproducibly; 32/32 structural checks passed; physical test pending

Completed:

- Physically proved V39 no-key stock, Volume Down Rockbox, Volume Up Boot Settings, and
  both-volume fastboot routes.
- Proved V39 direct USB-storage handoff and automatic Rockbox return when storage was
  turned off.
- Identified the remaining overlays as `com.innioasis.y2` activity/process behavior.
- Identified the USB-unplug fallback as a task-foreground bug, not a reboot or route
  change.
- Added a root route guard only to the Rockbox and Settings init paths.
- Changed USB return to bring the existing single-task Rockbox activity forward.
- Preserved normal stock init, LK, kernels, logo, boot animation, V39 USB guard, and the
  native Rockbox payload.
- Built `12_build_outputs/y2-v40-route-isolation.zip` with SHA-256
  `B232D654E0A6AF28671F3926426678B05BD43C91623BC0A2E8DB36D377B9729B`.

Next:

1. Flash V40 only with explicit approval and the proven Download Only workflow.
2. Prove no-key stock first.
3. Prove Volume Down reaches stable Rockbox with no Innioasis scan/status/root overlay.
4. Exercise USB enable, disable, repeat, and unplug; Rockbox must return/remain foreground.
5. Prove Volume Up Boot Settings has no Innioasis overlays.
6. Re-prove no-key stock, then both-volume fastboot.
7. Only after V40 passes, investigate route-specific Rockbox logo/boot animation and the
   later custom GIF.

Test details: `00_project_docs/Y2_V39_PHYSICAL_RESULTS_AND_V40_ROUTE_ISOLATION.md`.

## 2026-07-14 - V15 Readable Dual-Boot Prototype Ready

Status: next flash candidate

Completed:
- Physically tested V14 and preserved marker files as:
  - `Progress logs/y2_rockbox_v14_landscape_marker_physical_root.txt`
  - `Progress logs/y2_rockbox_v14_landscape_marker_physical_app.txt`
- Confirmed V14 reached native 480x360 framebuffer first update.
- Confirmed no uncaught Java exception was captured in the marker.
- Identified readability as a config/theme issue: V14 used MacClassic, 24-point font, and tight viewport.
- Added an Android-level boot choice screen for Rockbox vs stock after boot.
- Rebuilt resources as a full zip so the larger 32-point font is available.
- Built and validated `12_build_outputs/y2-rockbox-system-prototype-rom-v15-readable-dualboot.zip`.

Next:
- Flash V15.
- First test: allow the boot choice to timeout and confirm stock UI remains usable.
- Second test: choose Rockbox and confirm the UI is readable.
- Third test: browse to `Music` and capture whether it stays in Rockbox, returns to stock, or crashes.
- Preserve `y2_rockbox_v15_readable_dualboot_marker.txt` from exposed storage.

Important constraint:
- V15 is not true pre-Android dual boot. It is an Android system-app chooser after stock boot. True button-held-at-power firmware selection would require earlier boot-stage work, likely `lk`/boot image changes, and is deliberately not part of this safer `system.img`-only prototype path.

## 2026-07-14 - V14 Landscape Prototype Ready

Status: next flash candidate

Completed:
- Physically tested V13 and preserved the marker files as:
  - `Progress logs/y2_rockbox_v13_display_marker_physical_root.txt`
  - `Progress logs/y2_rockbox_v13_display_marker_physical_app.txt`
- Confirmed V13 forced portrait: Android reported `displayMetrics=360x480` and `surface=360x480`.
- Confirmed V13 entered native `main()`, attached a 320x480 framebuffer, then crashed before the first framebuffer update marker.
- Identified a likely V13 crash contributor: the default config still used `ui viewport: 6,3,468,354`, invalid for a 320-pixel-wide native framebuffer.
- Restored landscape orientation and rebuilt Rockbox target 201 as 480x360 for V14.
- Replaced the `.rockbox` startup wait with an external-storage readiness gate.
- Built and validated `12_build_outputs/y2-rockbox-system-prototype-rom-v14-landscape.zip`.

Next:
- Flash V14.
- Preserve `y2_rockbox_v14_landscape_marker.txt` from exposed storage.
- First success criterion: stock UI is no longer left sideways after Rockbox launch/crash.
- Second success criterion: readable Rockbox UI.
- If readable, test Y2 key handling, storage browsing, and first audio playback.
- If it still crashes, inspect whether V14 reaches `RockboxFramebuffer:firstUpdate` or records `UNCAUGHT_EXCEPTION`.

Public-readiness direction:
- Do not build a custom flasher yet.
- First public path should be a user-side patcher/packager that takes an official Y2 firmware package supplied by the user, verifies it, injects Rockbox, and emits a validated package.
- Avoid redistributing vendor firmware and avoid local usernames/personal identity in generated docs and artifacts.

## 2026-07-14 - V13 Display Prototype Ready

Status: physically failed; superseded by V14 landscape build

Completed:
- Physically tested V12 and preserved the marker files as:
  - `Progress logs/y2_rockbox_v12_launch_marker_physical_display_corrupt_root.txt`
  - `Progress logs/y2_rockbox_v12_launch_marker_physical_display_corrupt_app.txt`
- Confirmed V12 passed the native-library blocker: `System.loadLibrary rockbox success`.
- Confirmed V12 extracted Rockbox resources, wrote config, entered native `main()`, and attached the framebuffer.
- Interpreted the photographed V12 output as a likely framebuffer/surface geometry mismatch, not a Java launch crash.
- Rebuilt Rockbox Android target 201 as 320x480 portrait for V13.
- Updated the Java framebuffer bridge to copy from a fixed 320x480 RGB565 source bitmap and scale/center into the Android surface.
- Added marker logging for display metrics, `surfaceChanged`, destination rectangle, and first framebuffer update.
- Built and validated `12_build_outputs/y2-rockbox-system-prototype-rom-v13-display.zip`.

Next:
- Flash V13.
- Preserve `y2_rockbox_v13_display_marker.txt` from exposed storage.
- First success criterion: readable Rockbox UI instead of the V12 repeated striped display.
- If readable, test Y2 key handling, storage browsing, and first audio playback.
- If still corrupt, use the V13 marker lines to compare actual Android surface size against the native 320x480 framebuffer.

Public-readiness direction:
- Do not build a custom flasher yet.
- First public path should be a user-side patcher/packager that takes an official Y2 firmware package supplied by the user, verifies it, injects Rockbox, and emits a validated package.
- Avoid redistributing vendor firmware and avoid local usernames/personal identity in generated docs and artifacts.

## 2026-07-14 - V12 System-Library Diagnostic Ready

Status: physically passed native-library load; superseded by V13 display build

Completed:
- Rebuilt Rockbox as `12_build_outputs/rockbox-android-y2-v12/rockbox-y2-v12-system-libs.apk`.
- Updated marker filename to `y2_rockbox_v12_launch_marker.txt`.
- Added `RockboxService` fallback to `/system/lib/libmisc.so`.
- Built `12_build_outputs/y2-rockbox-system-prototype-rom-v12-system-libs.zip`.
- Installed only `/lib/librockbox.so` and `/lib/libmisc.so` alongside `/app/Rockbox.apk`.
- Validated package shape, SP Flash plan, critical-file diff, sparse no-FILL compatibility, e2fsck, dumped APK hash, and dumped system-library hashes.

Next:
- Flash V12 as the next physical test.
- Preserve `y2_rockbox_v12_launch_marker.txt` from exposed storage afterward.
- First success criterion is reaching `RockboxService:System.loadLibrary rockbox success`.
- Continue using marker output to decide whether the next blocker is resource extraction, framebuffer attach, native `main()`, or later Rockbox runtime behavior.

## 2026-07-14 - V11 Launch Reached Native Library Load And Failed

Status: Rockbox launch path confirmed; next blocker is native library placement

Completed:
- Physically flashed `12_build_outputs/y2-rockbox-system-prototype-rom-v11-launch-marker.zip`.
- Found `F:\y2_rockbox_v11_launch_marker.txt` and app external copy under `F:\Android\data\org.rockbox\files\`.
- Preserved the root marker as `Progress logs/y2_rockbox_v11_launch_marker_physical_fail.txt`.
- Confirmed `BOOT_COMPLETED`, delayed launch, `RockboxActivity`, and `RockboxService` all ran.
- Confirmed the APK contains `lib/armeabi/librockbox.so`.

Important finding:
- V11 failed at `System.loadLibrary("rockbox")`.
- Android reported `UnsatisfiedLinkError` because the class loader searched `/vendor/lib` and `/system/lib`; it did not load `lib/armeabi/librockbox.so` from the system APK.

Next:
- Build V12 with Rockbox native libraries installed into `/system/lib` inside `system.img`.
- Include at least `librockbox.so`; preferably install all `lib/armeabi/*.so` files from the APK because Rockbox codecs are also native libraries.
- Keep the V11 marker instrumentation until Java library load, extraction, framebuffer, and native `main()` entry are proven.
- Defer key/input/audio testing until Rockbox gets past native library load.

## 2026-07-13 - V10 Rockbox Baseline Ready For Physical Test

Status: first Rockbox-bearing package built and validated offline

Completed:
- Built `12_build_outputs/y2-rockbox-system-prototype-rom-v10-baseline.zip`.
- Preserved stock `MyLauncher.apk`.
- Injected Rockbox as `/app/Rockbox.apk`.
- Added Rockbox boot receiver/service for delayed auto-launch after Android boot.
- Built landscape `800x480`; manifest dump confirms Android landscape orientation.
- Patched WPS previous/next handling for Y2 `DPAD_LEFT` and `DPAD_RIGHT`.
- Validator reports changed files vs official: `system.img`; changed critical files: none.

Next:
- Flash V10 only when ready for the first Rockbox-bearing physical test.
- Validate stock boot, Rockbox auto-launch, orientation, key handling, storage browsing, and audio playback.
- Keep dual-launch settings and future lock/wake/volume features deferred until baseline Rockbox passes.

## 2026-07-13 - V8 Proved Auto-Launch; Input Capture Is Next

Status: launch path proven; Rockbox still gated by input

Completed:
- Physically flashed `12_build_outputs/y2-probe-system-prototype-rom-v8-autolaunch.zip`.
- Confirmed the Y2 boots through the normal startup animation and reaches the stock UI.
- Confirmed the injected system probe receives boot flow and opens its own foreground UI after the 60-second boot marker.
- Confirmed `F:\y2_probe_v8_launch_marker.txt` contains `BOOT_COMPLETED:start`, `BOOT_COMPLETED:15s`, `BOOT_COMPLETED:60s`, `BootLogService:launchActivity`, and `MainActivity:onCreate`.
- Confirmed `/storage/sdcard0` is visible, readable, and reported writable from the probe.

Important finding:
- V8 is a major breakthrough because it proves a stock-preserving firmware package can create a user-visible app launch path without replacing stock `MyLauncher.apk`.
- Hardware input remains unresolved. Buttons and wheel movement did not visibly reach the simple probe activity's key logger.

Next:
- Build a V9 input-capture probe before any Rockbox package.
- V9 should log input to storage and keep results visible without scrolling.
- Test stock-style key handling, media-button paths, focus/window flags, and lower-level event options.
- Keep Rockbox flashing blocked until Y2 input capture is proven.

## 2026-07-13 - Proceed With Firmware Flashing While Preserving ADB Option

Status: firmware path active; ADB opportunistic

Decision:
- Press on with the Y2 firmware-package path because Innioasis has explicitly denied third-party APK install support.
- Keep ADB/PackageInstaller documented as a possible future lower-risk route if independent evidence appears later.
- If ADB or PackageInstaller becomes available, use it for inspection and APK install before further firmware flashing.

Next:
- Continue from the current probe-firmware state.
- Solve app exposure/launch from stock UI or a controlled firmware entrypoint.
- Keep Rockbox blocked until the probe can launch and report key/storage behavior.

## 2026-07-13 - Vendor Support Closed Normal APK Install Route

Status: ADB/PackageInstaller path parked

Support response:
- Innioasis support replied on 2026-07-13 at 19:31 that they can only provide firmware for flashing and that the Y Player does not support installing other applications.
- Follow-up support reply stated: `Y2 does not support downloading third-party apps in APK format.`

Decision:
- Stop waiting on vendor instructions for ADB, Developer Options, PackageInstaller, File Manager APK opening, or sideloading.
- Treat stock APK installation as explicitly unsupported by the vendor.
- Keep the route documented in case independent evidence appears later.
- Continue the firmware-package path cautiously, with probe-only payloads before Rockbox.

Next:
- Solve probe exposure/launch from the stock UI or another controlled entrypoint.
- Keep Rockbox firmware-package installation blocked until probe behavior is proven.

## 2026-07-13 - Install Strategy Pivoted To Y2 Firmware Package

Status: active primary path

Decision:
- Stop treating hidden ADB / PackageInstaller as the main blocker.
- Use the official Innioasis Y2 firmware package plus recovery PDF as the stock restore basis.
- Proceed with the same method class as Y1: a Y2-specific firmware/ROM package through the MediaTek restore lane.
- Do not use any Y1 firmware payloads on Y2.

Current target:
- First modified package is the probe system-app prototype, not Rockbox.
- Prototype folder: `12_build_outputs/y2-probe-system-prototype`.
- Expected package diff: `system.img` only.
- Critical restore files must remain byte-identical to official stock.

Next:
- Revalidate official stock package.
- Revalidate probe prototype against official stock.
- Prepare the physical flashing runbook around stock restore readiness and probe-only flash.
- Plug in the Y2 only when ready to run the physical restore/probe session.

## 2026-07-13 - APK Route Audit Completed

Status: no APK load route found; support answer or backup path needed

Completed:
- Added `Y2_APK_LOAD_ROUTE_AUDIT.md`.
- Confirmed Y1 updater APK install routes require ADB first.
- Confirmed Y1 Fast Update is a rooted/system update path, not a stock APK sideload route.
- Added validator exit gates for any package diff and critical package diff.
- Added `Y2_PROJECT_STATUS_BRIEF.html`.

Important finding:
- Y2 has PackageInstaller and standalone MediaTek FileManager, but no reachable stock launch path has been found.
- Powered-off preloader should not be confused with ADB; it is useful only for read-only backup/recovery planning.

Next:
- Wait for Innioasis support for a supported ADB/APK route, or proceed later with read-only MTKClient backup.
- Keep firmware modification dry-run only until backup/restore confidence exists.

## 2026-07-13 - Dry-Run Installer Analysis Advanced

Status: offline safety tooling improved; no device write performed

Completed:
- Strengthened `00_tools/y2_firmware_validator.py` to inspect the Y2 SP Flash config as well as the firmware payload.
- Confirmed `install_rom_sp_y2.xml` describes a full `format-download` / `FormatAll` restore flow.
- Regenerated the Y2 firmware validation report with SP Flash config details and inert MTK offset-script preview lines.

Important finding:
- Copying the Y1 installer model means building a Y2-specific firmware-package/restore flow.
- It does not solve APK sideloading by itself and should not be run until read-only backup/restore confidence exists.

Next:
- Use the analyzer as the base for future package-diff checks.
- Refuse any prototype that changes preloader, MBR/EBR, `lk`, boot, or recovery unless there is an explicit reason and recovery path.
- If Innioasis does not provide ADB/APK access, the next hardware step is still read-only MTKClient detection/backup, not flashing.

## 2026-07-13 - Patched Rockbox APK Built In WSL

Status: build complete; installation still blocked

Completed:
- WSL2 Ubuntu build environment is working.
- Linux Android SDK/NDK tooling is installed.
- Patched Rockbox source builds successfully.
- APK and ZIP artifacts are stored in `12_build_outputs/rockbox-android-y2-wsl`.
- Manifest safety check confirms no HOME launcher replacement and no superuser permission.

Important finding:
- Build-host blocker is resolved.
- The remaining blocker is still installation access on stock Y2, not compilation.

Next:
- Do not install the Rockbox APK yet.
- Continue waiting for Innioasis support or a proven harmless probe APK install route.
- If no support response arrives, the next non-install hardware path is MTKClient read-only detection only.

## 2026-07-13 - Powered-On Pinhole Press Exposed PreLoader Briefly

Status: completed test; low-level reset path confirmed

Completed:
- Ran powered-on pinhole watch with USB storage off.
- ADB stayed absent.
- Windows briefly exposed `MediaTek PreLoader USB VCOM (Android) (COM7)` with `VID_0E8D&PID_2000`.

Important finding:
- The pinhole can trigger a short MediaTek PreLoader/VCOM window when pressed from powered-on state.
- It is still not an Android ADB or APK install route.

Next:
- Do not run `adb install`.
- Treat pinhole as a reset/preloader helper only.
- Continue toward MTKClient read-only detection only if explicitly approved.

## 2026-07-13 - Dedicated Pinhole Watch Did Not Expose USB Interface

Status: completed test; no useful interface observed

Completed:
- Ran a powered-off pinhole-only USB watch.
- ADB remained absent.
- No MediaTek `VID_0E8D` interface appeared.
- No File-CD/mass-storage interface appeared.

Important finding:
- Pinhole-only plug-in did not expose ADB or PreLoader/VCOM during this test.
- The useful low-level path observed so far is powered-off button-held connection, not pinhole-only connection.

Next:
- Use the powered-off volume-button path if proceeding to MTKClient read-only detection.
- Keep pinhole-only testing parked unless Innioasis support says it requires a different timing/sequence.

## 2026-07-13 - Powered-Off Button Watch Found MediaTek PreLoader

Status: completed test; useful low-level route found

Completed:
- Ran a powered-off button-held USB watch.
- ADB remained absent.
- Windows exposed `MediaTek USB Port (COM8)` with `VID_0E8D&PID_0003`.
- Windows then exposed `MediaTek PreLoader USB VCOM (Android) (COM7)` with `VID_0E8D&PID_2000`.

Important finding:
- The powered-off path can reach MediaTek preloader/VCOM.
- This supports the staged MTKClient read-only detection path.
- It does not help normal APK install or ADB sideload.

Next:
- Keep install/flash blocked.
- Use this only for a read-only MTKClient session after explicit approval.
- If the pinhole was not separately tested, run a dedicated pinhole-only watch and record whether it exposes the same interface.

## 2026-07-13 - Volume Up + Volume Down Plug-In Did Not Expose ADB

Status: completed test; ADB still absent

Completed:
- Ran a 120-second watch during a Volume Up + Volume Down plug-in attempt.
- Observed USB disconnect and reconnect.
- Reconnected device remained `VID_0BB4&PID_0001` mass storage/File-CD Gadget.
- ADB device list stayed empty.

Important finding:
- Powered-on button-held plug-in did not reveal an ADB interface.
- It also did not reveal a MediaTek PreLoader/VCOM interface in Windows during the watch.

Next:
- If testing button-held USB states further, do it as a separate powered-off watch.
- Do not treat the volume-button result as an install route.

## 2026-07-13 - Storage-Off Reconnect Still Does Not Expose ADB

Status: completed test; ADB still absent

Completed:
- User turned off USB storage mode, disconnected, and reconnected the powered-on Y2.
- Checked ADB again with `adb devices -l` and `adb get-state`.
- Checked Windows drive and USB device state.

Important finding:
- `F:` and `G:` remain as placeholders, but no filesystem, size, or free-space data is available.
- Windows still sees `Linux File-CD Gadget USB Device` entries with no media/size.
- ADB is still absent.

Next:
- Normal powered-on USB routes are exhausted unless Innioasis support provides a hidden setting/button/menu sequence.
- The next technical path is the staged MTKClient read-only detection session, only if explicitly approved.
- Keep app install and firmware write paths blocked.

## 2026-07-13 - Powered-On USB Storage Does Not Expose ADB

Status: completed test; still blocked for app install

Completed:
- Tested the Y2 while powered on and mounted as `F:\` internal storage and `G:\` microSD.
- Confirmed both storage volumes are FAT32 and visible through USB mass storage.
- Confirmed both `probe.apk` copies match the expected SHA-256.
- Ran `adb devices -l`; no device was listed.
- Ran `adb get-state`; returned no devices/emulators found.

Important finding:
- Active USB storage mode is not an ADB route.
- The Y2 is currently visible to Windows as `USB Mass Storage Device / Linux File-CD Gadget`, not Android ADB.

Next:
- Stop USB storage on the Y2 or reconnect in a powered-on non-storage state, then rerun `adb devices -l`.
- If ADB remains absent, use the separately staged MTKClient read-only detection plan only after explicit approval.
- Do not run Rockbox install or firmware write steps.

## 2026-07-13 - Offline Phase Complete Until Device Checks

Status: waiting on physical Y2 for next confirmation

Completed:
- Local ADB tooling is installed and ready.
- Hidden-entrypoint analysis is complete for the current firmware/source set.
- Y2 firmware package validator exists and has validated the official 3.1.7 package in dry-run mode.
- Validator now flags Y1 marker contamination before accepting a package as Y2-shaped.
- Read-only backup plan and command sheet exist.
- Rockbox Android source has been patched away from Y1-specific launcher/root/key assumptions.
- Android NDK r10e and build-tools 19.1.0 are staged.
- Rockbox `configure` now succeeds through standalone toolchain creation.

Blocked:
- ADB/install access is still not exposed by the stock Y2.
- Rockbox APK installation remains blocked until a safe install route is proven.

Next:
- Plug in the Y2 while powered on and run ADB presence checks across normal, USB-storage, and post-eject states.
- If ADB appears usable, test only `probe.apk`.
- If ADB does not appear, decide whether to set up WSL/MSYS2 for APK build work first or schedule the explicitly approved MTKClient read-only backup session.

## 2026-07-13 - Offline Fallback Work Completed

Status: partially complete

Completed:
- Installed local Android SDK Platform Tools for future ADB checks.
- Built and ran an offline hidden-entrypoint mapper.
- Built and ran a dry-run Y2 firmware package validator.
- Drafted the read-only MBR/EBR-aware backup plan.
- Applied the first Y2 safety patch set to the local Rockbox Android source.

Blocked:
- A real Rockbox APK build needs a compatible MSYS/WSL/Linux `make` plus host compiler environment; SDK, build-tools 19.1.0, and NDK r10e are now staged locally.
- ADB device checks still need the Y2 physically connected.

Next:
- Perform physical ADB checks with `00_tools/android-sdk/platform-tools/adb.exe` when the Y2 is available.
- Prepare WSL/Linux or equivalent native build tooling for the patched Rockbox source.

## 2026-07-13 - No Support Response Fallback Defined

Status: active planning

Completed:
- Added `00_project_docs/NO_SUPPORT_RESPONSE_FALLBACK_PLAN.md`.
- Defined a staged fallback if Innioasis does not provide ADB, Developer Options, or sideload instructions.

Important finding:
- The fallback should proceed from normal ADB checks, to hidden-entrypoint analysis, to dry-run updater validation, to read-only backup planning, and only then to modified firmware package prototyping.

Next:
- Install Android SDK Platform Tools for controlled ADB presence checks.
- Build a dry-run Y2 updater/package validator before any firmware-level action.
- Keep all real flashing blocked unless separately approved.

## 2026-07-13 - Updater Route Assessed

Status: candidate fallback path

Completed:
- Inspected the public Innioasis Updater source and release feeds.
- Confirmed Y1 Rockbox first install is primarily a full firmware package flow using `rom.zip`, SP Flash Tool, and MTKClient-style flashing.
- Confirmed the updater already has Y2 configuration for MT6582, `install_rom_sp_y2.xml`, and `rom_y2.zip` handling.

Important finding:
- A Y2 updater is feasible as a stock restore/package validation tool.
- A Y2 Rockbox installer is not the same thing as an APK installer; it would mean creating and flashing a modified Y2 firmware package.

Next:
- Treat updater work as a fallback track, not the immediate first install path.
- First useful artifact should be dry-run only: validate Y2 package contents, hashes, scatter, preloader, and planned partition writes.
- Do not create or run a Rockbox flashing package until app-first options and read-only recovery/dump work are resolved.

## 2026-07-13 - Y1 Research And Pinhole Role Clarified

Status: active blocker

Completed:
- Researched Y1 Rockbox launch/update material for hidden ADB, dev-mode, APK-install, and button-route clues.
- Rechecked Y2 launcher source for direct routes to Development Settings, PackageInstaller, secret-code testing, or standalone MediaTek FileManager.
- Classified the Y2 pinhole/reset button as firmware-update/recovery relevant, not a normal Android app-install trigger.

Important finding:
- Y1 does not give us a clean "open APK from stock File Manager" model to copy.
- The next real unblocker is likely an Innioasis support answer, a documented hidden route, or a safe way to invoke an already-present Android component.

Next:
- Wait for Innioasis support response on ADB, Developer Options, and supported APK sideload/install access.
- Keep the probe APK blocked until a normal install trigger is found.
- Do not use the pinhole for APK install testing.

## 2026-07-13 - Stock UI Path Ruled Out

Status: active blocker

Completed:
- Performed stock Y2 UI inspection on firmware 3.1.7.
- Confirmed Settings opens but shows only a limited storage/version surface.
- Confirmed no visible build number, Developer options, USB debugging, Security, Unknown sources, or Applications settings.
- Confirmed USB storage mode exposes internal storage and microSD to the computer.
- Confirmed the visible File Manager can browse both internal storage and microSD but cannot open `probe.apk`.
- Confirmed PackageInstaller does not appear and no error message appears.

Important finding:
- The stock UI does not expose the Android install/ADB triggers that are present in the firmware offline.
- The next route must come from Innioasis support, hidden activity/button-sequence discovery, or another normal Android trigger that does not require flashing or system writes.

Next:
- Send the Innioasis support email with the concrete UI findings.
- Continue offline hidden-entrypoint research against stock launcher/settings/file-manager code.
- Do not repeat the same File Manager or Settings checks unless new instructions or a new hidden path is found.

## 2026-07-13 - Next Device Session Implementation Ready

Status: waiting on physical Y2 interaction

Completed:
- Added a device-session runbook for Settings, Developer options, USB debugging, Unknown sources, standalone FileManager, PackageInstaller, ADB, and probe validation.
- Added a current Innioasis support email draft focused on supported ADB/APK install access.
- Prepared local `probe.apk` with recorded SHA-256.
- Confirmed host ADB tooling is not currently available on PATH.

Next:
- Run the physical Y2 UI inspection from `00_project_docs/Y2_NEXT_DEVICE_SESSION_RUNBOOK.md`.
- Install Android SDK Platform Tools or otherwise provide `adb.exe` before testing the ADB path.
- Keep Rockbox blocked until the probe app installs and reports key/storage results.

## 2026-07-12 - Y2 Firmware Deep Research Completed

Status: documented

Completed:
- Added `00_project_docs/Y2_FIRMWARE_DEEP_RESEARCH.md`.
- Inspected the official Y2 firmware package under `Y2`.
- Unpacked boot/recovery ramdisks and confirmed ADB-capable USB init triggers exist.
- Confirmed normal boot defaults to secure, non-debuggable, mass-storage-only USB.
- Confirmed Settings contains exported Development Settings with a normal `enable_adb` flow.
- Confirmed standalone MediaTek FileManager can dispatch file `ACTION_VIEW` intents.
- Confirmed PackageInstaller accepts normal APK install intents.

Important finding:
- The firmware contains the components we need, but the reachable stock UI path is still missing.
- The best next target is not flashing. It is reaching Development Settings, standalone MediaTek FileManager, or PackageInstaller through stock UI or supported ADB enablement.

Next:
- On-device, look specifically for About-device developer unlock, Developer options, USB debugging, Security/Unknown sources, USB connection settings, and a separate File Manager app.
- Ask Innioasis support how to enable USB debugging/ADB or launch PackageInstaller/install a normal APK on Y2.
- Keep firmware updater paths limited to recovery/update only.

## 2026-07-12 - Vendor Flashing Tutorial Reviewed

Status: documented

Completed:
- Reviewed `Flashing-tutorial-y2_v3.1.7-20260601.pdf`.
- Added `00_project_docs/Y2_FLASHING_TUTORIAL_FINDINGS.md`.
- Confirmed official Y2 firmware can be loaded with Innioasis Updater using the `y2_v3.1.7-20260601` zip.

Important finding:
- This is a full firmware formatting/updating path.
- It does not provide ADB, USB debugging, PackageInstaller, or APK sideload guidance.
- It strengthens the recovery picture but does not unblock the app-first probe path.

Next:
- Treat the tutorial as official firmware restore/update documentation only.
- Ask Innioasis support for a supported Y2 ADB/USB-debugging/APK-install route.

## 2026-07-12 - Y1 Launch/Install Research Completed

Status: documented

Completed:
- Added `00_project_docs/Y1_LAUNCH_AND_INSTALL_FINDINGS.md`.
- Confirmed Y1 Rockbox is an Android APK with launcher and HOME intent filters.
- Confirmed Y1 manual install uses ADB/root/system-keylayout changes and `adb install`, not File Manager APK opening.
- Confirmed public Y1 stock/Rockbox switching is an installed-system behavior, not an APK install trigger.
- Confirmed Y2 `PackageInstaller.apk` can receive normal APK install intents.

Important finding:
- The Y2 File Manager test was a safe install-trigger experiment only.
- The project should now search for a reachable Y2 stock UI or ADB path that invokes PackageInstaller.
- The desired boot behavior, normal power-on to stock and MENU-held power-on to Rockbox, is a later boot/launcher integration goal and must not be attempted before recovery and safe install are proven.

Next:
- Inspect stock Y2 UI for a separate MediaTek FileManager, Security/Unknown sources, Developer options, USB debugging, and About-device developer unlock path.
- If ADB becomes available, install only the harmless probe APK first.
- Keep the first Y2 Rockbox APK blocked until probe install/key/storage checks are complete.

## 2026-07-12 - File Manager APK Install Path Failed

Status: active blocker

Completed:
- Renamed the probe APK to `probe.apk`.
- Copied `probe.apk` to both internal storage and microSD.
- Confirmed stock File Manager could not open the APK from either storage location.
- Tested center press, right button, and play/pause from both locations.
- Confirmed PackageInstaller did not appear and no unknown-sources prompt appeared.

Important finding:
- The File Manager path is now tested and failed for the tried storage locations and short filename.
- Storage placement is possible, but stock File Manager does not appear to dispatch APK files to PackageInstaller through the tested controls.
- Probe keycode/storage readout remains blocked because the probe app is not installed.

Next:
- Stop repeating the same File Manager APK-open path unless a new interaction path is found.
- Inspect stock Settings for `Unknown sources`, `Developer options`, or `USB debugging`.
- If USB debugging can be enabled safely, test `adb devices` and then normal `adb install probe.apk`.
- If ADB remains unavailable, continue offline investigation of standalone `FileManager.apk` and `PackageInstaller.apk`.
- Continue avoiding firmware updater paths, flashing, `/system`, `/proc`, Rockbox install, and launcher replacement.

## 2026-07-12 - Folder Consolidation Note

Status: partially complete

Completed:
- Copied the legacy local project folder into the main project folder.
- New copied location: nested under the main project folder as `Y2 Rockbox`.
- Confirmed the main working project remains the current repository root.

Important finding:
- The legacy folder only contained an empty `.git` directory with no commits and no remote.
- Windows/Codex had the legacy folder locked, so the original local legacy folder still exists.

Next:
- Treat the current repository root as the real project folder.
- The copied legacy folder can be kept as a temporary archive or removed later after closing anything that may be locking the original folder.

## 2026-07-12 - Offline Pre-Device Plan Implemented

Status: complete for offline scope

Completed:
- Added `00_project_docs/OFFLINE_PRE_DEVICE_PLAN.md`.
- Added `00_project_docs/PROBE_APK_DEVICE_TEST_CHECKLIST.md`.
- Added `00_project_docs/BASELINE_ROCKBOX_BUILD_NOTES.md`.
- Added `00_project_docs/BASELINE_BRANCH_PLAN.md`.
- Confirmed the next device-facing action remains the harmless probe APK only.

Next:
- Do not plug in or modify the Y2 for this offline phase.
- When the user approves a physical test session, copy/install only the probe APK through normal Android package installation.
- Record keycode and storage results before creating the baseline Rockbox branch.

## 2026-07-12 - Future Feature Backlog Captured

Status: documented

Completed:
- Added `00_project_docs/FUTURE_FEATURES.md`.
- Captured deferred feature branches for lock/wake/volume long-press behavior.
- Clarified that these features wait until baseline Rockbox is running.

Next:
- Keep `main` as the stable baseline branch.
- Test the probe APK install/key/storage path before any Rockbox runtime changes.
- Defer future input features to separate branches after baseline success.

## 2026-07-12 - MTKClient Log Interpretation Updated

Status: documented

Completed:
- Reviewed every file under `Progress logs`.
- Documented the test history in `00_project_docs/MTKCLIENT_TEST_HISTORY.md`.
- Updated project understanding: official Y2 preloader resolves DRAM init and reaches stage 2/eMMC info; `printgpt` is the wrong query for this MBR/EBR device.

Next:
- Do not repeat `printgpt` as the main recovery/dump step.
- Keep any future MTKClient work read-only and explicitly approved.
- Continue the app-first Rockbox path unless the user chooses a read-only dump planning session.

## 2026-07-12 - Probe APK Build Complete

Status: complete for local artifact

Completed:
- Built and signed `12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk`.
- Verified Android 4.4 compatibility target: min/target SDK 19.
- Verified no root permission and no HOME launcher category.
- Verified probe includes `classes.dex`.

Next:
- Keep the APK as a local artifact.
- Do not install it on the Y2 without explicit approval.
- Use a normal Android package install path only; do not use firmware updater/flashing paths.

## 2026-07-12 - Y1 Source Imported and Probe Work Started

Status: active

Completed:
- Added Y1 Rockbox Android fork under `11_rockbox_android/rockbox-y1`.
- Identified the key Y1 Android files for manifest, key handling, root behavior, and storage assumptions.
- Added `00_project_docs/Y1_ANDROID_SOURCE_REVIEW.md`.
- Added `00_project_docs/Y2_ROCKBOX_PATCH_PLAN.md`.
- Added `00_project_docs/SAFE_INSTALL_PATH_NOTES.md`.
- Added `11_rockbox_android/y2_key_storage_probe` as the harmless Android 4.4 test APK project.

Next:
- Build the probe APK locally.
- Verify the probe APK manifest has no root permission and no HOME category.
- Verify all target Y2 keycodes are handled by the probe.
- Keep real-device install blocked until the user explicitly approves a normal Android install attempt.

## 2026-07-12 - Repo and Documentation Baseline

Status: active

Goal:
- Convert the handoff into a local git repository with durable, top-updated project docs.

Completed:
- Created `00_project_docs` with handoff and inventory subfolders.
- Added safety, progress, roadmap, repository layout, and Codex working docs.
- Set git ignore rules so large/generated firmware artifacts do not swamp source control.

Next:
- Import or link the Y1 Rockbox Android source into `11_rockbox_android`.
- Locate the Android keymap, manifest, launcher/home intent handling, storage roots, and any privileged-app assumptions.
- Draft the minimal Y2 Android key/storage patch set.
- Build a harmless Android 4.4-compatible key/storage test APK before modifying Rockbox.

## Phase 0 - Safety and Preservation

Status: in progress

Goal:
- Preserve recovery options before any device writes.

Tasks:
- Keep the official Y2 firmware package untouched.
- Keep hashes and inventory for important firmware files.
- Document scatter and MBR/EBR layout.
- Use MTKClient read-only only.
- Create future actual-device dumps under `10_device_dumps`.

Exit criteria:
- Known good official firmware package.
- Known good documentation.
- Known dump/recovery strategy.

## Phase 1 - Compare with Y1 Rockbox Android

Status: next

Goal:
- Understand the Y1 Rockbox Android implementation and compare it to the confirmed Y2 app stack.

Tasks:
- Bring Rockbox/Y1 source into `11_rockbox_android`.
- Locate Android target files.
- Locate Y1 Android keymap.
- Locate APK manifest.
- Locate launcher/home intent setup.
- Locate storage browser defaults.
- Locate system-app or signature assumptions.

Y2 key map to target:

```text
KEYCODE_DPAD_UP             19 -> wheel/up
KEYCODE_DPAD_DOWN           20 -> wheel/down
KEYCODE_DPAD_LEFT           21 -> left/previous
KEYCODE_DPAD_RIGHT          22 -> right/next
KEYCODE_BACK                 4 -> back
KEYCODE_MEDIA_PLAY_PAUSE    85 -> play/pause
KEYCODE_ENTER               66 -> center/OK
KEYCODE_VOLUME_UP           24 -> volume up
KEYCODE_VOLUME_DOWN         25 -> volume down
```

Exit criteria:
- Exact Rockbox source files to patch are known.
- Y2 keymap patch is drafted.

## Phase 2 - Build Minimal Safe Test APK

Status: blocked by install path

Goal:
- Build a harmless Android 4.4-compatible test APK before touching Rockbox.

Tasks:
- Build a test APK targeting Android 4.4 / SDK 19 compatibility.
- Add key-event logger screen.
- Add storage browser test for `/storage/sdcard0` and `/storage/sdcard1`.
- Do not request root.
- Do not modify `/system`.
- Do not write to `/proc`.
- Do not replace the stock launcher yet.

Exit criteria:
- APK builds.
- Safe install path is understood.

## Phase 2B - Minimal Firmware Prototype Preparation

Status: offline smoke test passed, device write blocked

Goal:
- Prepare the least-invasive firmware prototype path without flashing the Y2.

Completed:
- Verified that `probe.apk` can be inserted into a disposable raw ext4 copy of the Y2 system image as `/system/app/Y2Probe.apk`.
- Verified the inserted APK by dumping it back out and matching SHA-256.
- Verified the modified raw ext4 image with read-only `e2fsck`.
- Added a project-local Android sparse image toolchain without needing global WSL sudo installation.
- Converted the disposable modified raw image back to sparse `system.img`.
- Confirmed sparse -> raw round-trip is byte-identical to the modified raw image.
- Validated a prototype payload folder with only `system.img` changed and no critical restore file changes.

Remaining tasks:
- Complete read-only physical backup before any write.
- Prove restore confidence on this exact device before any write.

Exit criteria:
- A dry-run prototype package exists with only expected `system.img` changes.
- Validator rejects any critical partition change.
- Backup/restore plan is proven before flashing is discussed.

## Phase 3 - Adapt Rockbox Android

Status: planned

Goal:
- Adapt Y1 Rockbox Android app to Y2.

Tasks:
- Patch keymap.
- Patch storage roots.
- Patch display/screen assumptions if needed.
- Confirm audio output.
- Confirm screen-off behavior.
- Confirm package/signing strategy.
- Avoid launcher replacement until safe install/recovery is understood.

Exit criteria:
- Rockbox starts.
- Buttons map correctly.
- File browser can access internal and microSD storage.
- Audio plays.

## Phase 4 - Launcher / Stock Switching

Status: planned

Goal:
- Allow safe switching between stock UI and Rockbox.

Tasks:
- Study HOME/LAUNCHER intent behavior.
- Study Y1 Rockbox stock-switch method.
- Avoid replacing stock launcher until recovery is proven.
- Prefer safe launcher selection or explicit intents first.

Exit criteria:
- Safe stock-to-Rockbox and Rockbox-to-stock path is documented.
- No irreversible system replacement.

## Phase 5 - Custom Lock Behavior

Status: planned

Goal:
- Implement the desired lock behavior.

Concept:
- Power button acts like an iPod-style hold/lock switch.
- Wheel buttons can wake, but unlocking requires a deliberate full wheel-rotation gesture.
- Center click may wake the screen if Android delivers the event.
- Optional future volume long-press behavior can map volume up/down to next/previous track while preserving short-press volume.
- Accidental button presses are ignored while locked.

Preferred implementation order:
- Implement inside Rockbox app-level key handling.
- Test without touching `/proc/tpd_keys_enable`.
- Only later consider deeper stock/kernel lock integration.
- Develop and test each behavior on its own feature branch after baseline Rockbox works.

Exit criteria:
- Lock works in Rockbox without risking device input lockout.
