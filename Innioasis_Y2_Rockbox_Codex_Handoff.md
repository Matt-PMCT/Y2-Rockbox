# Innioasis Y2 Rockbox / Root / Boot Customisation Handoff

> **Current continuation (2026-07-18):** Read
> [`00_project_docs/Y2_SESSION_HANDOFF_20260718_V59_POST_TEST.md`](00_project_docs/Y2_SESSION_HANDOFF_20260718_V59_POST_TEST.md)
> first. It is written for immediate intake of the just-completed V59 physical result,
> including SD evidence preservation, result branches, and the exact V60 boundary.
> The material below is retained as historical project context and is not the current
> flash instruction.

**Prepared for:** Codex
**User:** Bryce
**Purpose:** Continue implementation work for enabling Rockbox on the Innioasis Y2, gaining sufficient development/root access, and customising boot logos and animations.

---

# 1. Executive Summary

The target is **not** to replace Android immediately with a fully native Rockbox firmware.

The preferred architecture is:

> **Stock Innioasis Y2 Android firmware + ADB/development access + Rockbox installed as the main launcher/system application + customised `logo.bin` and `bootanimation.zip`.**

This preserves the Y2’s proprietary hardware support for:

- display
- touch wheel and physical buttons
- DAC/audio stack
- microSD storage
- Bluetooth
- power management
- suspend/resume

Rockbox should initially run as an Android-hosted application while Android remains underneath.

The user already has:

- a clean recovery path
- official stock firmware from Innioasis support
- the official flashing utility/instructions
- confidence that the device can be restored if testing fails

The first development goal should be:

1. Inspect the official Y2 firmware package.
2. Confirm partition names and image formats.
3. Enable ADB or root ADB.
4. Install and test the existing Android Rockbox build as a normal app.
5. Map Y2 wheel/buttons.
6. Integrate Rockbox into `system.img`.
7. Make Rockbox the default launcher.
8. Replace the Android boot animation.
9. Replace the static MediaTek boot logo in `logo.bin`.

Do **not** initially modify:

- preloader
- NVRAM
- SECCFG
- MBR/EBR
- partition layout
- LK/UBOOT
- radio/audio calibration data

---

# 2. User Goal

Bryce wants to:

- gain enough root/development access to run Rockbox on the Innioasis Y2
- make Rockbox the primary interface
- retain the stock Android hardware layer underneath
- ultimately change:
  - the first static boot image
  - the Android boot animation
  - startup flow before the Innioasis branding
- preserve a clean restore route through the official Innioasis firmware and flasher

The desired result should feel like a dedicated Rockbox player rather than an Android device.

---

# 3. Known Device Information

The Y2 appears to use:

- **SoC:** MediaTek MT6582
- **Android base:** Android 4.4 / KitKat AOSP-derived firmware
- **Project identifier:** `eastaeon82_wet_kk`
- **Storage:** eMMC

Known partition mapping from the available Y2 scatter file:

| Partition | File |
|---|---|
| PRELOADER | `preloader_eastaeon82_wet_kk.bin` |
| UBOOT | `lk.bin` |
| BOOTIMG | `boot.img` |
| RECOVERY | `recovery.img` |
| SEC_RO | `secro.img` |
| LOGO | `logo.bin` |
| ANDROID | `system.img` |
| CACHE | `cache.img` |
| USRDATA | `userdata.img` |

Important partition sizes from the known scatter:

- `BOOTIMG`: `0x1000000`
- `RECOVERY`: `0x1000000`
- `LOGO`: `0x300000`
- `ANDROID`: `0x33400000`

The stock scatter should still be treated as the source of truth for the exact support firmware package Bryce has.

---

# 4. Existing Community Work

## Rockbox Android fork

Repository discovered:

```text
https://github.com/ryan-specter/rockbox-y2
```

Important warning:

- The repository currently appears to still be substantially Y1-oriented.
- Its default branch was observed as `y1`.
- Its README describes a Rockbox Android fork for the Innioasis Y1.
- Existing full-ROM installation instructions reference:
  - Y1 firmware images
  - MT6572
  - Y1 scatter files

Therefore:

> Do not flash a complete ROM package from that repository onto the Y2.

Useful parts to reuse:

- Android Rockbox source
- APK structure
- `librockbox.so`
- `.rockbox` assets
- launcher behaviour
- dual-boot logic
- button mapping logic
- Rockbox themes
- Android integration scripts

## Existing Y1 installation model

The Y1 installation process places:

```text
/system/app/org.rockbox.apk
/system/lib/librockbox.so
/data/data/org.rockbox/lib/
```

It also modifies Android key-layout files and then selects Rockbox as the launcher.

This is the model to port to the Y2, but all firmware images and keymaps must come from the Y2 stock firmware.

## MediaTek image tool

Repository:

```text
https://github.com/rom1nux/mtkimg
```

It supports:

- unpacking/repacking `boot.img`
- unpacking/repacking `recovery.img`
- unpacking/repacking `logo.bin`
- preserving original image size during repack

Typical commands:

```bash
./mtkimg unpack boot.img
./mtkimg repack newboot.img

./mtkimg unpack -t logo logo.bin
./mtkimg repack -t logo newlogo.bin
```

## MTKClient

Repository:

```text
https://github.com/bkerler/mtkclient
```

Useful commands:

```bash
python mtk.py printgpt
python mtk.py rl backups/y2-stock
python mtk.py r preloader backups/preloader.bin --parttype=boot1
python mtk.py w logo newlogo.bin
python mtk.py reset
```

Use the exact partition names returned by the actual device/scatter.

---

# 5. Recommended Development Architecture

## Preferred final architecture

```text
MediaTek bootloader
        ↓
Custom static logo from logo.bin
        ↓
Android kernel + stock vendor hardware support
        ↓
Custom bootanimation.zip
        ↓
Rockbox launched as HOME/default launcher
        ↓
Optional path back to stock Innioasis launcher
```

Android should remain hidden beneath Rockbox.

## Why not native Rockbox first

A native Rockbox port would require direct support for:

- framebuffer/display
- input wheel
- hardware buttons
- audio codec/DAC
- SD storage
- battery gauge
- suspend/resume
- charging
- USB
- Bluetooth
- power-off/reboot

