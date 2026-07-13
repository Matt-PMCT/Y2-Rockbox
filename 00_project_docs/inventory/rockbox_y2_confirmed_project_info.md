# Rockbox Y2 Project — Confirmed Info

**Date:** 2026-07-11
**Device:** Innioasis Y2
**System/Firmware Version:** 3.1.7
**Project Goal:** Investigate a safe path toward Rockbox support on the Innioasis Y2, while preserving the stock firmware and avoiding any write/flash/erase operations until a full recovery path exists.

---

## 1. Safety Position

At this stage, **nothing has been written to the Y2**.

All successful tests so far have been connection/discovery attempts only. No flashing, erasing, formatting, unlocking, or firmware modification has been performed.

Commands to continue avoiding unless a full recovery/dump path is confirmed:

```text
write
flash
erase
format
reset
crash
payload
stage
unlock
seccfg
w
wf
wl
wo
e
es
ess
```

Safe/read-only discovery commands used so far:

```powershell
python mtk.py --help
python mtk.py gettargetconfig --serialport DETECT
python mtk.py printgpt --serialport DETECT
```

`printgpt` has not yet completed because DRAM initialisation fails before the GPT/partition table can be read.

---

## 2. Normal USB Mode

When the Y2 is powered on and connected normally, it presents itself as USB mass storage.

Confirmed normal-mode USB behaviour:

```text
Normal USB mode: Linux File-CD Gadget / mass storage
Internal storage visible as removable storage
MicroSD/TF card visible as removable storage
```

Known normal-mode USB identifiers observed:

```text
VID: 0BB4
PID: 0001
USB ID: USB\VID_0BB4&PID_0001
Device name: Linux File-CD Gadget USB Device
```

ADB was tested previously and did not show the Y2 as an ADB device.

---

## 3. MediaTek Preloader Mode

When the Y2 is powered off and connected normally, Windows can briefly see a MediaTek preloader device.

Confirmed preloader-mode details:

```text
Preloader mode VID: 0E8D
Preloader mode PID: 2000
USB ID: USB\VID_0E8D&PID_2000
Device name: MediaTek PreLoader USB VCOM (Android)
Observed COM port: COM7
```

Normal powered-off preloader mode is detectable, but MTKClient does not complete the handshake in this mode.

Typical failure in normal preloader mode:

```text
Detected 0xe8d:0x2000 device at: COM7
Handshake failed, retrying...
```

---

## 4. Working BROM Mode

The successful connection method is **not** normal powered-off mode. The working method is BROM mode using both volume buttons.

Confirmed working BROM entry method:

```text
1. Unplug Y2
2. Hold power for about 15 seconds to make sure it is off
3. Wait about 5 seconds
4. Run the MTKClient command first
5. Hold Volume Up + Volume Down together
6. Plug USB in while still holding both buttons
7. Keep holding until MTKClient detects the device / handshake succeeds
8. Release buttons
```

Confirmed BROM-mode details:

```text
BROM mode VID: 0E8D
BROM mode PID: 0003
Detected as: 0xe8d:0x3
Observed COM port: COM8
Working button combo: Volume Up + Volume Down while plugging in USB
```

A successful BROM connection produced:

```text
Port - Device detected :)
Port - Handshake successful.
Preloader - BROM mode detected.
```

---

## 5. Confirmed Chipset / Target Info

MTKClient successfully identified the Y2 as an MT6582-family device.

Confirmed target info:

```text
CPU: MT6582 / MT6574 / MT8382 family
HW code: 0x6582
HW subcode: 0x8a00
HW Ver: 0xca01
SW Ver: 0x1
Watchdog: 0x10007000
UART: 0x11002000
BROM payload addr: 0x100a00
DA payload addr: 0x201000
Var1: 0xa
ME_ID: 54A4AC63E3DA01065B4757637356A2EE
```

---

## 6. Confirmed Security Flags

The Y2 appears to be unprotected from MTKClient's point of view.

Confirmed security status:

```text
SBC enabled: False
SLA enabled: False
DAA enabled: False
SWJTAG enabled: False
Root cert required: False
Mem read auth: False
Mem write auth: False
Cmd 0xC8 blocked: False
```

MTKClient output also reported:

```text
DaHandler - Device is unprotected.
DaHandler - Device is in BROM-Mode. Bypassing security.
DaHandler - Unprotected device, we assume we can patch directly !
```

This is useful for future recovery/dump work, but it does **not** mean it is safe to flash or write yet.

---

## 7. MTKClient / Windows Setup Status

Confirmed working setup:

```text
Operating system: Windows
Python installed: Yes
Git installed: Yes
MTKClient cloned to: C:\Users\<user>\mtkclient
UsbDk installed: Yes
MediaTek VCOM driver installed: Yes
Memory Integrity was disabled to allow old MediaTek USB serial driver loading
```

