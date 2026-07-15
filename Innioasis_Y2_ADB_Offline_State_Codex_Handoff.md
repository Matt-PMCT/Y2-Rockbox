# Innioasis Y2 ADB Offline-State Handoff

**Prepared for:** Codex
**User:** Bryce
**Device:** Innioasis Y2
**Date:** 15 July 2026
**Primary objective:** Move the Y2 from `adb offline` to a working ADB shell.

---

# 1. Current State

Windows exposes the Y2 as a composite USB device:

```text
VID_0BB4
PID_0C03
```

Interfaces observed:

```text
MI_00 = mass storage
MI_01 = Y2 ADB interface
```

ADB detects the device, but its state remains:

```text
offline
```

As a result, these commands do not work:

```powershell
adb shell
adb shell getprop
adb shell id
```

This is significant progress.

The problem is no longer:

```text
ADB USB function missing
```

The problem is now:

```text
The host ADB server and the Y2 adbd daemon are not completing the handshake.
```

---

# 2. Revised Diagnosis

The USB side is functioning well enough for Windows and ADB to see the device.

Confirmed:

- the Y2 exposes a composite USB gadget
- mass storage is active on `MI_00`
- an ADB interface is active on `MI_01`
- the Windows host can enumerate the ADB interface
- the ADB server sees a transport
- the transport never progresses to a usable `device` state

Most likely causes, in order:

1. Wrong or partially compatible Windows driver bound to `MI_01`
2. Multiple competing ADB server versions
3. ADB host RSA key problem
4. Y2 secure-ADB confirmation UI is missing or suppressed
5. The old Android 4.4 `adbd` is incompatible with the current ADB host
6. `adbd` starts but crashes, hangs or repeatedly resets
7. The device exposes the USB endpoint but the daemon is unhealthy
8. Device-side ADB authentication storage is invalid or inaccessible
9. Innioasis left `ro.adb.secure=1` while removing the normal authorisation interface

---

# 3. Important New Conclusion

Do not keep modifying:

```properties
persist.sys.usb.config
```

or trying to add:

```text
mass_storage,adb
```

The device already exposes both interfaces.

The next firmware patch, if needed, should focus on:

```properties
ro.adb.secure
ro.secure
ro.debuggable
```

and the actual `adbd` binary and service configuration.

---

# 4. Step 1 — Confirm Windows Driver Binding

In Device Manager, inspect:

```text
USB\VID_0BB4&PID_0C03&MI_01
```

The ADB interface should appear as one of:

```text
Android Composite ADB Interface
Android ADB Interface
```

Under Driver Details, confirm it ultimately uses:

```text
winusb.sys
```

Do not change the `MI_00` driver. It is correctly serving mass storage.

If `MI_01` is using an HTC sync, MTP, serial or other vendor driver:

```text
Update driver
→ Browse my computer for drivers
→ Let me pick from a list
→ Android Device
→ Android Composite ADB Interface
```

Record before and after:

```text
Device name
Provider
Driver version
Driver date
Driver files
Hardware IDs
```

---

# 5. Step 2 — Eliminate Competing ADB Installations

In PowerShell:

```powershell
where.exe adb
```

Potential duplicate sources include:

- Android Studio
- old Platform Tools
- emulator software
- phone management utilities
- flashing packages
- third-party Android tools

Use one clean Platform Tools folder.

From that folder:

```powershell
.\adb.exe version
.\adb.exe server-status
```

Then stop every ADB process:

```powershell
.\adb.exe kill-server

Get-Process adb -ErrorAction SilentlyContinue |
    Stop-Process -Force
```

Restart:

```powershell
.\adb.exe start-server
.\adb.exe devices -l
```

---

# 6. Step 3 — Force a Transport Reconnect

Run:

```powershell
.\adb.exe reconnect offline
.\adb.exe devices -l
```

Then:

```powershell
.\adb.exe reconnect
.\adb.exe devices -l
```

Recommended connection order:

1. Disconnect the Y2
2. Fully power it down
3. Start the ADB server on Windows
4. Boot the Y2 completely
5. Keep the screen awake
6. Connect USB
7. Wait 15–20 seconds
8. Run:

```powershell
.\adb.exe devices -l
```

---

# 7. Step 4 — Reset Host RSA Keys

Stop the server:

```powershell
.\adb.exe kill-server
```

Delete the host ADB keys:

```powershell
Remove-Item "$env:USERPROFILE\.android\adbkey" `
    -Force -ErrorAction SilentlyContinue

Remove-Item "$env:USERPROFILE\.android\adbkey.pub" `
    -Force -ErrorAction SilentlyContinue
```

Restart:

```powershell
.\adb.exe start-server
.\adb.exe reconnect offline
.\adb.exe devices -l
```

Watch the Y2 display for:

```text
Allow USB debugging?
```

Potential issue:

The Y2 may have secure ADB enabled but the Innioasis interface may not expose the Android RSA approval dialog.

