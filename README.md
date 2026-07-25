# Innioasis Y2 Rockbox Port

This repository tracks a safety-first Rockbox port for the Innioasis Y2.

The current preferred strategy is an Android-hosted Rockbox app or launcher-replacement path, not a bare-metal firmware replacement. The Y2 firmware is Android 4.4.2 on a MediaTek MT6582-family platform, and the stock launcher uses normal Android `KeyEvent` codes for its buttons.

## Current Status

- Current handoff:
  `00_project_docs/Y2_V81_CONTINUOUS_HANDOFF_BUILD_AND_TEST.md`.
- Current offline-validated candidate:
  `12_build_outputs/y2-v81-continuous-handoff/y2-v81-continuous-handoff.zip`.
- V81 SHA-256:
  `3569C71678F772272FFB7E6036F298C80C53DAA447673A7A300322C292473C8E`.
- V81 reproduced byte-for-byte and passed all 24 dedicated offline checks plus the
  generic Y2 package validator.
- V80 physically passed the no-button Rockbox route, but exposed an animation-to-UI
  gap and a route-dependent settings-save broker. V81 is the constrained correction:
  continuous SPYCE animation, early Boot Settings readiness, and a session-long,
  route-independent atomic save-and-reboot broker.
- The remaining release gate is the complete V81 physical test. Do not describe V81
  as publicly releasable until every step in the handoff passes and the stock restore
  path is reconfirmed.
- Firmware ZIPs, vendor images, APKs, and device captures are intentionally excluded
  from Git. Public distribution should use a user-side patch/build flow unless
  firmware redistribution rights are established.

## Historical Development Record

- V58 passed its complete no-key stock gate and then launched usable Rockbox. Rockbox
  remained foreground, reached its healthy native-main checkpoint, and the operator
  navigated it and selected SNAZZ3.
- Six short-power requests reached Android's sleep path but were rejected while
  `mBootCompleted=false`. V58 had killed stock HOME before HOME idle; Activity Manager
  stayed booting and Rockbox's separate application task could not complete the gate.
- The historical V59 candidate was
  `12_build_outputs/y2-v59-boot-completion-bridge.zip`, SHA-256
  `CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB`.
- V59 retained and extended the deep bounded diagnostics under `Y2_V59_DEBUG`. It
  reproduced across three complete builds and passed 41/41 dedicated checks plus
  generic Y2, official-reference, and SP Flash validation.
- V55 passed its no-key stock boot but failed its first Volume Down route. LK/recovery
  selection, native Binder services, receiver registration, and storage mount all
  worked.
- Removable-SD evidence proves V55's `post-fs-data` service inherited no Android
  `BOOTCLASSPATH`. All 72 `am` clients failed `JNI_CreateJavaVM`; Activity Manager
  received zero route broadcasts. An `expr` counter defect also created an unbounded
  retry storm.
- Superseded V56 artifact:
  `12_build_outputs/y2-v56-bootclasspath-bounded-route.zip`, SHA-256
  `4A2AFE83305C48666061B57DF2FF739BFEC705293C56360CB99E0C040D4089B7`.
- V56 is a recovery-only correction. It reproduced byte-for-byte and passed 30/30
  checks; exact V55 LK, normal-stock boot, system/APK, recovery kernel/init, USB guard,
  and every unrelated firmware/ramdisk entry remain unchanged.
- V56 restores the exact recovery `init.environ.rc` boot class path before `am`, removes
  `expr` from all three affected scripts, makes two bounded output-validated early
  attempts plus one boot-complete fallback, and records staged environment, route,
  foreground, process, storage, memory, marker, and logcat evidence under
  `Y2_V56_DEBUG`.
- V53 passed its complete no-key stock gate and fixed V52's relaunch/kill loop. Rockbox
  launched and became healthy, but stock HOME was visible for about five seconds first
  because route dispatch still waited for Android boot completion.
- V54 moved alternate-route dispatch to `post-fs-data`, but its Java readiness command
  was not usable that early. V55 fixed readiness but exposed the missing boot-class-path
  environment inherited by the early service. V56 repairs that exact boundary.
- V52 passed its complete no-button stock gate, then failed its first Volume Down boot
  in a repeating Innioasis startup/logo loop. Root ADB recovery preserved a guard log
  proving 256 successful kills of the relaunched Innioasis HOME process.
- A reproducible complete official-stock recovery ZIP is available at
  `12_build_outputs/y2-official-stock-v3.1.7-20260601-full.zip`, SHA-256
  `AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306`.