Root access does not automatically provide these drivers to Rockbox.

The Android-hosted Rockbox approach avoids this problem by using Android’s existing hardware abstraction and kernel drivers.

---

# 6. Proposed Work Plan

## Phase 1 — Inspect the official firmware package

Create a workspace:

```text
innioasis-y2-dev/
├── stock/
├── backups/
├── unpacked/
├── patched/
├── tools/
├── logs/
└── docs/
```

Copy the official firmware package into:

```text
stock/original/
```

Record hashes:

### PowerShell

```powershell
Get-ChildItem .\stock\original -File |
    Get-FileHash -Algorithm SHA256 |
    Export-Csv .\stock\original\SHA256SUMS.csv -NoTypeInformation
```

Inspect:

- scatter file
- `boot.img`
- `system.img`
- `logo.bin`
- `lk.bin`
- recovery image
- updater/flasher configuration

Questions Codex should answer from the actual files:

1. Is `system.img`:
   - YAFFS
   - ext4
   - Android sparse ext4
   - another MediaTek format?
2. What compression is used in `boot.img` ramdisk?
3. Does `logo.bin` unpack successfully with `mtkimg`?
4. What is the exact display resolution?
5. Does stock firmware already contain `bootanimation.zip`?
6. Which package is the stock launcher?
7. Which key-layout file handles wheel/buttons?
8. Is ADB disabled in `build.prop`, `default.prop`, USB init scripts, or all three?

---

## Phase 2 — Establish ADB

On stock firmware:

```powershell
adb devices
```

If detected:

```powershell
adb shell id
adb shell getprop ro.build.version.release
adb shell getprop ro.build.type
adb shell getprop ro.product.cpu.abi
adb shell getprop ro.secure
adb shell getprop ro.debuggable
adb shell getprop persist.sys.usb.config
adb shell getenforce
adb shell cat /proc/cpuinfo
adb shell df
adb shell mount
```

Test:

```powershell
adb root
adb shell id
adb remount
```

### Possible outcomes

#### A. Root ADB already works

Proceed directly to Rockbox integration.

#### B. ADB works as `shell`

Still enough to test Rockbox as an ordinary app.

Later patch:

- `boot.img`
- `default.prop`
- USB init scripts
- potentially `adbd`

#### C. ADB is unavailable

Compare the official stock firmware with any Y2 engineering/ATA firmware.

Inspect:

```text
boot.img ramdisk:
- default.prop
- init.rc
- init.*.usb.rc
- sbin/adbd

system.img:
- build.prop
- init scripts
- USB configuration
```

Prefer borrowing known-good development settings from a matching Y2 engineering image over using a random Android exploit.

---

## Phase 3 — Test Rockbox without root

Install Rockbox as a user app first.

```powershell
adb install -r rockbox.apk
adb shell monkey -p org.rockbox -c android.intent.category.LAUNCHER 1
```

Copy matching Rockbox assets:

```powershell
adb push .rockbox /sdcard/.rockbox
```

Determine real storage paths:

```powershell
adb shell ls -la /storage
adb shell ls -la /mnt
adb shell mount
```

Possible paths:

```text
/storage/sdcard0
/storage/sdcard1
/mnt/sdcard
/mnt/ext_sd
/sdcard
```

### Validate

- APK launches
- correct screen scaling
- audio output works
- headphone output works
- volume behaves correctly
- FLAC plays
- MP3 plays
- internal storage visible
- removable microSD visible
- playback continues with screen off
- suspend/resume works
- no conflict with stock player
- reboot does not corrupt Rockbox database/config

Do not integrate Rockbox into firmware until this proof-of-concept passes.

---

## Phase 4 — Map Y2 controls

Run:

```powershell
adb shell getevent -lp
adb shell getevent -lt
```

Record Linux input codes for:

- wheel clockwise
- wheel anticlockwise
- centre click
- back/menu
- play/pause
- previous
- next
- volume up
- volume down
- power short press
- power long press
- any hold/lock behaviour

Inspect key layouts:

```powershell
adb shell ls -la /system/usr/keylayout
adb shell cat /system/usr/keylayout/Generic.kl
```

Look for:

```text
mtk-kpd.kl
gpio-keys.kl
ACCDET.kl
Vendor_xxxx_Product_xxxx.kl
```

Prefer modifying the hardware-specific `.kl` file rather than globally replacing `Generic.kl`.

Create a mapping document:

```text
docs/y2-input-map.md
```

Example table:

| Physical control | Linux event | Android keycode | Rockbox action |
|---|---:|---|---|
| Wheel CW | TBD | TBD | Scroll down / volume up |
| Wheel CCW | TBD | TBD | Scroll up / volume down |
| Centre | TBD | DPAD_CENTER | Select |
| Back | TBD | BACK | Back |
| Play | TBD | MEDIA_PLAY_PAUSE | Play/Pause |
| Previous | TBD | MEDIA_PREVIOUS | Previous |
| Next | TBD | MEDIA_NEXT | Next |
| Volume Up | TBD | VOLUME_UP | Volume up |
| Volume Down | TBD | VOLUME_DOWN | Volume down |

---

## Phase 5 — Development root

The cleanest target is:

> USB-only root ADB, not general-purpose persistent root for every app.

Inspect `boot.img` and compare stock vs engineering firmware.

Candidate properties:

```properties
ro.secure=0
ro.debuggable=1
persist.service.adb.enable=1
```

These are not sufficient by themselves if `adbd` was compiled to drop privileges.

Compare binaries:

```bash
sha256sum stock-adbd engineering-adbd
strings stock-adbd | grep -i root
strings engineering-adbd | grep -i root
```

The development boot image should:

- retain stock kernel
- retain stock drivers
- enable USB ADB
- optionally run `adbd` as root
- avoid network ADB
- avoid changes to preloader/LK
- remain within the original BOOTIMG partition size

Flash only `BOOTIMG` when testing.

### Fallback

If root ADB is too difficult, patch `system.img` offline.

Runtime root is convenient but not essential for:

- system-app installation
- keymap changes
- boot animation replacement
- launcher replacement
- build.prop changes

---

