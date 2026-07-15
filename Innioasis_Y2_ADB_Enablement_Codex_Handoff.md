# Innioasis Y2 ADB Enablement Handoff

**Prepared for:** Codex
**User:** Bryce
**Device:** Innioasis Y2
**Primary objective:** Enable ADB on the stock Y2 firmware so Rockbox can be tested and later integrated.
**Date:** 15 July 2026

---

# 1. Current Situation

The Innioasis Y2 connects to the computer and exposes its internal storage, but it does not appear in:

```powershell
adb devices -l
```

The likely explanation is that the stock Innioasis firmware exposes only a storage-related USB function such as:

```text
mass_storage
```

or:

```text
mtp
```

and does not expose:

```text
adb
```

This appears more likely to be a firmware configuration issue than a Windows ADB-driver issue.

Bryce already has:

- official stock Y2 firmware supplied by Innioasis support
- the official flashing software
- a tested clean-restore route
- confidence that the device can be returned to stock

The immediate goal is deliberately limited:

> Build and flash an ADB-enabled version of the stock `boot.img`, without adding root, Rockbox, launcher changes or boot customisation yet.

A normal ADB shell with:

```text
uid=2000(shell)
```

is considered a successful first milestone.

---

# 2. Known Device Details

Known Y2 platform information:

```text
SoC: MediaTek MT6582
Android base: Android 4.4 / KitKat-derived
Project: eastaeon82_wet_kk
Storage: eMMC
```

Known partition mapping:

| Partition | Firmware file |
|---|---|
| PRELOADER | `preloader_eastaeon82_wet_kk.bin` |
| UBOOT | `lk.bin` |
| BOOTIMG | `boot.img` |
| RECOVERY | `recovery.img` |
| LOGO | `logo.bin` |
| ANDROID | `system.img` |
| CACHE | `cache.img` |
| USRDATA | `userdata.img` |

Known partition limits:

```text
BOOTIMG: 0x1000000 bytes
LOGO:    0x300000 bytes
ANDROID: 0x33400000 bytes
```

The exact scatter file supplied by Innioasis should remain the source of truth.

---

# 3. Working Diagnosis

The current likely boot/USB flow is:

```text
Y2 boots Android
    ↓
USB configuration selects storage only
    ↓
Windows mounts player storage
    ↓
No ADB USB function is exposed
    ↓
adb devices remains empty
```

Possible underlying causes:

1. `persist.sys.usb.config` is set to `mass_storage` or `mtp`.
2. The USB init script lacks a matching `mass_storage,adb` or `mtp,adb` action.
3. `adbd` exists but its service is disabled.
4. `adbd` is never started.
5. `persist.service.adb.enable` is disabled.
6. `ro.debuggable` is set to `0`.
7. Innioasis removed access to normal Android Developer Options.
8. The stock launcher only exposes a reduced settings interface.
9. ADB exists in an engineering Y2 build but not in the retail build.

---

# 4. One Final No-Flash Test

Before modifying firmware, try opening hidden Android settings.

If APK installation from storage is supported, install a trusted Android activity launcher and attempt to open:

```text
com.android.settings.Settings
com.android.settings.DevelopmentSettings
com.android.settings.DeviceInfoSettings
```

Then try:

```text
Settings
→ About device
→ tap Build number seven times
→ Developer options
→ USB debugging
```

This is a low-risk test only.

If the Innioasis interface blocks APK installation, hides the relevant activities or still exposes storage only, stop troubleshooting the UI and proceed to the offline firmware patch.

---

# 5. Required Workspace

Suggested layout:

```text
Y2-ADB-Development/
├── firmware-stock/
├── firmware-working/
├── unpacked-stock-boot/
├── unpacked-engineering-boot/
├── output/
├── scripts/
├── hashes/
├── logs/
└── notes/
```

Never edit the original Innioasis files in place.

## Hash stock firmware

PowerShell:

```powershell
Get-ChildItem .\firmware-stock -File |
    Get-FileHash -Algorithm SHA256 |
    Export-Csv .\hashes\stock-firmware-sha256.csv -NoTypeInformation
```

Copy the stock firmware into the working directory:

```powershell
Copy-Item .\firmware-stock\* .\firmware-working\ -Recurse
```

---

# 6. Files Codex Should Locate First

Required:

```text
MT6582_Android_scatter*.txt
boot.img
system.img
logo.bin
lk.bin
recovery.img
```

Optional but useful:

```text
Y2 engineering or ATA firmware
engineering boot.img
engineering system.img
```

Codex should validate:

1. The supplied scatter is actually for MT6582.
2. The `BOOTIMG` entry points to the supplied `boot.img`.
3. The maximum BOOTIMG size is `0x1000000`.
4. The firmware package is internally consistent.
5. The Innioasis flasher can select only `BOOTIMG`.

---

# 7. Inspect the Stock Boot Image

Recommended environment:

```text
Windows for flashing
WSL or native Linux for image inspection and repacking
```

Initial inspection:

```bash
file boot.img
binwalk boot.img
sha256sum boot.img
```

Try the MediaTek-aware `mtkimg` utility:

```bash
mtkimg unpack boot.img
```

Expected boot-image contents include:

```text
kernel
ramdisk/
image.cfg
```

Inside the ramdisk, inspect:

```text
default.prop
init.rc
init.usb.rc
init.*.usb.rc
sbin/adbd
```

Search:

```bash
grep -RniE \
'adbd|sys\.usb|usb\.config|mass_storage|mtp|ro\.secure|ro\.debuggable|service\.adb' \
unpacked-stock-boot/
```

Codex should produce a report identifying:

- the `adbd` service definition
- whether the service is disabled
- which property starts/stops it
- which USB function combinations are supported
- whether `mass_storage,adb` exists
- whether `mtp,adb` exists
- whether the stock image forces a storage-only configuration
- the stock values of:
  - `ro.secure`
  - `ro.debuggable`
  - `persist.service.adb.enable`
  - `persist.sys.usb.config`

---

# 8. Inspect the System Image for USB Properties

Before extracting, identify the filesystem:

```bash
file system.img
binwalk system.img
```

Do not assume it is ext4.

The scatter may label it `YAFFS_IMG`, but the real image format must be confirmed from the file.

After extraction, inspect:

```text
/system/build.prop
/system/etc/
/system/bin/
/system/xbin/
```

Search:

```bash
grep -RniE \
'persist\.sys\.usb\.config|ro\.sys\.usb|service\.adb|mass_storage|mtp|adbd' \
extracted-system/
```

The first ADB patch should preferably avoid changing `system.img`, but this inspection is needed to make sure `build.prop` is not overriding the boot ramdisk.

---

# 9. Compare With a Y2 Engineering / ATA Boot Image

If a matching Y2 engineering image is available, unpack it separately:

```bash
mtkimg unpack engineering-boot.img
```

Compare:

```bash
diff -ru \
unpacked-stock-boot/ramdisk \
unpacked-engineering-boot/ramdisk \
> notes/stock-vs-engineering-boot.diff
```

Pay special attention to:

```text
default.prop
init.rc
init.usb.rc
init.*.usb.rc
sbin/adbd
```

Compare `adbd`:

```bash
sha256sum \
unpacked-stock-boot/ramdisk/sbin/adbd \
unpacked-engineering-boot/ramdisk/sbin/adbd

file \
unpacked-stock-boot/ramdisk/sbin/adbd \
unpacked-engineering-boot/ramdisk/sbin/adbd
```

Also inspect relevant strings:

```bash
strings unpacked-stock-boot/ramdisk/sbin/adbd \
    | grep -iE 'root|secure|debug'

strings unpacked-engineering-boot/ramdisk/sbin/adbd \
    | grep -iE 'root|secure|debug'
```

Preferred strategy:

> Port only the proven ADB/USB configuration from the Y2 engineering ramdisk into the Y2 stock ramdisk.

Do not transplant the full engineering kernel or entire ramdisk unless absolutely necessary.

---

# 10. Proposed First Patch

The first patch should enable ordinary ADB only.

Target result:

```text
USB storage still works
ADB appears as a second USB interface
adbd runs as the Android shell user
normal stock interface still boots
```

Possible current stock property:

```properties
persist.sys.usb.config=mass_storage
```

Possible development property:

```properties
persist.sys.usb.config=mass_storage,adb
```

Or, if the Y2 uses MTP:

```properties
persist.sys.usb.config=mtp,adb
```

Possible supporting properties:

```properties
ro.debuggable=1
persist.service.adb.enable=1
```

For the first test, retain:

```properties
ro.secure=1
```

This should avoid adding root during the first experiment.

## Important

Do not simply append `,adb` to a property and assume it will work.

The corresponding `init*.usb.rc` file must contain a matching property trigger and USB gadget setup for the selected combination.

Codex must inspect the actual Y2 init scripts before deciding the exact patch.

---

# 11. Example Init Logic to Look For

The stock firmware may contain triggers similar in concept to:

```text
on property:sys.usb.config=mass_storage
```

and may be missing:

```text
on property:sys.usb.config=mass_storage,adb
```

A valid ADB-capable branch normally needs to:

- configure the storage USB function
- configure the ADB USB function
- enable the USB gadget
- start `adbd`
- update `sys.usb.state`

The exact MediaTek syntax and sysfs paths must be taken from:

- the Y2 stock init scripts
- a matching engineering Y2 init script
- or another confirmed MT6582 Android 4.4 configuration

Avoid copying modern configfs-based Android USB scripts into this older kernel. Android 4.4 MT6582 devices often use legacy Android USB gadget sysfs paths rather than modern configfs.

---

# 12. Repack the ADB-Only Boot Image

After editing the ramdisk:

```bash
mtkimg repack output/Y2-stock-adb-shell-boot.img
```

Validate size:

```bash
stat -c '%n %s bytes' \
firmware-stock/boot.img \
output/Y2-stock-adb-shell-boot.img
```

The patched image must not exceed:

```text
0x1000000 bytes
16777216 bytes
16 MiB
```

Re-unpack the generated image:

```bash
mkdir -p verify-adb-boot
cd verify-adb-boot
mtkimg unpack ../output/Y2-stock-adb-shell-boot.img
```

Confirm:

- all expected files exist
- the patched properties survived
- the USB init edits survived
- permissions remain correct
- `adbd` remains executable
- the repacked image is parseable

Generate a hash:

```bash
sha256sum output/Y2-stock-adb-shell-boot.img \
    > hashes/Y2-stock-adb-shell-boot.sha256
```

---

# 13. Flash Only BOOTIMG

## SP Flash Tool approach

Use:

```text
Download Only
```

Then:

1. Load the official Y2 scatter.
2. Untick every partition.
3. Tick only `BOOTIMG`.
4. Select `Y2-stock-adb-shell-boot.img`.
5. Confirm no other row is selected.
6. Flash.

Never use:

```text
Format All + Download
```

Do not select:

```text
PRELOADER
UBOOT
NVRAM
SECCFG
ANDROID
USRDATA
```

## MTKClient approach

First inspect names:

```powershell
python mtk.py printgpt
```

Then, using the exact returned name:

```powershell
python mtk.py w bootimg Y2-stock-adb-shell-boot.img
python mtk.py reset
```

Do not assume the partition is named `boot`.

The known scatter calls it `BOOTIMG`.

---

# 14. First Boot Test

After flashing:

1. Boot the Y2 normally.
2. Confirm the stock interface loads.
3. Confirm internal storage still mounts.
4. Connect the data cable.
5. Run:

```powershell
adb kill-server
adb start-server
adb devices -l
```

Expected successful result:

```text
SERIAL_NUMBER    device
```

Then:

```powershell
adb shell id
```

Expected first milestone:

```text
uid=2000(shell)
```

That is a successful result.

Do not pursue root immediately.

---

# 15. Immediate Data Collection Once ADB Works

Run:

```powershell
adb shell getprop > logs\y2-properties.txt
adb shell mount > logs\y2-mounts.txt
adb shell df > logs\y2-filesystems.txt
adb shell pm list packages -f > logs\y2-packages.txt
adb shell getevent -lp > logs\y2-input-devices.txt
adb shell ls -la /system/usr/keylayout > logs\y2-keylayout-list.txt
adb shell ls -la /storage > logs\y2-storage-list.txt
adb shell ls -la /mnt > logs\y2-mount-list.txt
```

Also capture:

```powershell
adb shell cat /sys/class/graphics/fb0/virtual_size
adb shell getprop ro.product.cpu.abi
adb shell getprop ro.build.version.release
adb shell getprop ro.build.type
adb shell getenforce
```

These results will determine:

- Rockbox ABI
- display resolution
- storage paths
- SELinux state
- button mapping work
- correct launcher integration path

---

# 16. Rockbox Test After Normal ADB

Only after ordinary ADB works:

```powershell
adb install -r rockbox.apk
adb shell monkey -p org.rockbox -c android.intent.category.LAUNCHER 1
```

Copy the matching Rockbox files:

```powershell
adb push .rockbox /sdcard/.rockbox
```

Validate:

- Rockbox opens
- screen scaling is correct
- audio output works
- headphone output works
- FLAC playback works
- MP3 playback works
- internal storage is visible
- removable microSD is visible
- screen-off playback works
- suspend/resume works
- stock player does not conflict
- physical controls generate events

Normal ADB is enough for this proof-of-concept.

---

# 17. Root Comes Later

After Rockbox successfully runs as an ordinary app, build a separate root-development boot image.

Suggested filename:

```text
Y2-stock-adb-root-boot.img
```

Potential root properties:

```properties
ro.secure=0
ro.debuggable=1
```

However, root ADB also depends on whether `adbd` was built to allow retaining root privileges.

The stock `adbd` may still drop privileges even with `ro.secure=0`.

Possible later options:

1. Use the engineering Y2 `adbd`, if binary compatibility is confirmed.
2. Build a compatible Android 4.4 ARM `adbd`.
3. Use offline `system.img` modification rather than runtime root.
4. Add a minimal development `su` only if needed.

Desired root test:

```powershell
adb root
adb shell id
adb remount
```

Successful result:

```text
uid=0(root)
```

Runtime root is useful, but not essential for:

- integrating Rockbox as a system app
- editing key layouts
- replacing `bootanimation.zip`
- replacing the launcher
- changing `build.prop`
- editing system resources offline

---

# 18. Failure Handling

## Device does not boot

Restore the original stock `boot.img` only.

Do not immediately reflash or format the entire device.

## Device boots, but storage disappears

The USB configuration was changed incorrectly.

Restore the original `boot.img`, then inspect whether the ADB configuration replaced rather than supplemented the storage function.

## Device boots, but ADB remains absent

Check:

- whether the property value actually changed
- whether `init*.usb.rc` includes the matching combination
- whether `adbd` started
- whether Windows sees a new composite USB interface
- whether the stock `system.img` overrides the USB property
- whether the USB gadget uses different MediaTek property names

## Device appears as an unknown composite interface

Inspect Windows Device Manager and install the Android Composite ADB Interface driver for the ADB interface only.

At this stage the firmware patch may be correct even if Windows has not assigned the right driver.

## ADB shows `unauthorized`

The firmware patch worked.

Wake the device and look for the RSA authorisation prompt.

## ADB shows `offline`

Restart both the device and ADB server:

```powershell
adb kill-server
adb start-server
adb reconnect offline
adb devices -l
```

---

# 19. Safety Constraints

Codex must enforce these constraints in scripts and documentation:

- never edit the only stock firmware copy
- never flash preloader by default
- never use Format All + Download
- never modify partition layout
- never overwrite NVRAM
- never overwrite SECCFG
- never modify LK/UBOOT during ADB enablement
- never flash Y1 firmware images to Y2
- never mix an MT6572 scatter with the MT6582 Y2
- never patch root, Rockbox and boot visuals in the same first test
- always hash inputs and outputs
- always verify image size against scatter limits
- always make rollback a single-partition operation

---

# 20. Codex Deliverables

Codex should produce:

```text
scripts/
├── inspect-y2-firmware.ps1
├── inspect-boot.sh
├── unpack-boot.sh
├── compare-boot-ramdisks.sh
├── patch-adb-shell.py
├── repack-boot.sh
├── verify-boot-image.py
├── flash-bootimg-only.ps1
└── restore-stock-bootimg.ps1
```

## Required behaviour

### `inspect-y2-firmware.ps1`

- locate the scatter file
- parse partition names
- identify `BOOTIMG`
- read the BOOTIMG size
- hash all stock files
- fail if platform is not MT6582

### `inspect-boot.sh`

- run `file`
- run `binwalk`
- identify boot-image format
- report ramdisk compression
- report whether `adbd` exists

### `compare-boot-ramdisks.sh`

- compare stock and engineering ramdisks
- isolate:
  - `default.prop`
  - `init*.rc`
  - `adbd`