- V55 removable-SD diagnostics preserved 132/132 hash-matched files. Analysis is in
  `00_project_docs/Y2_V55_PHYSICAL_BOOTCLASSPATH_FAILURE_AND_V56_PLAN.md`.
- V39 physically proved all four firmware-owned paths: no key to stock, Volume Down to
  Rockbox, Volume Up to Boot Settings, and both volume buttons to LK fastboot.
- V40 physically proved clean no-key stock, Volume Down Rockbox, and USB export, but
  failed after remount: it reset SNAZZ3 to MacClassic and the second cycle produced a
  database/process relaunch loop. Testing stopped safely before the remaining routes.
- V41 physically failed before USB retesting: its first stock boot worked, but the next
  cold Volume Down boot timed out with `Storage is not ready for Rockbox`; stock sleep
  and USB control were then unreliable. Testing stopped and official stock was restored.
- V42 fixed the cold Rockbox storage failure and passed its first Rockbox USB return,
  but stock short-power sleep/wake failed after the Rockbox transition and again after
  a full no-key stock boot. Testing stopped before the remaining routes.
- V43 removes all Rockbox-app display-wake flag acquisition, makes RockboxService
  non-sticky, rechecks firmware authority whenever Rockbox is re-entered, and performs
  explicit stock-route cleanup while retaining V42's USB-session fix.
- V43 failed its first physical stock gate: the normal root UI loaded, but sleep/wake
  still did not work before Rockbox or USB ran. Its Java isolation did not recover the
  failed V42 state.
- V44 replaces V40's persistent package `force-stop` loop with exact process-only
  termination. It changes only the route-guard script inside `boot.img` and
  `recovery.img`; the complete V43 system/APK and both kernels remain exact.
- V44 passed 24/24 structural checks and reproduced byte-for-byte. It must be tested
  only after restored official stock passes the full power/USB baseline.
- Clean V42 component tests proved boot-only and LK-only pass, while system-only causes
  a stock-UI readiness failure but retains working power. Exact V42 boot+system together
  reproducibly break stock sleep/wake with official LK/recovery.
- V50 kept the firmware HOME activity resident. Stock eventually loaded after a brief
  black/top-right surface, but sleep/wake still failed, rejecting that correction.
- V51 retains exact V42 boot and restores exact compiled V42 HOME code, but removes its
  manifest HOME filter. Only the diagnostic marker class differs from V42; all 42 native
  libraries remain exact. Dedicated validation passed 25/25 and the APK, system, and ZIP
  each reproduced byte-for-byte.
- V51 analysis and ordered gate are in
  [Y2_V51_FULL_STOCK_V42_BOOT_NO_FIRMWARE_HOME_BUILD.md](00_project_docs/Y2_V51_FULL_STOCK_V42_BOOT_NO_FIRMWARE_HOME_BUILD.md).

- Y1 Rockbox Android fork has been added as a shallow submodule under `11_rockbox_android/rockbox-y1`.
- Y1 Android source hazards are documented: root calls, HOME intent, Y1-specific keycode swaps, and `/sdcard/.rockbox` assumptions.
- A harmless Android 4.4-compatible key/storage probe app has been built at `12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk`.
- MTKClient progress logs are reviewed and summarized: official Y2 preloader reaches DRAM init, stage 2, and eMMC info; `printgpt` fails because the device uses MBR/EBR rather than GPT.
- Offline pre-device readiness docs are in place for the next normal APK install test.
- Future lock/wake/volume long-press features are documented as post-baseline branch work.
- Official Y2 firmware package has been obtained and inspected offline.
- `system.img` was converted from Android sparse format and extracted.
- Stock `MyLauncher.apk` was extracted and decompiled with JADX.
- Probe-only firmware prototypes have been flashed; V7 booted stock UI and confirmed the system probe receives `BOOT_COMPLETED` and can write to shared storage.
- V8 physically passed its main goal: stock UI booted, the system probe auto-launched after boot, and `F:\y2_probe_v8_launch_marker.txt` confirmed `BOOT_COMPLETED`, delayed launch, and `MainActivity:onCreate`.
- V9 physically passed its main goal: stock UI booted, the input probe auto-launched, and `F:\y2_probe_v9_input_marker.txt` confirmed app-level hardware key delivery for wheel up/down, previous/next, center, play/pause, back, and volume up/down.
- V10 physically proved the Rockbox boot/autolaunch path but crashed after launch with Android reporting `Unfortunately, Rockbox has stopped`.
- V11 physically confirmed the Rockbox activity/service launch path, then failed at `System.loadLibrary("rockbox")` because Android searched `/vendor/lib` and `/system/lib` and did not find `librockbox.so`.
- V12 physically passed the native-library test: Rockbox loaded `librockbox.so`, extracted resources, entered native `main()`, and attached the framebuffer. The visible output was a repeated striped/grid display, indicating a framebuffer geometry/surface mismatch.
- V13 physically failed after forcing portrait: Rockbox launched, but the device UI stayed sideways after the crash and the marker showed a 320x480 native framebuffer against a 360x480 Android surface.
- Historical V14 restored landscape, rebuilt Rockbox as 480x360, and changed launch
  gating to wait for mounted external storage. It has been superseded by the V40 route
  package listed above.