## Phase 6 — Integrate Rockbox into stock system

Use the Y2 stock `system.img` as the base.

Add:

```text
/system/app/Rockbox.apk
/system/lib/librockbox.so
```

Permissions:

```text
owner: root
group: root
mode: 0644
```

Keep `.rockbox` assets on writable storage:

```text
/sdcard/.rockbox
```

or the confirmed microSD path.

Do not mix versions:

- APK
- `librockbox.so`
- codecs
- plugins
- `.rockbox` assets

They must come from the same build/commit.

Confirm ABI:

```powershell
adb shell getprop ro.product.cpu.abi
```

Likely targets:

```text
armeabi
armeabi-v7a
```

---

## Phase 7 — Launcher behaviour

### Preferred development approach

Use a minimal launcher chooser:

```text
Rockbox
Stock Innioasis
```

Suggested behaviour:

- auto-launch Rockbox after two seconds
- hold Back/Menu during startup to open stock launcher
- hold Play/Pause to open Android settings/development menu

This gives a safe fallback during testing.

### Later

Set Rockbox as the default HOME activity.

Retain the stock launcher package until Rockbox is fully stable.

Do not uninstall stock applications early.

---

## Phase 8 — Boot animation

Search extracted system:

```bash
find extracted-system -iname '*bootanimation*'
```

Expected location:

```text
/system/media/bootanimation.zip
```

Structure:

```text
bootanimation/
├── desc.txt
├── part0/
│   ├── frame000.png
│   ├── frame001.png
│   └── ...
└── part1/
    ├── frame000.png
    └── ...
```

Example `desc.txt`:

```text
320 240 24
c 1 0 part0
p 0 0 part1
```

Use the actual Y2 framebuffer size.

Build without compression:

```bash
zip -0qry ../bootanimation.zip desc.txt part*
```

Recommended sequence:

```text
Custom static logo
        ↓
Innioasis logo recreated as early animation frames
        ↓
Rockbox animation
        ↓
Rockbox launcher
```

This allows a custom screen before Innioasis branding without patching LK.

---

## Phase 9 — Static boot logo

The first static image is expected in:

```text
logo.bin
```

Use:

```bash
./mtkimg unpack -t logo logo.bin
```

Before modifying:

1. unpack stock image
2. repack without changes
3. verify output size
4. unpack repacked image again
5. compare extracted contents
6. only then replace one image

Repack:

```bash
./mtkimg repack -t logo newlogo.bin
```

Flash only the `LOGO` partition.

Do not modify `lk.bin` merely to change branding.

---

# 7. Proposed First Development ROM

Name:

```text
Y2-Rockbox-Dev-01
```

## `boot.img`

- enable ADB
- attempt root ADB
- retain stock kernel
- retain stock drivers

## `system.img`

- add Rockbox APK
- add matching `librockbox.so`
- add Y2-specific key mappings
- add custom boot animation
- retain stock launcher
- retain stock audio framework
- retain stock hardware services

## `logo.bin`

- replace static startup image

## Do not modify

- preloader
- NVRAM
- SECCFG
- LK/UBOOT
- MBR/EBR
- recovery
- partition layout
- hardware calibration data

---

# 8. Test Order

1. Verify official restore process still works.
2. Hash and archive all stock firmware.
3. Boot stock firmware and collect ADB/device information.
4. Test Rockbox as a user app.
5. Validate audio and storage.
6. Map all physical inputs.
7. Patch and flash `boot.img` only.
8. Verify root ADB or development ADB.
9. Revert to stock `boot.img` to prove rollback.
10. Patch and flash `system.img`.
11. Verify Rockbox as launcher.
12. Verify stock launcher fallback.
13. Replace `bootanimation.zip`.
14. Replace `logo.bin`.
15. Test repeated cold boots.
16. Test charging.
17. Test screen-off playback.
18. Test sleep/wake.
19. Test microSD removal/reinsertion.
20. Test full official restore again.

---

# 9. Acceptance Criteria

The first successful milestone is complete when:

- Y2 boots reliably
- Rockbox launches automatically
- headphone audio works
- FLAC and MP3 playback work
- microSD music is visible
- wheel/buttons are usable
- volume buttons work
- screen-off playback works
- stock launcher can still be opened
- ADB remains available
- custom Android boot animation works
- custom static boot logo works
- official stock firmware can still be restored

---

# 10. Important Risks

## High risk

- flashing Y1 firmware images onto Y2
- changing preloader
- changing LK/UBOOT
- flashing wrong scatter
- formatting all eMMC
- overwriting NVRAM/calibration partitions
- using mixed Rockbox APK/library/assets
- removing stock launcher too early
- assuming `system.img` is ext4 without checking
- assuming `ro.secure=0` alone enables root ADB

## Lower risk

- testing Rockbox APK as a user app
- reading input events
- extracting firmware offline
- changing `bootanimation.zip`
- changing only `logo.bin`
- flashing only `BOOTIMG`, `ANDROID`, or `LOGO` with verified backups

---

# 11. Immediate Codex Task

The next concrete action should be:

> Inspect Bryce’s official Innioasis Y2 firmware package and generate exact unpack/patch/repack scripts for `boot.img`, `system.img`, and `logo.bin`.

Codex should request or locate the following files in the working directory:

```text
MT6582_Android_scatter*.txt
boot.img
system.img
logo.bin
lk.bin
recovery.img
```

Then produce:

```text
scripts/
├── inspect_firmware.ps1
├── unpack_boot.sh
├── repack_boot.sh
├── inspect_system.sh
├── unpack_system.sh
├── repack_system.sh
├── unpack_logo.sh
├── repack_logo.sh
├── verify_images.py
└── flash_selected_partitions.ps1
```

Scripts should:

- fail safely
- create backups automatically
- check SHA-256 hashes
- check image sizes against scatter limits
- never flash preloader by default
- require explicit partition selection
- log every operation
- support rollback to stock images

---

# 12. Research References

Rockbox Android/Y1 fork:

```text
https://github.com/ryan-specter/rockbox-y2
```

MTKClient:

```text
https://github.com/bkerler/mtkclient
```

MediaTek image unpack/repack utility:

```text
https://github.com/rom1nux/mtkimg
```