That can leave the device stuck before it reaches:

```text
unauthorized
```

or:

```text
device
```

---

# 8. Step 5 — Capture a Full ADB Trace

In PowerShell:

```powershell
$env:ADB_TRACE = "all"

.\adb.exe kill-server
.\adb.exe start-server
.\adb.exe reconnect offline

Start-Sleep -Seconds 10

.\adb.exe devices -l
.\adb.exe server-status
```

A narrower trace can be used later:

```powershell
$env:ADB_TRACE = "usb,transport,auth,packets"
```

Save:

```text
ADB host log
adb version
adb server-status
adb devices -l output
Device Manager driver details
```

Suggested folder:

```text
logs/adb-offline/
```

---

# 9. How to Interpret the Trace

## Repeated authentication traffic

Likely causes:

- device rejects host key
- RSA dialog is not shown
- secure ADB is enabled but user approval is impossible
- `/data/misc/adb/adb_keys` is unreadable or invalid

## Repeated USB reset/read failures

Likely causes:

- `adbd` crashes
- USB gadget resets the interface
- Windows driver/filter conflict
- daemon repeatedly restarts

## Host sends `CNXN` but receives no valid response

Likely causes:

- daemon is hung
- daemon is incompatible
- endpoint exists without a healthy `adbd`
- old vendor daemon does not understand the current host correctly

## Device briefly appears and disappears

Likely causes:

- `adbd` crash loop
- USB gadget reconfiguration
- init script stopping/restarting the service

---

# 10. Step 6 — Test on macOS

Use the same Y2 and an official Platform Tools folder.

```bash
cd ~/Downloads/platform-tools

./adb kill-server
./adb start-server
./adb reconnect offline
./adb devices -l
```

Interpretation:

| Result | Meaning |
|---|---|
| `device` | Windows driver/filter problem |
| `unauthorized` | RSA/authentication issue |
| `offline` | Strongly indicates device-side `adbd` or firmware issue |
| no device | Windows may be exposing the interface through a special driver configuration |

This test removes Windows OEM-driver behaviour from the diagnosis.

---

# 11. Step 7 — Test One Older ADB Host

The Y2 is based on Android 4.4 and may use an old customised MediaTek `adbd`.

Test one older official Platform Tools package in a separate folder.

Do not replace the current Platform Tools installation.

Example:

```powershell
cd C:\adb-old-test

.\adb.exe kill-server

Get-Process adb -ErrorAction SilentlyContinue |
    Stop-Process -Force

.\adb.exe start-server
.\adb.exe devices -l
```

Possible result:

```text
older adb → device
current adb → offline
```

If that occurs, the Y2 daemon has a host-version compatibility problem.

Use the older ADB temporarily to collect device data, then plan a daemon replacement later.

---

# 12. Revised Boot Image Patch Strategy

Because the USB composite interface is already correct, the next development image should not focus on USB function selection.

Inspect the stock `boot.img` ramdisk for:

```text
default.prop
init.rc
init.usb.rc
init.*.usb.rc
sbin/adbd
```

Search:

```bash
grep -RniE 'ro\.adb\.secure|ro\.secure|ro\.debuggable|adbd|adb_keys|service\.adb' unpacked-boot/
```

Also search:

```bash
grep -RniE '/data/misc/adb|adb_keys|start adbd|stop adbd|service adbd' unpacked-boot/
```

---

# 13. Recommended First Firmware Test Image

Create:

```text
Y2-stock-adb-noauth-shell-boot.img
```

Target properties:

```properties
ro.adb.secure=0
ro.secure=1
ro.debuggable=1
```

Purpose:

- disable RSA authentication
- keep the daemon non-root
- avoid adding general root access
- determine whether secure ADB authentication is the blocker

Expected successful result:

```powershell
adb devices -l
```

shows:

```text
SERIAL    device
```

and:

```powershell
adb shell id
```

returns something similar to:

```text
uid=2000(shell)
```

Do not set:

```properties
ro.secure=0
```

in this first image.

---

# 14. Verify the adbd Service

Locate the service definition:

```text
service adbd /sbin/adbd
```

Inspect:

- whether it is marked `disabled`
- whether it uses `oneshot`
- whether another trigger stops it
- whether it is started only by a property
- whether it expects missing directories
- whether its user/group settings are invalid
- whether SELinux or file contexts may block it
- whether it depends on `/data/misc/adb`

Check `adbd` file metadata:

```bash
ls -l unpacked-boot/ramdisk/sbin/adbd
file unpacked-boot/ramdisk/sbin/adbd
readelf -h unpacked-boot/ramdisk/sbin/adbd
```

It should remain executable after repacking.

---

# 15. Compare Stock and Engineering adbd

If the authentication-disabled image still shows `offline`, compare the stock and Y2 engineering/ATA boot images.

Unpack both.

Compare:

```bash
sha256sum stock-ramdisk/sbin/adbd engineering-ramdisk/sbin/adbd

file stock-ramdisk/sbin/adbd engineering-ramdisk/sbin/adbd

ls -l stock-ramdisk/sbin/adbd engineering-ramdisk/sbin/adbd
```

Inspect dynamic dependencies:

```bash
readelf -d stock-ramdisk/sbin/adbd
readelf -d engineering-ramdisk/sbin/adbd
```

Compare init configuration:

```bash
diff -u stock-ramdisk/default.prop engineering-ramdisk/default.prop

diff -u stock-ramdisk/init.rc engineering-ramdisk/init.rc
```

Also compare all ADB-related lines:

```bash
grep -RniE 'ro\.adb\.secure|ro\.secure|ro\.debuggable|adbd|adb_keys' stock-ramdisk/ engineering-ramdisk/
```

---

# 16. Controlled adbd Transplant

If all of the following are true:

- engineering image is for the same Y2 hardware
- architecture matches
- Android version is compatible
- dependencies match
- service configuration is understood
- engineering `adbd` is known to function

then create a second controlled test:

```text
Stock kernel
Stock ramdisk
Engineering adbd
Minimal required ADB property changes
```

Do not transplant:

- full engineering kernel
- full engineering ramdisk
- preloader
- LK/UBOOT
- unrelated init scripts

Only replace what is required to make ADB function.

---

# 17. Flashing Constraints

Flash only:

```text
BOOTIMG
```

Use:

```text
Download Only
```

in SP Flash Tool.

Do not use:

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

Keep the original stock `boot.img` ready for immediate rollback.

---

# 18. Test Matrix

| Test | Expected outcome | Interpretation |
|---|---|---|
| Current ADB + current driver | offline | baseline |
| Current ADB after reconnect | device/offline | transport reset result |
| Current ADB after RSA reset | unauthorized/device/offline | auth result |
| macOS current ADB | device/unauthorized/offline | separates Windows issue |
| Older ADB host | device/offline | compatibility test |
| `ro.adb.secure=0` image | device/offline | secure-auth test |
| engineering `adbd` transplant | device/offline | daemon compatibility test |

---

# 19. Recommended Order

1. Confirm `MI_01` uses `winusb.sys`
2. Remove duplicate ADB installations
3. Run `adb reconnect offline`
4. Reset host RSA keys
5. Capture `ADB_TRACE=all`
6. Test on macOS
7. Test one older official ADB host
8. Inspect `ro.adb.secure`, `ro.secure`, `ro.debuggable`
9. Build `Y2-stock-adb-noauth-shell-boot.img`
10. Flash only `BOOTIMG`
11. Test for `uid=2000(shell)`
12. If still offline, compare engineering `adbd`
13. Build a minimal engineering-`adbd` transplant image
14. Retest
15. Restore stock `boot.img` after each failed branch

---

# 20. Definition of Done

This phase is complete when:

- Windows or macOS reports:

```text
device
```

instead of:

```text
offline
```

- this command works:

```powershell
adb shell id
```

- the result is at least:

```text
uid=2000(shell)
```

- stock interface still boots
- storage still works
- the modified `boot.img` can be reverted cleanly
- no other partition has been changed

---

# 21. Next Phase After ADB Works

Once the shell is usable:

```text
Collect getprop
Collect mounts
Collect input devices
Install Rockbox APK
Test audio and microSD
Map buttons and wheel
Decide whether root ADB is still required
Integrate Rockbox into system.img
Replace bootanimation.zip
Replace logo.bin
```

---

# 22. Latest Conversation Context

## User finding

```text
Windows exposed composite USB VID_0BB4&PID_0C03.
MI_00 was mass storage.
MI_01 appeared as the Y2 ADB interface.
ADB stayed offline, so adb shell and getprop could not run.
```

## Current conclusion

The USB configuration is already exposing ADB.

The most likely remaining fault is:

```text
secure ADB authentication
old/incompatible adbd
adbd crash/hang
host driver or ADB-server conflict
```

The next firmware experiment should be:

```properties
ro.adb.secure=0
ro.secure=1
ro.debuggable=1
```

with the stock kernel and otherwise minimal changes.

---

# 23. 2026-07-15 Resolution

The offline state was not an RSA-host problem. The Y2 ramdisk defined and started `/sbin/adbd` but did not contain the binary.

- V31 injected the static Y1 reference daemon and produced normal shell ADB.
- V32 proved the daemon unconditionally dropped to uid/gid 2000 despite root properties.
- V33 patched the daemon at file offset `0x1480` with `b.w 0x9502`, skipping only the privilege-drop block.
- V33 physically produced root ADB with full capabilities under enforcing SELinux.

Do not repeat host key resets, old-ADB tests, or property-only builds. The active work has moved to LK held-button routing. See `00_project_docs/Y2_V33_ROOT_AND_V34_LK_FINDINGS.md`.