- Y2 button keycodes and storage roots are documented.
- Bootloader unlocks and real-device `/proc` writes remain out of scope. Firmware
  flashing requires explicit operator approval, a verified package hash, `Download
  Only`, and a proven official-stock recovery path.

## Start Here

- V81 build, validation, and physical gate:
  [00_project_docs/Y2_V81_CONTINUOUS_HANDOFF_BUILD_AND_TEST.md](00_project_docs/Y2_V81_CONTINUOUS_HANDOFF_BUILD_AND_TEST.md)
- Latest working notes: [00_project_docs/ROADMAP.md](00_project_docs/ROADMAP.md)
- Running progress log: [00_project_docs/PROGRESS.md](00_project_docs/PROGRESS.md)
- Safety rules: [00_project_docs/SAFETY.md](00_project_docs/SAFETY.md)
- Install path decision: [00_project_docs/Y2_INSTALL_PATH_DECISION.md](00_project_docs/Y2_INSTALL_PATH_DECISION.md)
- ADB and firmware strategy visual explainer: [00_project_docs/Y2_ADB_AND_FIRMWARE_STRATEGY.html](00_project_docs/Y2_ADB_AND_FIRMWARE_STRATEGY.html)
- V7 discovery and Rockbox roadmap: [00_project_docs/Y2_V7_DISCOVERY_AND_ROCKBOX_ROADMAP.html](00_project_docs/Y2_V7_DISCOVERY_AND_ROCKBOX_ROADMAP.html)
- V8 physical result: [00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V8_PHYSICAL_RESULT.md](00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V8_PHYSICAL_RESULT.md)
- V9 validation: [00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V9_INPUT_VALIDATION.md](00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V9_INPUT_VALIDATION.md)
- V9 physical result: [00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V9_PHYSICAL_RESULT.md](00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V9_PHYSICAL_RESULT.md)
- V10 Rockbox baseline build: [00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V10_BASELINE_BUILD.md](00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V10_BASELINE_BUILD.md)
- V10 validation: [00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V10_BASELINE_VALIDATION.md](00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V10_BASELINE_VALIDATION.md)
- V11 Rockbox launch-marker build: [00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V11_LAUNCH_MARKER_BUILD.md](00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V11_LAUNCH_MARKER_BUILD.md)
- V11 validation: [00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V11_LAUNCH_MARKER_VALIDATION.md](00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V11_LAUNCH_MARKER_VALIDATION.md)
- V12 Rockbox system-libs build: [00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V12_SYSTEM_LIBS_BUILD.md](00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V12_SYSTEM_LIBS_BUILD.md)
- V12 validation: [00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V12_SYSTEM_LIBS_VALIDATION.md](00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V12_SYSTEM_LIBS_VALIDATION.md)
- V13 Rockbox display build: [00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V13_DISPLAY_BUILD.md](00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V13_DISPLAY_BUILD.md)
- V13 validation: [00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V13_DISPLAY_VALIDATION.md](00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V13_DISPLAY_VALIDATION.md)
- V14 Rockbox landscape build: [00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V14_LANDSCAPE_BUILD.md](00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V14_LANDSCAPE_BUILD.md)
- V14 validation: [00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V14_LANDSCAPE_VALIDATION.md](00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V14_LANDSCAPE_VALIDATION.md)
- Public install strategy: [00_project_docs/PUBLIC_INSTALL_STRATEGY.md](00_project_docs/PUBLIC_INSTALL_STRATEGY.md)
- Public access plan HTML: [00_project_docs/Y2_PUBLIC_ACCESS_PLAN.html](00_project_docs/Y2_PUBLIC_ACCESS_PLAN.html)
- Repository layout: [00_project_docs/REPO_LAYOUT.md](00_project_docs/REPO_LAYOUT.md)
- Y1 source review: [00_project_docs/Y1_ANDROID_SOURCE_REVIEW.md](00_project_docs/Y1_ANDROID_SOURCE_REVIEW.md)
- Y2 Rockbox patch plan: [00_project_docs/Y2_ROCKBOX_PATCH_PLAN.md](00_project_docs/Y2_ROCKBOX_PATCH_PLAN.md)
- Safe install path notes: [00_project_docs/SAFE_INSTALL_PATH_NOTES.md](00_project_docs/SAFE_INSTALL_PATH_NOTES.md)
- Offline pre-device plan: [00_project_docs/OFFLINE_PRE_DEVICE_PLAN.md](00_project_docs/OFFLINE_PRE_DEVICE_PLAN.md)
- Probe APK device checklist: [00_project_docs/PROBE_APK_DEVICE_TEST_CHECKLIST.md](00_project_docs/PROBE_APK_DEVICE_TEST_CHECKLIST.md)
- Baseline Rockbox build notes: [00_project_docs/BASELINE_ROCKBOX_BUILD_NOTES.md](00_project_docs/BASELINE_ROCKBOX_BUILD_NOTES.md)
- Baseline branch plan: [00_project_docs/BASELINE_BRANCH_PLAN.md](00_project_docs/BASELINE_BRANCH_PLAN.md)
- MTKClient test history: [00_project_docs/MTKCLIENT_TEST_HISTORY.md](00_project_docs/MTKCLIENT_TEST_HISTORY.md)
- Future features: [00_project_docs/FUTURE_FEATURES.md](00_project_docs/FUTURE_FEATURES.md)
- V40 physical USB failure diagnosis: [00_project_docs/Y2_V40_PHYSICAL_USB_FAILURE_AND_V41_PLAN.md](00_project_docs/Y2_V40_PHYSICAL_USB_FAILURE_AND_V41_PLAN.md)
- V41 build and physical test contract: [00_project_docs/Y2_V41_USB_STABILITY_BUILD_AND_TEST.md](00_project_docs/Y2_V41_USB_STABILITY_BUILD_AND_TEST.md)
- V41 cold-boot failure and V42 build/test contract: [00_project_docs/Y2_V41_PHYSICAL_COLD_BOOT_FAILURE_AND_V42_BUILD.md](00_project_docs/Y2_V41_PHYSICAL_COLD_BOOT_FAILURE_AND_V42_BUILD.md)
- V42 stock-power failure and V43 build/test contract: [00_project_docs/Y2_V42_PHYSICAL_STOCK_POWER_FAILURE_AND_V43_BUILD.md](00_project_docs/Y2_V42_PHYSICAL_STOCK_POWER_FAILURE_AND_V43_BUILD.md)
- V43 initial-stock failure and V44 build/test contract: [00_project_docs/Y2_V43_PHYSICAL_INITIAL_STOCK_FAILURE_AND_V44_BUILD.md](00_project_docs/Y2_V43_PHYSICAL_INITIAL_STOCK_FAILURE_AND_V44_BUILD.md)
- V51 no-firmware-HOME control and physical gate: [00_project_docs/Y2_V51_FULL_STOCK_V42_BOOT_NO_FIRMWARE_HOME_BUILD.md](00_project_docs/Y2_V51_FULL_STOCK_V42_BOOT_NO_FIRMWARE_HOME_BUILD.md)
- Codex working instructions: [CODEX.md](CODEX.md)
- Original handoff copy: [00_project_docs/handoff/Y2_Rockbox_Codex_Handoff.md](00_project_docs/handoff/Y2_Rockbox_Codex_Handoff.md)

## Confirmed Y2 Facts

```text
Device: Innioasis Y2
Firmware/system version: 3.1.7
Android base: Android 4.4.2 / SDK 19
Platform/SoC: MediaTek MT6582 family
Board/platform: eastaeon82_wet_kk
Partition layout: MBR/EBR, not GPT
```

Confirmed key map:

```text
19 = wheel/up movement
20 = wheel/down movement
21 = left / previous
22 = right / next
4  = back
85 = play/pause
66 = center / OK
24 = volume up
25 = volume down
```

Likely storage roots:

```text
/storage/sdcard0
/storage/sdcard0/Music
/storage/sdcard1
/storage/sdcard1/Music
```

## Repo Policy

Generated firmware extractions, raw images, APK unpack trees, tool binaries, build outputs, and device dumps are ignored by git by default. Keep small analysis notes, patches, and source changes under version control.