Android boot animation format:

```text
https://android.googlesource.com/platform/frameworks/base/+/master/cmds/bootanimation/FORMAT.md
```

Y1 Rockbox release location referenced by the project:

```text
https://github.com/rockbox-y1/rockbox/releases
```

---

# 13. Full Conversation Transcript

## User

If one’s goal was to gain root access to the source code of the innioasis y2. How would go about it?
Do research and suggest build/work path.
Like access as far as putting custom boot screens in front of the innioasis logos.

---

## Assistant

# Bottom line

This looks **quite achievable**, but there are three different goals hiding inside “root access”:

1. **Change the boot logo or animation** — probably does **not** require root.
2. **Gain a root shell and modify the installed system** — requires an engineering build or patched firmware.
3. **Obtain the original source code** — root will not provide this. You will receive compiled APKs, native libraries, boot images and configuration files that can be decompiled or reverse-engineered.

The promising discovery is that the Y2 has already been identified as a **MediaTek MT6582 device using an Android 4.4 AOSP base**, and an engineering Y2 firmware release was published on June 22, 2026.

The community updater’s Y2 configuration identifies the underlying project as `eastaeon82_wet_kk` and maps the important partitions:

- `UBOOT` → `lk.bin`
- `BOOTIMG` → `boot.img`
- `LOGO` → `logo.bin`
- `ANDROID` → `system.img`

That partition layout gives you a clear route into the device.

---

# Recommended development path

## Phase 1: Create a guaranteed recovery route

Do this before changing a single image.

Ideally, use a **second Y2 as your development unit**. Your current player remains the known-good reference.

I would use:

- **Windows:** drivers, Innioasis Updater and SP Flash Tool recovery.
- **Ubuntu or WSL:** unpacking, modifying and rebuilding firmware images.
- Keep USB flashing on Windows initially; use Linux or WSL primarily for offline firmware work.

Install the current Innioasis Updater because it already includes Y2-specific MT6582 scatter and flashing configuration. The updater project packages ROMs in a format compatible with both SP Flash Tool and MTKClient.

### Dump the device

With MTKClient installed, start by listing the actual partition names:

```powershell
python mtk.py printgpt
```

Then make a full partition dump:

```powershell
python mtk.py rl backups\y2-stock
```

The MTKClient documentation specifically supports `printgpt`, dumping all partitions with `rl`, targeted partition reads and writing individual partitions.

The preloader can reside in a separate eMMC boot region, so back that up independently:

```powershell
python mtk.py r preloader backups\preloader.bin --parttype=boot1
```

Also save targeted copies of:

- `logo`
- `bootimg` or `boot`
- `uboot` or `lk`
- `android` or `system`
- `recovery`
- `nvram`
- `pro_info`
- `protect_f`
- `protect_s`
- `seccfg`

Use the **exact names returned by `printgpt`**. Do not assume that the partition is called `boot`; the scatter calls it `BOOTIMG`.

Generate hashes for every backup:

```powershell
Get-FileHash .\backups\y2-stock\* -Algorithm SHA256 |
    Export-Csv .\backups\y2-stock\hashes.csv -NoTypeInformation
```

Store one untouched copy somewhere outside your working folder.

### Important warning about the engineering firmware

The available release is described as **engineering firmware**, sometimes referred to as the ATA ROM. I would not assume it is identical to the retail Y2 firmware. It may contain factory testing software, different audio configuration or incomplete support for the wheel, DAC, buttons and SD card.

Treat it as:

- A valuable source of compatible Y2 binaries.
- A possible recovery tool.
- A way to investigate ADB and root access.

Do **not** treat it as your only recovery image until you have successfully restored your own retail dump.

---

# Phase 2: Map what appears during startup

The Y2 probably has several visually separate boot stages.

## Stage A: MediaTek bootloader logo

Likely stored in:

```text
logo.bin
```

The separate `LOGO` partition strongly suggests this contains one or more static images displayed by the MediaTek bootloader before Android starts.

## Stage B: Kernel and Android startup

Controlled by:

```text
boot.img
```

This contains the kernel and ramdisk, including early startup configuration, ADB behaviour and potentially SELinux settings.

## Stage C: Android boot animation

Usually stored at:

```text
/system/media/bootanimation.zip
```

Android’s boot-animation format uses a `desc.txt` file plus directories containing sequential PNG frames. The ZIP is normally stored without compression.

## Stage D: Innioasis application splash

There may be another Innioasis screen inside:

- The launcher APK.
- The music player APK.
- A framework resource package.
- A startup application.

That screen would be found by decompiling the stock applications rather than editing `logo.bin`.

---

# Phase 3: First modification — custom static boot screen

This is the best first milestone because it does not require Android root and only changes one relatively small partition.

## Extract `logo.bin`

An open-source utility called `mtkimg` supports unpacking and repacking MediaTek `logo.bin`, `boot.img` and `recovery.img` files while retaining the original image size.

Typical commands are:

```bash
./mtkimg unpack -t logo logo.bin
```

After replacing the relevant image:

```bash
./mtkimg repack -t logo newlogo.bin
```

Because `mtkimg` is old, confirm that it correctly understands the Y2 file before flashing:

1. Unpack `logo.bin`.
2. Repack it without changing anything.
3. Confirm the new file is the expected size.
4. Unpack the repacked file again.
5. Compare every extracted image and configuration file.
6. Only then replace one bitmap.

If `mtkimg` cannot parse the Y2 format, inspect it with:

```bash
file logo.bin
binwalk logo.bin
strings -a logo.bin | less
xxd -l 256 logo.bin
```

## Flash only the logo partition

Once verified:

```powershell
python mtk.py w logo newlogo.bin
python mtk.py reset
```

Again, substitute the exact partition name reported by `printgpt`.

A broken `logo.bin` will usually leave the device booting with a blank or corrupted early screen, whereas a broken preloader can prevent normal USB recovery. That is why you should modify `logo.bin`, not the preloader.

---

# Putting your screen before the Innioasis logo

There are two ways to interpret this.

## Practical method

Use this startup sequence:

1. Your custom static image from `logo.bin`.
2. The original Innioasis logo recreated as the first frames of `bootanimation.zip`.
3. Your desired animated transition.
4. Innioasis launcher.

