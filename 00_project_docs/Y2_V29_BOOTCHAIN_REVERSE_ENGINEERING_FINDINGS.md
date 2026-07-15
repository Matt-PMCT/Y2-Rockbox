# Y2 V29 Boot-Chain Reverse-Engineering Findings

Date: 2026-07-15

## User Goal

The user wants firmware-level Unlaunch-style behavior on the Y2:

```text
preloader or LK -> read held button -> choose Rockbox/stock/settings
```

The user does not want another Android-level approximation. Android may remain the payload used to run Rockbox and stock UI, but the route decision must happen before the stock Android launcher owns the device.

## Current Evidence

### Android Is Too Late

V23 through V25 tried Android-level boot-key capture. Physical results showed held MENU and Centre at power-up were not delivered to the Android activity or `getevent` path. Marker files resolved all tested boots as `detectedButton=no-button`.

Conclusion:

```text
BOOT_COMPLETED, Activity dispatchKeyEvent, and app-level getevent are not the correct layer.
```

### LK Inline Patching Can Execute

V26/V27 patched LK at file offset `0x168e`.

Stock code:

```asm
0x168e: mov r0, r4
0x1690: bl 0x8d94
0x1694: cmp r0, #0x31
0x1696: bls 0x168e
```

V26/V27 replaced the short boot-mode wait loop with an inline 10 second LK delay. Physical testing showed the delay was observable and the device still booted.

Conclusion:

```text
LK offset 0x168e is a proven executable inline hook site.
```

### V28 Failure Pattern

V28 changed the approach:

- branch from `0x168e` to a late zero-filled code cave at `0x399e0`
- execute new Thumb code from that cave
- directly read keypad MMIO at `0x10011004`
- add timing based on raw keypad memory state

Physical result:

```text
Y2 did not power on normally after flashing V28.
```

Likely failure causes:

1. Code cave was not safe/executable at that LK point.
2. Raw keypad MMIO read faulted or stalled.
3. Both.

Rejected pattern:

```text
No more LK code caves.
No more direct raw MMIO reads from LK until stock routines are mapped.
```

## Preloader Findings

Stock preloader contains a real keypad path.

Useful strings:

```text
Enter mtk_kpd_gpio_set!
kpd debug column
kpd debug row
power key is pressed
key %d is pressed
download keys are pressed
```

The stock preloader has a helper around file offset `0x5ebc` that appears to test a key ID:

```asm
0x5ebc: cmp r0, #0x47
...
0x5ef0: ldrh.w r2, [r3, r2, lsl #2]
...
0x5efe: tst r2, r3
...
0x5f02: log "key %d is pressed"
0x5f0c: return 1
```

The stock preloader has a download-key combo path around `0x5f20`:

```asm
call keypad setup
check key 1
check key 0
check key 8
if all pressed: log "download keys are pressed", return 1
```

Interpretation:

- Preloader can read keypad state through stock code.
- The combo currently appears to be key IDs `1`, `0`, and `8`.
- This is strong evidence, but preloader remains the highest-risk patch target.

## LK Findings

LK contains boot-mode and profile selection logic but does not contain the raw `0x10011004` keypad MMIO constant found in preloader.

Useful LK areas:

```text
0x1620  boot-mode-adjacent function start
0x168e  proven inline wait hook
0x1698  call to follow-on boot/charging decision helper
0x16978 follow-on helper target
0x27f2c boot/profile string and flag handling
0x28090 boot/profile string copy/compare logic
0x28260 small boot profile selector
```

The small selector at `0x28260`:

```asm
cmp r0, #0x15
if out of range: log and return -1
if r0 == 5: return 0
otherwise: index profile table and return pointer
```

Interpretation:

- LK is still preferred over preloader for route selection if it can consume a boot-mode state already provided by preloader.
- The next LK build should not invent a keypad reader. It should map or consume existing boot-mode state around `0x118a0 -> 0x1620 -> 0x168e -> 0x16978`.

## Next Selector Strategy

The next real selector build should be a firmware-level LK/preloader investigation, but with stricter rules than V28.

Acceptable:

- inline patch at a proven executable address
- same-size or very small replacement
- stock helper calls only
- timing-based evidence if needed
- route forcing through existing boot-mode/profile state

Avoid:

- code caves
- new executable regions
- direct raw MMIO reads from LK
- preloader patching before exact key IDs and restore behavior are understood

Recommended path:

1. Use V29 firmware debug root to try to gain ADB/root diagnostics.
2. Continue static mapping of preloader key IDs and LK boot-mode state.
3. Build an inline LK boot-mode-state probe using `0x168e` or nearby proven executable code.
4. Only after key-to-mode mapping is proven, replace timing evidence with real route selection.

## V29 Firmware Debug/Root Physical Evidence

The first V29 boot/root debug package did not touch LK or preloader. It changed only `boot.img` and `system.img`.

Physical result:

- Y2 booted.
- Rockbox launched.
- Windows exposed composite USB `VID_0BB4&PID_0C03`.
- Mass storage appeared on interface `MI_00`.
- ADB appeared as `Y2` on interface `MI_01`.
- `adb devices -l` saw serial `0123456789ABCDEF`, but only as `offline`.
- `adb get-state` returned `error: device offline`.

Interpretation:

- Boot ramdisk editing works.
- The USB configuration change from `mass_storage` to `mass_storage,adb` is effective.
- ADB is still blocked at handshake/runtime level, so there is no shell yet.
- This is a useful diagnostic foothold but not root access.

The marker files also showed why stock UI can appear during USB storage:

```text
BootState:usbStorageWindow
Y2StorageReceiver:skip reassert reason=usb-storage-access
RockboxActivity:onPause no foreground reassert in v25
RockboxActivity:onStop no foreground reassert in v25
```

This is expected Android-layer behavior in the current Rockbox build. It should not be confused with the desired firmware-level boot routing.

Updated near-term plan:

1. Patch the boot ramdisk/init path enough to make ADB come online.
2. Use ADB to collect live `getprop`, `dmesg`, process, mount, input, and boot-mode data.
3. Continue static mapping of stock preloader keypad code and LK boot-mode code.
4. Build the next LK selector probe with an inline proven hook only.

## What To Ask Innioasis For

The missing source-level materials are:

- LK / Little Kernel source for this exact Y2 firmware build.
- Preloader keypad/download-mode source or board configuration.
- Kernel source and device tree for `eastaeon82_wet_kk`.
- Button/keypad matrix mapping for MENU, Centre, Left, Right, Play/Pause, Volume Up, Volume Down, and Power.
- Boot mode key definitions such as factory key, boot menu key, recovery key, download key combo.
- Boot image build configuration and ramdisk packaging details.
- Any engineering flashing/recovery notes for safely restoring preloader/LK/boot partitions.

## Superseded by V33/V34 Mapping

The earlier caution against LK matrix reads was based on V28's unproven code cave and broad five-register scan. V33 root access and exact preloader disassembly have now resolved the missing facts:

- exact matrix base: `0x10011004`
- exact polarity: active low
- exact Volume Down slot: bit 0
- exact Volume Up slot: bit 1
- exact LK boot-mode global: `0x81e3c414`
- exact stock fastboot value: `99`
- exact stock fastboot USB identity: `VID_0BB4&PID_0C01`

Stock LK does not contain a callable `mtk_detect_key`; its 50 ms loop is keyless. V34 therefore uses a 28-byte in-place read/route patch and no code cave. The current authoritative report is `00_project_docs/Y2_V33_ROOT_AND_V34_LK_FINDINGS.md`.