- output a focused Markdown report

### `patch-adb-shell.py`

- modify a copied ramdisk only
- preserve `ro.secure=1`
- enable `ro.debuggable=1`
- enable the correct storage-plus-ADB USB combination
- edit the matching USB init branch
- log every modification
- create a reversible patch manifest

### `verify-boot-image.py`

- confirm output is within BOOTIMG size
- compare expected ramdisk files
- verify `adbd` mode is executable
- hash the result
- fail closed on any mismatch

### Flash scripts

- require the user to type an explicit confirmation
- flash only BOOTIMG
- print the selected image hash
- never select preloader
- include a stock restore equivalent

---

# 21. Definition of Done

This ADB-enablement phase is complete when:

- the Y2 boots the modified stock firmware
- the stock interface still works
- storage still works
- Windows or macOS sees an ADB interface
- `adb devices -l` reports the Y2
- `adb shell id` returns `uid=2000(shell)` or better
- the patched boot image can be reverted to the original
- the original boot image successfully restores normal behaviour
- no other partition was changed

---

# 22. Next Phase After This Handoff

Once ADB works, continue with:

```text
Test Rockbox APK
    ↓
Map wheel and buttons
    ↓
Confirm audio and storage
    ↓
Create root ADB image if necessary
    ↓
Integrate Rockbox into system.img
    ↓
Set Rockbox as default launcher
    ↓
Replace bootanimation.zip
    ↓
Replace logo.bin
```

Do not proceed to boot animation, logo or launcher integration until the ADB-only image has been successfully flashed and restored at least once.

---

# 23. Relevant Repositories and References

MTKClient:

```text
https://github.com/bkerler/mtkclient
```

MediaTek image utility:

```text
https://github.com/rom1nux/mtkimg
```

Innioasis updater/community tooling:

```text
https://github.com/y1-community/Innioasis-Updater
```

Rockbox Android fork used as integration reference:

```text
https://github.com/ryan-specter/rockbox-y2
```

Android ADB documentation:

```text
https://developer.android.com/tools/adb
```

Android boot animation format, for later work:

```text
https://android.googlesource.com/platform/frameworks/base/+/master/cmds/bootanimation/FORMAT.md
```

---

# 24. Latest Conversation Context

## User

What should I try if I can’t get adb to work or show?

## Assistant conclusion

Determine whether Windows sees the Y2 as:

- storage/MTP
- unknown Android interface
- MediaTek preloader/VCOM
- no USB device

If the Y2 appears as storage but never in ADB on Windows or macOS, the stock firmware likely does not expose the ADB USB function.

## User

It seems innioasis has packaged the software to only show storage. What to try next?

## Assistant conclusion

Move to an offline stock `boot.img` patch.

Recommended sequence:

```text
Copy and hash stock firmware
→ unpack boot.img
→ inspect default.prop and init*.usb.rc
→ compare with matching Y2 engineering boot image
→ enable storage + ADB
→ keep ro.secure=1
→ repack and verify
→ flash only BOOTIMG
→ confirm adb shell
→ restore stock boot image once
```

The first milestone is normal ADB, not root.

---

# 25. Final Instruction to Codex

Start by inspecting the actual Innioasis support firmware in the working directory.

Do not guess the image format or USB init syntax.

Produce a report first, then generate a minimal reversible ADB-only patch against a copied `boot.img`.

---

# 26. 2026-07-15 Completion Update

This ADB phase is complete.

Physical progression:

```text
V29: ADB offline
V30: property-only change still offline
V31: injected missing /sbin/adbd -> uid=2000(shell)
V32: root properties applied, production adbd still dropped to uid 2000
V33: four-byte privilege-drop bypass -> uid=0(root)
```

V33 result:

```text
adb devices -l -> device
adb shell id   -> uid=0(root) gid=0(root)
adb root       -> adbd is already running as root
SELinux        -> Enforcing
```

The active ADB binary is `00_tools/android-sdk/platform-tools/adb.exe`, version `37.0.0-14910828`.

Root logs and live boot-chain captures are under `Progress logs/v33-root-adb-online/`. Continue with `00_project_docs/Y2_V33_ROOT_AND_V34_LK_FINDINGS.md`; do not repeat the earlier ADB property tests.