This gives you a custom screen **before** the Innioasis logo without altering the bootloader’s execution logic.

For example:

```text
Custom Y2 screen
        ↓
Innioasis logo
        ↓
Short custom animation
        ↓
Player interface
```

## Hard method

To display:

```text
Custom bootloader image
        ↓ delay
Original bootloader Innioasis image
```

you may have to reverse-engineer and modify `lk.bin`.

The scatter identifies `lk.bin` as the Y2’s UBOOT partition.

You would need to:

1. Load `lk.bin` into Ghidra.
2. Identify the MTK logo-loading functions.
3. Locate the bitmap index passed to the display routine.
4. Add a second display call and delay.
5. Rebuild or binary-patch LK without exceeding the partition size.
6. Flash only UBOOT/LK.

That is considerably riskier. I would leave `lk.bin` untouched until logo and system partition restoration have both been proven.

---

# Phase 4: Add a proper boot animation

First determine the actual display size:

```bash
adb shell cat /sys/class/graphics/fb0/virtual_size
```

Other useful commands:

```bash
adb shell dumpsys display
adb shell wm size
```

One of them should reveal the framebuffer dimensions.

A basic animation package would look like:

```text
bootanimation/
├── desc.txt
├── part0/
│   ├── frame000.png
│   ├── frame001.png
│   └── frame002.png
└── part1/
    ├── frame000.png
    └── frame001.png
```

Example `desc.txt`:

```text
320 240 20
c 1 0 part0
p 0 0 part1
```

The real width and height should match the Y2 framebuffer.

Create the ZIP without compression:

```bash
cd bootanimation
zip -0 -r ../bootanimation.zip desc.txt part0 part1
```

You can install it in one of two ways:

### With root

```bash
adb root
adb remount
adb push bootanimation.zip /system/media/bootanimation.zip
adb shell chmod 0644 /system/media/bootanimation.zip
adb reboot
```

### Without root

1. Extract `system.img`.
2. Replace `/system/media/bootanimation.zip`.
3. Rebuild `system.img`.
4. Flash only the `ANDROID` partition.

The scatter calls `system.img` a `YAFFS_IMG`, so do not immediately assume it is an Android sparse ext4 image. Test it first:

```bash
file system.img
binwalk system.img
```

Depending on the result, it might require:

- `simg2img` and normal ext4 tools.
- YAFFS extraction/rebuilding tools.
- A MediaTek-specific filesystem image utility.

---

# Phase 5: Test whether the engineering ROM already provides root

Before attempting any root exploit or boot-image patch, test the engineering firmware.

After booting it:

```bash
adb devices
adb shell getprop ro.build.type
adb shell getprop ro.debuggable
adb shell getprop ro.secure
adb root
adb shell id
```

Best possible result:

```text
uid=0(root)
```

Also test:

```bash
adb shell su -c id
adb shell getenforce
```

Engineering Android builds often have more permissive ADB settings, although this must be confirmed specifically on the Y2.

If `adb root` works, you effectively have the access required for:

- Pulling every system APK.
- Modifying boot animations.
- Replacing launcher applications.
- Capturing logs.
- Inspecting devices and input events.
- Testing custom services.

You could then build a clean development ROM from the retail firmware rather than using the ATA build daily.

---

# Phase 6: Port the existing Y1 root method to the Y2

The strongest existing template is the Koensayr Y1 firmware patcher.

For the Y1, it:

- Extracts `system.img`.
- Enables ADB through `build.prop`.
- Installs a minimal setuid `su` binary at `/system/xbin/su`.
- Sets its permissions to `06755`.
- Rebuilds the image.
- Flashes it with MTKClient.

For the Y2, I would fork that architecture rather than manually modifying files every time.

## Y2 root patch process

1. Extract the retail Y2 `system.img`.
2. Record its SHA-256 hash.
3. Append or modify appropriate ADB properties in `build.prop`.
4. Compile a new ARM root helper for the Y2 rather than blindly copying the Y1 binary.
5. Install it as:

```text
/system/xbin/su
```

6. Set:

```text
owner: root
group: root
mode: 06755
```

7. Check whether SELinux is enforcing.
8. Rebuild the image deterministically.
9. Flash only `ANDROID`.
10. Test:

```bash
adb shell /system/xbin/su -c id
```

Android 4.4 introduced more meaningful SELinux enforcement than the Y1’s Android 4.2.2 base, so the exact Y1 patch may need additional policy or boot-ramdisk changes.

I would not make modern Magisk your primary plan. MTKClient’s own Magisk workflow is specifically described as tested on Android 9–12, while the Y2 engineering release identifies Android 4.4.

For this device, an ADB-focused developer root is simpler and more controllable than installing a legacy consumer rooting package.

---

# Phase 7: Extract and reconstruct the software

Root gives you binaries, not the manufacturer’s original project.

Start by pulling:

```bash
adb pull /system/app y2-dump/system-app
adb pull /system/priv-app y2-dump/system-priv-app
adb pull /system/framework y2-dump/framework
adb pull /system/bin y2-dump/system-bin
adb pull /system/lib y2-dump/system-lib
adb pull /system/etc y2-dump/system-etc
```

Android 4.4 builds may use APK plus `.odex` pairs. Preserve both.

Use:

- **Apktool:** layouts, images, XML resources and smali.
- **JADX:** approximate Java reconstruction.
- **Baksmali/smali:** odex and Dalvik bytecode.
- **Ghidra:** `lk.bin`, native executables and `.so` libraries.
- **Binwalk:** identifying embedded data.
- **ADB logcat:** understanding application flow.
- **getevent:** mapping click wheel and buttons.

Useful commands:

```bash
adb shell pm list packages -f
adb shell getevent -lt
adb logcat
adb shell dumpsys activity
adb shell dumpsys media.audio_flinger
```

Search extracted files for branding:

```bash
grep -Rni "innioasis" extracted-system/
grep -Rni "bootanimation" extracted-system/
grep -Rni "launcher" extracted-system/
```

The Innioasis splash may simply be a drawable inside a system APK.

---

# Suggested project layout