Useful working folder:

```powershell
cd C:\Users\<user>\mtkclient
```

The PowerShell prompt should show:

```powershell
PS C:\Users\<user>\mtkclient>
```

not:

```powershell
PS C:\WINDOWS\system32>
```

---

## 8. Commands That Reached BROM Successfully

The command that successfully connected to the Y2 in BROM mode:

```powershell
cd C:\Users\<user>\mtkclient
python mtk.py gettargetconfig --serialport DETECT
```

Then use the confirmed button combo:

```text
Hold Volume Up + Volume Down while plugging in USB.
```

The command that progressed further toward reading GPT:

```powershell
cd C:\Users\<user>\mtkclient
python mtk.py printgpt --serialport DETECT
```

This reached BROM, uploaded DA stage 1, and detected eMMC, but stopped at DRAM initialisation.

---

## 9. Current Blocker

The current blocker is **DRAM initialisation**.

`printgpt` reaches this point:

```text
DALegacy - Got loader sync !
DALegacy - Reading nand info
DALegacy - Reading emmc info
DALegacy - ACK: 040287
DALegacy - Setting stage 2 config ...
DALegacy - DRAM config needed for : 150100464e58324d42063522e0f5444d
DALegacy - Reading dram nand info ...
DALegacy - Sending dram info ... EMI-Version 0x15
DALegacy - RAM-Length: 0x0
```

This means MTKClient can reach the device and start the DA process, but it cannot initialise RAM far enough to read the GPT/partition table.

MTKClient detected and tried this bundled preloader:

```text
C:\Users\<user>\mtkclient\mtkclient\Loader\Preloader\preloader_a155_d.bin
```

Explicitly providing that preloader did not solve the DRAM issue:

```powershell
python mtk.py printgpt --serialport DETECT --preloader C:\Users\<user>\mtkclient\mtkclient\Loader\Preloader\preloader_a155_d.bin
```

Trying stock mode with that preloader also produced the same DRAM failure:

```powershell
python mtk.py printgpt --serialport DETECT --stock --preloader C:\Users\<user>\mtkclient\mtkclient\Loader\Preloader\preloader_a155_d.bin
```

Conclusion:

```text
MTKClient can access BROM and the device is unprotected, but the bundled/detected preloader is not enough to initialise the Y2's DRAM.
```

---

## 10. What Is Needed Next

The next important target is the **actual Innioasis Y2 firmware/recovery package**, especially:

```text
Official Y2 firmware package for system version 3.1.7
Correct Y2 preloader file
MT6582 scatter file
Download Agent / DA file, if provided
Official SP Flash Tool instructions
Official Windows recovery driver package
```

The correct Y2 preloader/firmware package may contain the DRAM configuration needed to make `printgpt` and later read-only dumping work.

---

## 11. Support Email Draft

Suggested message to Innioasis support:

```text
Hi Innioasis Support,

I have an Innioasis Y2 running system version 3.1.7.

I’m trying to prepare a recovery backup in case of a failed firmware update, and I’d like to request the official recovery firmware package for this exact model.

Could you please provide:

- The official Y2 firmware/recovery package for system version 3.1.7
- The MTK scatter file, if available
- The preloader file
- The Download Agent / DA file, if required
- The official Windows recovery/flashing instructions
- Any required MediaTek USB drivers

The device appears to use a MediaTek MT6582-family chipset.

Thank you,
Bryce
```

---

## 12. Current Project Status Summary

```text
Device: Innioasis Y2
Firmware/System version: 3.1.7
Normal USB: Mass storage / Linux File-CD Gadget
Normal USB VID/PID: 0BB4:0001
Preloader VID/PID: 0E8D:2000
BROM VID/PID: 0E8D:0003
Working BROM combo: Volume Up + Volume Down while plugging in USB
Normal preloader COM: COM7
BROM COM: COM8
Chipset: MT6582-family
HW code: 0x6582
Security: Unprotected / no SLA / no DAA / no SBC
DA stage 1: Uploads successfully
Storage: eMMC info begins reading
Current blocker: DRAM init fails with RAM-Length: 0x0
Next target: Obtain actual Y2 firmware/preloader/recovery package
```

---

## 13. Practical Next Step

Pause further MTKClient dumping attempts until the official Y2 firmware/preloader is available.

The safest next project actions are:

```text
1. Contact Innioasis support for the official Y2 3.1.7 recovery firmware package.
2. Keep all current logs/screenshots.
3. Do not flash or write anything to the Y2.
4. Once the real preloader/scatter package is available, retry printgpt using the correct Y2 preloader.
5. Only after GPT succeeds, plan a full read-only backup.
```
