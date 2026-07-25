# Y2 simulator feasibility

Date: 2026-07-17

## Decision

A useful Y2 simulator is feasible and has been proven in this repository.
It should be built as a layered test rig, not as a cycle-accurate MT6582
virtual machine:

1. Use the native 480x360 Rockbox SDL simulator for the fast inner loop.
2. Add an Android 4.4/API-19 x86 AVD for Activity, Service, receiver, HOME
   routing, and storage-contract tests.
3. Keep one physical-device acceptance pass for bootloader, kernel, power,
   USB gadget, and analogue hardware behaviour.

Booting the stock Y2 firmware package unchanged in ordinary QEMU is not a
practical route. QEMU can emulate the Cortex-A7 instruction set, but it has no
MT6582/Y2 machine model or models for the Y2's MediaTek peripherals.

No command in this investigation wrote to, flashed, or rebooted the physical
Y2.

## Confirmed hardware and platform inventory

| Area | Finding | Confidence and evidence |
|---|---|---|
| SoC | MediaTek MT6582, quad Cortex-A7 family | Confirmed by `ro.mediatek.platform=MT6582` and `ro.hardware=mt6582` in [`y2_build_prop.txt`](../04_theme_analysis/y2_build_prop.txt). MediaTek's own MT6582 announcement describes a quad Cortex-A7 SoC. |
| OS | Android 4.4.2, API 19, `armeabi-v7a` | Confirmed in [`y2_build_prop.txt`](../04_theme_analysis/y2_build_prop.txt). |
| Board | Product board `Y2`; MediaTek board config `eastaeon82_wet_kk` | Confirmed in the extracted build properties and firmware tree. |
| Display | 480x360 landscape, 160 dpi, ST7701 HVGA DSI video panel | Touch bounds are confirmed in [`input-devices.txt`](../Progress%20logs/v33-root-adb-online/input-devices.txt). The live kernel command line identifies `st7701_hvga_dsi_vdo_boe`. |
| Input | MediaTek keypad, touch panel/keypad, and ACCDET devices | Confirmed in [`input-devices.txt`](../Progress%20logs/v33-root-adb-online/input-devices.txt). |
| Y2 keys | Up 19, Down 20, Left 21, Right 22, Back 4, Play/Pause 85, Enter 66, Volume Up 24, Volume Down 25 | Confirmed by physical captures summarized in [`ROADMAP.md`](ROADMAP.md). |
| RAM | 1 GiB (`0x40000000`) | Confirmed by read-only MTK client interrogation in [`MTKCLIENT_TEST_HISTORY.md`](MTKCLIENT_TEST_HISTORY.md). |
| Storage | eMMC; user area `0x1d2000000` bytes, plus boot/RPMB regions | Confirmed by read-only MTK client interrogation and the MT6582 scatter layout. |
| Headphone audio | Cirrus Logic CS43131 DAC with integrated headphone driver | The live kernel symbol table contains the Y2's CS43131 I2C, power, frequency, volume, and headphone-switch functions in [`kallsyms.txt`](../Progress%20logs/v33-root-adb-online/kallsyms.txt). Cirrus documents the part as a 32-bit DAC/headphone driver. |
| Speaker path | `oca72559_on` is called by the audio output path | Confirmed in physical dmesg captures. The exact component role is not independently documented, so it should be treated as an audio-path device rather than assumed in the simulator. |
| PMIC | MediaTek MT6323 | Confirmed by suspend, resume, shutdown, probe, and power-state symbols in [`kallsyms.txt`](../Progress%20logs/v33-root-adb-online/kallsyms.txt). |
| Touch controller | SPT511x family/controller firmware | Confirmed by flash, EEPROM, firmware-update, and firmware-data symbols in [`kallsyms.txt`](../Progress%20logs/v33-root-adb-online/kallsyms.txt). |
| FM | MediaTek MT6627 FM path | Confirmed by kernel symbols, `libfmmt6627.so`, firmware blobs, and `mt6627_fm_cust.cfg`. This does not by itself prove that every wireless function uses a discrete MT6627 package. |
| Graphics | OpenGL ES 2.0; a Mali kernel driver is present | GLES version is confirmed by build properties. The exact Mali core/configuration is not sufficiently proven and should not be hardcoded into a model. |
| USB | Android mass-storage/MTP framework plus MediaTek USB gadget/kernel path | Confirmed by build properties, installed system files, and physical logs. Electrical enumeration and remount behaviour remain hardware-only tests. |

Primary online references:

- [MediaTek MT6582 Android One announcement](https://www.mediatek.com/ja-jp/press-room/mediatek-teams-with-google-on-android-one-to-create-affordable-smartphones-for-emerging-markets)
- [Cirrus Logic CS43131 product page](https://www.cirrus.com/products/cs43131)
- [QEMU Arm system-emulation documentation](https://www.qemu.org/docs/master/system/target-arm.html)
- [Android Emulator command-line documentation](https://developer.android.com/studio/run/emulator-commandline)
- [AOSP Cuttlefish overview](https://source.android.com/docs/devices/cuttlefish)

## What was implemented and tested

The Rockbox source already contained the generic SDL simulator, but its
Android/Y2 target was incomplete. This prototype adds:

- a Y2/Android simulator button map;
- a 480x360, no-device-bezel SDL window definition;
- Android-target simulator configure/link fixes;
- simulator-safe USB and playlist-path handling;
- a rootless WSL SDL dependency setup;
- host builds of 40 Rockbox codecs;
- resource staging from the current V54 full package;
- build and run scripts.

Test result:

- cold isolated build: passed in approximately 59 seconds;
- binary `--help` smoke test: passed;
- headless runtime: remained alive until the deliberate 8-second timeout;
- output binary: `12_build_outputs/y2-simulator/rockbox-y2-simulator`;
- SHA-256: `bbec1510b9bed3f6223aa5339e7833e5913af22292c053d6c349f6a76c75e5cc`.

The simulator still reports harmless missing default Cabbie/Tango theme
assets because the current V54 resource package contains the project's custom
theme set. The runtime continues with its built-in font and available assets.

Build from PowerShell:

```powershell
$wslRepo = (wsl wslpath -a (Get-Location).Path).Trim()
wsl -d Ubuntu -- bash "$wslRepo/00_tools/build_y2_simulator_wsl.sh"
```

Run:

```powershell
$wslRepo = (wsl wslpath -a (Get-Location).Path).Trim()
wsl -d Ubuntu -- bash "$wslRepo/00_tools/run_y2_simulator_wsl.sh"
```

Keyboard mapping:

| PC key | Y2 input |
|---|---|
| Up / Down | Wheel anticlockwise / clockwise |
| Left / Right | Previous / next |
| Enter | Centre / OK |
| Escape | Back |
| M | Menu |
| Space or P | Play / pause |
| Page Up / Page Down | Volume up / down |
| `[` / `]` | Media previous / next |

## Coverage

| Test area | Native SDL | API-19 AVD | Physical Y2 |
|---|---:|---:|---:|
| Rockbox menus, settings, themes, touch layout | Strong | Strong | Final check |
| Y2 key/action mapping and long presses | Strong logical coverage | Strong Android key-event coverage | Final electrical check |
| Database, playlists, filesystem edge cases | Strong with fixture storage | Strong with AVD storage | Final SD/eMMC check |
| Codecs, DSP, playback state, crashes | Strong with host codecs | Strong with x86 codecs | Final DAC/output check |
| Activity/Service/BroadcastReceiver lifecycle | No | Strong | Final check |
| HOME selection, boot-completed, process relaunch | No | Partial to strong with test doubles | Required for vendor-framework differences |
| Stock MediaTek services/HAL and signature permissions | No | Weak without a custom image/mocks | Required |
| Full stock `system.img`, `boot.img`, LK, preloader | No | No | Required |
| Suspend/resume, charging, MT6323, battery | No | Contract mocks only | Required |
| USB mass-storage gadget and host enumeration | No | Contract mocks only | Required |
| CS43131/OCA72559 analogue path and audio quality | Logical audio only | Logical audio only | Required |
| ST7701 timing, touch electronics, FM, Bluetooth, Wi-Fi | No | Generic virtual hardware only | Required |
| Flash-package integrity | Existing offline validators | No | One release-candidate flash |

## Why full MT6582 emulation is not recommended

QEMU's Arm documentation explicitly notes that firmware for one Arm machine
normally will not boot on another, and an image whose board is absent from
`-machine help` will almost certainly not boot. QEMU has a generic `virt`
machine and Cortex-A7 CPU emulation, but no MT6582/Y2 board.

A full model would need, at minimum, MediaTek interrupt/timer/clock plumbing,
eMMC layout, display pipeline, keypad/touch, MT6323 power management, USB
gadget, audio interfaces, and enough proprietary Android HAL behaviour to
satisfy the vendor userspace. That is a separate emulator-development project,
not a cost-effective build-testing tool.

Cuttlefish is also not a fit for an exact Y2 image: AOSP documents support for
API levels after 28, while the Y2 is API 19, and Cuttlefish deliberately differs
at the HAL/custom-hardware layer.

## Recommended next increment

The local Android SDK catalog still offers both API-19 x86 and ARMv7 system
images. The current V54 APK contains only `lib/armeabi` native libraries, so
the practical Android layer is:

1. build target `207` (`androidx86`) alongside the physical ARM APK;
2. create a 480x360, 160-dpi, API-19 x86 AVD;
3. install the x86 APK through `adb`;
4. inject Y2 keys through `adb shell input keyevent`;
5. put root/system-property/UMS/vendor calls behind interfaces with deterministic
   fake implementations;
6. replay the V52, V53, and V54 route timelines as automated tests.

An ARM API-19 image could run the current APK without rebuilding, but it would
use slow software CPU emulation. The x86 build is the better continuous-test
path.

The release flow should become:

1. offline firmware/package validators;
2. native Y2 simulator smoke and regression tests on every build;
3. API-19 AVD lifecycle/route tests when Android or system-app code changes;
4. one scripted physical acceptance pass for each release candidate.