```text
innioasis-y2-dev/
├── backups/
│   ├── retail-original/
│   └── hashes/
├── firmware/
│   ├── engineering-ata/
│   ├── extracted-system/
│   └── extracted-boot/
├── patches/
│   ├── logo/
│   ├── bootanimation/
│   ├── adb/
│   ├── root/
│   └── launcher/
├── tools/
│   ├── mtkclient/
│   ├── mtkimg/
│   ├── apktool/
│   └── jadx/
├── scripts/
│   ├── unpack-system.sh
│   ├── build-system.sh
│   ├── patch-logo.sh
│   └── verify-images.py
└── docs/
    ├── partition-map.md
    ├── recovery-procedure.md
    └── test-results.md
```

Every generated firmware should record:

- Input firmware hash.
- Patch list.
- Output hash.
- Files modified.
- Flash result.
- Boot result.
- Rollback result.

---

# Recommended milestone order

| Milestone | Risk |
|---|---:|
| Make and verify full retail backup | Very low |
| Unpack and repack `logo.bin` unchanged | Low |
| Flash a modified static logo | Moderate |
| Replace `bootanimation.zip` | Moderate |
| Enable ADB in a patched system image | Moderate |
| Add ADB-only root | Moderate–high |
| Modify launcher/music APKs | Moderate–high |
| Modify `lk.bin` | High |
| Modify or flash an unverified preloader | Extreme |

## My recommended end goal

Do not immediately attempt a completely new AOSP ROM. Build a **Y2 Stock+ development firmware**:

- Stock kernel.
- Stock hardware libraries.
- Stock DAC and Bluetooth stack.
- Stock button and wheel drivers.
- Custom `logo.bin`.
- Custom boot animation.
- ADB enabled.
- ADB-only root.
- Debloated applications.
- Modified launcher or music application.
- Automated restore package.

That path preserves the difficult proprietary hardware support while giving you almost complete control over how the Y2 looks and behaves.

The very first real experiment should be:

> Full backup → extract `logo.bin` → change one image → flash only `LOGO` → prove stock rollback.

---

## User

I want root access to launch Rockbox on the y2. But I just access deep enough to ultimately change the boot logos and animations.
I have a clean restore path, I have stock firmware and flasher from innioasis support.

---

## Assistant

Understood. Your target is **not really “root the Y2 and leave it rooted.”** It is:

> Run the Android-hosted Rockbox build as the main interface, while retaining enough development access to change key mappings, system files, the boot animation and the static startup logo.

That is much more achievable than creating a native Rockbox firmware.

## The correct depth of access

| Goal | Access actually required |
|---|---|
| Test whether Rockbox launches | Normal ADB installation |
| Test audio, SD storage and screen | Normal ADB |
| Capture wheel/button input | Normal ADB shell |
| Change physical key mappings | Root ADB or offline `system.img` patch |
| Make Rockbox the main launcher | System-app installation or modified `system.img` |
| Change Android boot animation | Root ADB or modified `system.img` |
| Change first static boot logo | Modify and flash `logo.bin`; Android root unnecessary |
| Boot Rockbox without Android | A complete native hardware port; root does not accomplish this |

The existing Innioasis Rockbox implementation is an **Android-hosted Rockbox application**, not a replacement kernel. Its installation process places `org.rockbox.apk` in `/system/app`, installs `librockbox.so`, modifies Android key-layout files and then selects Rockbox as the launcher.

That is the model to copy for the Y2.

# Important warning about the current “rockbox-y2” repository

A repository named `ryan-specter/rockbox-y2` now exists, but the material I could verify is still explicitly Y1-oriented:

- Its default branch is named `y1`.
- Its README calls it the “Rockbox Android Fork for Innioasis Y1.”
- Its full-ROM instructions flash Y1 images and reference the **MT6572** scatter file, whereas the Y2 is **MT6582**.

So:

**Do not flash a ROM package from that repository onto the Y2.**

The Rockbox Android source and APK are useful starting points, but the firmware images, keymaps and partition files must be rebuilt against your Y2 stock firmware.

# Recommended build path

## Stage 1 — Establish basic ADB

Boot the completely stock Y2 and connect it to Windows.

Run:

```powershell
adb devices
```

If it appears, collect the baseline:

```powershell
adb shell id
adb shell getprop ro.build.version.release
adb shell getprop ro.build.type
adb shell getprop ro.product.cpu.abi
adb shell getprop ro.secure
adb shell getprop ro.debuggable
adb shell getprop persist.sys.usb.config
adb shell getenforce
adb shell cat /proc/cpuinfo
adb shell df
adb shell mount
```

Then test:

```powershell
adb root
adb shell id
adb remount
```

There are three possible outcomes.

### Outcome A: `adb root` works

This is the best case. You already have all the development access you need.

You do not need SuperSU, Magisk or a permanent root-management application.

### Outcome B: ADB works, but only as `shell`

This is still sufficient to test Rockbox. Later, patch `boot.img` to enable root ADB or modify `system.img` offline.

### Outcome C: No ADB device appears

Enable ADB by modifying the stock firmware offline. The likely targets are:

- `boot.img` ramdisk:
  - `default.prop`
  - `init.rc`
  - USB configuration scripts
- `system.img`:
  - `build.prop`
  - USB configuration properties

Do not immediately insert random root binaries. First compare the Y2 stock `boot.img` with the available Y2 engineering/ATA `boot.img`, especially:

```text
default.prop
init.rc
init.*.usb.rc
sbin/adbd
```

The engineering image can reveal how Innioasis enabled development access without requiring you to run an old one-click root exploit.

## Stage 2 — Test Rockbox as a normal app

Before changing any system partition, determine whether the existing Rockbox Android APK can run on the Y2.

Prepare:

- Rockbox APK.
- Matching `.rockbox` resource folder.
- Any matching native libraries from the same build.
- A small test library of FLAC and MP3 files.

Install only the APK:

```powershell
adb install -r rockbox.apk
```

Launch it:

```powershell
adb shell monkey -p org.rockbox -c android.intent.category.LAUNCHER 1
```

Copy the Rockbox resource directory:

```powershell
adb push .rockbox /sdcard/.rockbox
```

Depending on the Y2’s mount layout, the usable storage may instead appear as:

```text
/storage/sdcard0
/storage/sdcard1
/mnt/sdcard
/mnt/ext_sd
```

List it with:

```powershell
adb shell ls -la /storage
adb shell ls -la /mnt
adb shell mount
```

### Validate these items first

1. Rockbox renders at the correct resolution.
2. Audio plays through the Y2 headphone output.
3. Volume control affects the Android audio stream correctly.
4. Rockbox sees internal storage.
5. Rockbox sees the removable microSD card.
6. Playback continues when the display turns off.
7. Suspend and resume work.
8. The device does not keep both the stock player and Rockbox playing simultaneously.

Root is not needed for this proof-of-concept.

## Stage 3 — Map every Y2 control

The Y1 keymap will probably not match the Y2 exactly because the Y2 has separate volume controls, a power button and potentially different Linux input device assignments.

Run:

```powershell
adb shell getevent -lp
```

Then:

```powershell
adb shell getevent -lt
```

Press each input individually and record:

- Wheel clockwise.
- Wheel anticlockwise.
- Centre click.
- Back/menu.
- Play/pause.
- Previous.
- Next.
- Volume up.
- Volume down.
- Power short press.
- Power long press.
- Any hold or lock switch behaviour.

Also inspect the Android key-layout files:

```powershell
adb shell ls -la /system/usr/keylayout
adb shell cat /system/usr/keylayout/Generic.kl
```

There may be a more specific file such as:

```text
mtk-kpd.kl
gpio-keys.kl
ACCDET.kl
Vendor_xxxx_Product_xxxx.kl
```

Modify the device-specific file where possible instead of globally changing `Generic.kl`.

The Y1 installation modifies `Generic.kl` specifically to make Android system menus and Rockbox navigable.

For the Y2, create a separate file such as:

```text
Rockbox-Y2.kl
```

during development, then merge only the necessary mappings into the correct stock key-layout file.

## Stage 4 — Obtain development root

For your use case, the cleanest root is **USB-only root ADB**.

You do not need every application to call `su`.

### Preferred approach: patched `boot.img`

Unpack the stock Y2 `boot.img` and inspect its ramdisk.

Candidate development properties include:

```properties
ro.secure=0
ro.debuggable=1
persist.service.adb.enable=1
```

However, do not blindly add these and assume they will work. Root ADB also depends on how the included `adbd` binary was compiled. Compare the stock and engineering `adbd` binaries:

```bash
sha256sum stock-adbd engineering-adbd
strings stock-adbd | grep -i root
strings engineering-adbd | grep -i root
```

A sensible development boot image would:

- Enable USB ADB.
- Start `adbd` as root.
- Keep network ADB disabled.
- Leave the stock kernel and hardware drivers untouched.
- Make no changes to the preloader or LK bootloader.

Flash only the `BOOTIMG` partition for this test.

### Fallback: offline system patching

If root ADB proves difficult, it is not a blocker.

You can perform every required permanent modification directly inside `system.img` on your computer:

- Add Rockbox APK.
- Add Rockbox native libraries.
- Modify key layouts.
- Replace boot animation.
- Disable or retain stock launcher.
- Add startup scripts.
- Change system properties.

Then flash the modified `ANDROID` partition.

That means runtime root is convenient, but not essential.

# Stage 5 — Build the Rockbox-enabled stock system

Once the APK works as a normal application, integrate it into a copy of the Y2 stock `system.img`.

## Rockbox system application

The Y1 procedure uses:

```text
/system/app/org.rockbox.apk
/system/lib/librockbox.so
/data/data/org.rockbox/lib/
```

with the APK and library owned by `root:root` and mode `0644`.

For a proper Y2 firmware, use something cleaner:

```text
/system/app/Rockbox.apk
/system/lib/librockbox.so
/system/etc/rockbox/
```

Keep the large `.rockbox` theme, codec and plugin directory on user-accessible storage, rather than consuming the limited system partition.

Example:

```text
/sdcard/.rockbox
```

or:

```text
/storage/sdcard1/.rockbox
```

### Native library compatibility

The Y2 uses an ARM MediaTek processor. Confirm:

```powershell
adb shell getprop ro.product.cpu.abi
```

You will likely need the `armeabi` or `armeabi-v7a` Rockbox build.

Do not mix:

- An APK from one build.
- `librockbox.so` from another build.
- `.rockbox` codecs and plugins from a third build.

Keep all three from the same commit or release.

# Stage 6 — Make Rockbox the main interface

There are two sensible designs.

## Option 1: Rockbox as default Home app

Rockbox starts after Android boots and looks like the entire operating system.

Retain the Innioasis launcher but make Rockbox the default HOME activity.

Benefits:

- Android remains underneath to provide audio, storage and hardware support.
- Rockbox starts automatically.
- Stock firmware can remain available as a fallback.
- You avoid writing direct drivers for the DAC, display, wheel and power management.

The Y1 fork uses this general approach and provides switching between Rockbox and the stock interface.

## Option 2: Minimal launcher chooser

Create a tiny launcher with two items:

```text
Rockbox
Stock Innioasis
```

The launcher could automatically open Rockbox after two seconds unless a button is held.

This is safer during development because you always retain access to the stock interface.

I would use this sequence:

1. Boot.
2. Tiny chooser runs.
3. No input within two seconds → launch Rockbox.
4. Hold Back/Menu → launch stock interface.
5. Hold Play/Pause → Android development/settings menu.

After everything is stable, the chooser screen can be hidden entirely.

# Stage 7 — Change the boot visuals

The Y2 has at least two distinct visual stages.

## First static image: `logo.bin`

This is displayed before Android starts.

The scatter includes a separate `LOGO` partition containing `logo.bin`.

Use `mtkimg`:

```bash
mtkimg unpack -t logo logo.bin
```

Replace the relevant PNG, then:

```bash
mtkimg repack -t logo newlogo.bin
```

`mtkimg` supports unpacking and repacking MediaTek `logo.bin` images while retaining the original image size.

Flash only `LOGO`.

Do not modify `lk.bin` merely to replace the logo.

## Android animation: `bootanimation.zip`

Search the extracted stock filesystem for:

```text
/system/media/bootanimation.zip
```

AOSP boot animations contain:

```text
desc.txt
part0/
part1/
...
```

with sequential PNG frames. The first line of `desc.txt` defines width, height and frame rate.

Example:

```text
320 240 24
c 1 0 part0
p 0 0 part1
```

Build the ZIP without compressing its contents:

```bash
zip -0qry ../bootanimation.zip desc.txt part*
```

### Recommended boot sequence

```text
Custom static logo from logo.bin
            ↓
Short Rockbox animation
            ↓
Rockbox launcher
```

To retain the Innioasis branding while placing something before it:

```text
Your static logo
            ↓
Innioasis logo as first animation frames
            ↓
Rockbox animation
            ↓
Rockbox interface
```

That avoids any need to modify `lk.bin`.

# The first ROM I would build

Call it something like:

```text
Y2-Rockbox-Dev-01
```

Modify only:

### `boot.img`

- Enable ADB.
- Attempt root ADB.
- Retain stock kernel.

### `system.img`

- Install Rockbox APK.
- Install matching native library.
- Add corrected Y2 key mappings.
- Add custom boot animation.
- Retain stock launcher.
- Do not yet remove Innioasis applications.

### `logo.bin`

- Replace the startup image.

Do **not** modify:

- Preloader.
- NVRAM.
- SECCFG.
- LK/UBOOT.
- Recovery.
- Partition table.
- EBR/MBR.
- Radio or audio calibration files.

Flash changes in this order:

1. Patched `boot.img` only.
2. Verify root ADB and normal stock operation.
3. Install Rockbox as a user app.
4. Verify audio, display and storage.
5. Flash modified `system.img`.
6. Verify launcher and controls.
7. Flash modified `logo.bin`.
8. Add final boot animation.
9. Only then consider removing unused stock applications.

## The main conclusion

You should aim for:

> **Stock Y2 Android firmware + development ADB + Rockbox as the default system launcher.**

You should not initially aim for:

> A native Rockbox operating system that boots instead of Android.

The hosted version will still look and behave like a Rockbox player, but Android quietly handles the proprietary Y2 display, DAC, storage, Bluetooth and power-management hardware underneath.

The next practical step is to inspect the official stock firmware package. The stock folder’s filenames, scatter file, `boot.img` and `system.img` format will determine the exact unpack, patch and repack commands without guessing.

---

## User

Create this entire chat into a handoff file to give Codex.

---

# 14. Notes for Codex

- Treat the stock Innioasis support firmware as authoritative.
- Do not rely on Y1 full-ROM images.
- Use the Y1 Rockbox project only as an Android integration reference.
- Preserve a rollback path after every single modified partition.
- Prefer scripts and reproducible patches over manual one-off edits.
- Ask for or inspect the user’s actual firmware files before choosing filesystem tools.
- Never flash preloader automatically.

---

# 15. 2026-07-15 Authoritative Update

The older recommendation above to avoid LK changes was appropriate before a restore path and exact target mapping existed. The project has now advanced materially:

- V33 physically proved root ADB: `uid=0(root)`, full capabilities, SELinux enforcing.
- Live BOOTIMG, LK, eMMC boot0, and eMMC boot1 were captured under `Progress logs/v33-root-adb-online/live-bootchain/`.
- The live stock preloader is present in boot0 at offset `0x800`.
- Preloader `mtk_detect_key` is mapped at file offset `0x5ebc` and reads active-low matrix register `0x10011004`.
- Matrix slot 0 is Volume Down; slot 1 is Volume Up; power is a separate PMIC path.
- The front buttons are an APT32F/SPT511x I2C controller at bus 0 address `0x51`, not extra matrix bits.
- Stock LK's 50 ms special-key loop contains no key read. Its factory/menu constants are zero and its key routine is absent.
- `adb reboot bootloader` proved stock LK FASTBOOT mode and USB identity `VID_0BB4&PID_0C01`.
- V34 is built as a 28-byte in-place LK probe: no code cave, held Volume Down sets `g_boot_mode=99`, no button follows the stock charging/normal path.

Current artifact:

```text
12_build_outputs/y2-v34-lk-voldown-fastboot-probe.zip
SHA-256 68800DA945C3E6B02A8C3BC0B59756CFFD9C2675D047C1360094716EF01E818B
```

Flash only `UBOOT/lk.bin` and `BOOTIMG` with `Download Only`. Never use `Format All` for the probe.

Read `00_project_docs/Y2_V33_ROOT_AND_V34_LK_FINDINGS.md` and `00_project_docs/PROGRESS.md` before continuing.

---

# 16. 2026-07-15 V35 Complete and V36 Ready

The V34 section above is superseded by completed V35 physical results and the new V36 payload build.

V35 physically proved every MTK two-bit keypad state:

```text
No key      -> stock Android
Volume Down -> FASTBOOT mode
Volume Up   -> stock recovery
Both        -> FASTBOOT mode
```

V36 remaps those proven states at LK level:

```text
No key      -> stock Y2 UI
Volume Down -> RECOVERY_BOOT -> alternate Android image -> Rockbox
Volume Up   -> FACTORY_BOOT -> full factory_init Android path -> Boot Settings
Both        -> stock fastboot safety route
```

Artifact:

```text
12_build_outputs/y2-v36-firmware-routes.zip
SHA-256 FFEE50A1EC7EE34987C890D4CFAF25CDD63C9A571C9F4BF4724FDE516D157E5D
```

V36 changes `lk.bin`, `boot.img`, `recovery.img`, and `system.img`. It leaves preloader, partition tables, secro, logo, cache, and userdata stock. The 48-byte LK patch is in place at `0x1672..0x16a1` and uses no code cave.

The legacy Android boot selector is disabled. Android receives a fixed route only after LK has selected the boot image/init file. No Android activity reads held power-on keys.

Run the four V36 physical tests separately and read `00_project_docs/Y2_V36_FIRMWARE_ROUTE_BUILD_AND_TEST.md` first. V36 is fixed-map only: saved Boot Settings mappings are not yet read by LK, and front-wheel buttons still require an APT32F I2C implementation.
- Never use “Format All + Download” as a default workflow.
