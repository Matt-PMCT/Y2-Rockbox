# Y2 V33 Root and V34 LK Findings

Date: 2026-07-15

## Goal

The target remains an Unlaunch-style firmware decision:

```text
preloader or LK -> read held button -> choose Rockbox / stock / settings
```

Android can host the final Rockbox and stock payloads, but it must not decide which route was requested.

## V33 Result: Root ADB

V33 solved the diagnostic-access problem. The injected static Y1 `adbd`, with its unconditional privilege-drop block bypassed, runs as root:

```text
uid=0(root) gid=0(root) context=u:r:init_shell:s0
adbd is already running as root
SELinux: Enforcing
```

The daemon's effective capability mask is all ones. This gives read access to block devices, kernel logs, process state, input topology, and protected sysfs/proc data without changing the Android launcher.

Logs are under `Progress logs/v33-root-adb-online/`.

## Live Boot-Chain Verification

Root ADB was used to read the live partitions without writing them.

| Capture | Size | SHA-256 | Result |
| --- | ---: | --- | --- |
| `v33-bootimg-slot.bin` | 16 MiB | `C49FDA0A42869614FEDD467FC426B9B1495C08616CAE6531790635E2CC001A99` | Exact V33 image prefix, zero-padded slot |
| `v33-lk-slot.bin` | 384 KiB | `F90386D286F98D447B5B0EA7E02CAFC3A76121C3818246F932949AB48F33BDB5` | Exact stock LK prefix, zero-padded slot |
| `v33-mmcblk0boot0.bin` | 4 MiB | `81764D412B2FEE5C409FEA82E4E36B5266534F6F06A519AFA20CB012949BDE8A` | Stock preloader found at `0x800` |
| `v33-mmcblk0boot1.bin` | 4 MiB | `BB9F8DF61474D25E71FA00722318CD387396CA1736605E1248821CC0DE3D3AF8` | All zero |

This proves the V33 BOOTIMG-only procedure left LK and preloader stock and provides known live recovery copies.

## Button Hardware Topology

There are three distinct early-input paths.

### MTK Matrix Keypad

The kernel keymap contains two matrix positions:

| Hardware slot | Linux code | Button |
| ---: | ---: | --- |
| 0 | 114 | Volume Down |
| 1 | 115 | Volume Up |

The matrix register bank begins at physical address `0x10011004`. Bits are active low.

### PMIC Power Key

Power is detected by a separate PMIC function and becomes Linux key code 116. It is not another bit in the two-key matrix map.

### APT32F/SPT511x Front Keys

The front panel uses an I2C controller rather than the MTK matrix:

- normal I2C address: bus 0, `0x51`, name `APT32F`
- update address: `0x60`, name `UPDATE`
- event input: `/dev/input/event3`, `mtk-tpd-kpd`

The exact exposed key order is:

| Index | Linux code | Function |
| ---: | ---: | --- |
| 0 | 103 | Up |
| 1 | 28 | Enter/Centre |
| 2 | 108 | Down |
| 3 | 109 | Page Down |
| 4 | 164 | Play/Pause |
| 5 | 106 | Right |
| 6 | 158 | Back/Menu |
| 7 | 105 | Left |

The kernel touch handler reads APT32F registers 1 through 8. Register 1 must report `0x55`; register 2 carries event type and register 3 carries key index. A later full selector must initialize and read this controller in LK if Centre/Menu/Left/Right/Play are required before Android.

## Exact Preloader Key Routine

Stock preloader contains `mtk_detect_key` at file offset `0x5ebc`:

```asm
0x5ebc  cmp  r0, #71
...
0x5eea  ldr  r3, =0x10011004
0x5eec  lsrs r2, r4, #4
0x5ef0  ldrh r2, [r3, r2, lsl #2]
0x5ef4  and  r3, r4, #15
0x5ef8  lsl  r3, r5, r3
0x5efe  tst  r2, r3
0x5f0c  return 1 when the bit is clear
```

Its download helper at `0x5f20` checks key IDs 1, 0, and 8. This is direct proof that Volume Up, Volume Down, and power are available before LK.

## Why Stock LK Does Not Behave Like Unlaunch

The stock LK boot-mode function begins near `0x1620`. Its diagnostic output shows:

```text
MT65XX_FACTORY_KEY 0x0
MT65XX_BOOT_MENU_KEY 0x0
```

The alleged special-key window is only:

```asm
0x168e  mov r0, r4
0x1690  bl  get_timer
0x1694  cmp r0, #49
0x1696  bls 0x168e
```

There is no key read in the loop. Restarted Thumb xref analysis finds the diagnostic string references at `0x167a` and `0x1684`, but LK's `mtk detect key function...` and `key %d is pressed` strings have zero executable references. A semantic scan also finds no real `cmp key,#71` implementation and no keypad matrix address construction.

Conclusion: the Y2 LK was built with factory/menu/recovery key constants disabled, and its key detector was optimized out or not linked. V26/V27 proved the wait site executes, but extending a keyless wait could never detect a button.

## Stock Fastboot Route Proof

The non-flashing command `adb reboot bootloader` proved the stock LK fastboot destination works:

| State | USB identity |
| --- | --- |
| Normal V33 | `VID_0BB4&PID_0C03` |
| Stock LK fastboot | `VID_0BB4&PID_0C01` |

The bootloader interface reports class `FF`, subclass `42`, protocol `03`. Windows currently has no matching driver and reports problem code 28, so `fastboot.exe` cannot claim it. This does not prevent using the distinct PID as a test signal.

## V34 Design

V34 is the smallest justified routing test.

- It replaces the three diagnostic print calls at `0x1672..0x168d`.
- It reads only the proven matrix halfword at `0x10011004`.
- It tests only active-low bit 0, proven to be Volume Down.
- A held key writes `FASTBOOT` (`99`) to `g_boot_mode` at `0x81e3c414` and returns.
- An unheld key branches to the original `0x168e` wait and then follows stock charging/normal boot.
- It uses no code cave and does not change LK size.

```asm
0x1672  movw r3, #0x1004
0x1676  movt r3, #0x1001
0x167a  ldrh r0, [r3]
0x167c  lsls r0, r0, #31
0x167e  bmi  0x168e
0x1680  movs r2, #99
0x1682  movw r3, #0xc414
0x1686  movt r3, #0x81e3
0x168a  str  r2, [r3]
0x168c  pop  {r3, r4, r5, pc}
```

Artifact:

```text
12_build_outputs/y2-v34-lk-voldown-fastboot-probe.zip
SHA-256 68800DA945C3E6B02A8C3BC0B59756CFFD9C2675D047C1360094716EF01E818B
```

Validation:

- Valid Y2 package shape: true.
- Changed files: `lk.bin`, `boot.img`.
- `boot.img` is byte-identical to V33.
- Preloader and system are byte-identical to stock within the package.
- LK remains 242,440 bytes.
- All changed LK bytes are within `0x1672..0x168d`.
- ZIP integrity and extracted member hashes passed.

## V34 Physical Test

Flash with SP Flash Tool `Download Only`. Select only:

```text
UBOOT   -> lk.bin
BOOTIMG -> boot.img
```

Do not select preloader, MBR, EBR, recovery, system, cache, or userdata. Do not use `Format All` or the Innioasis full-restore XML.

Run two cold boots:

1. No button: normal current payload should boot; V33 root ADB should return.
2. Hold Volume Down before pressing power and keep holding: USB should become `0BB4:0C01` instead of normal `0BB4:0C03`.

Use the pinhole reset or a long power hold to leave fastboot because the current Windows driver does not bind to PID `0C01`.

## After V34

If V34 passes, the core LK held-key decision is proven. The next steps are:

1. Replace the fastboot probe destination with two real payload routes while retaining a recovery path.
2. Decide how Rockbox and stock Android payloads are represented: separate boot/recovery images, boot arguments, or an LK-selected persistent handoff consumed before launcher startup.
3. Port the APT32F I2C read path into LK for the front buttons.
4. Add saved-default and settings behavior only after multiple routes are reliable.

V34 does not yet provide the final Rockbox/stock/settings selector. It proves the missing primitive: a held physical button can alter LK's boot destination before Android.

## V34 Physical Result

V34 passed both branches on physical hardware:

```text
no button held -> stock Y2 Android UI
Volume Down held before power -> stock LK fastboot
```

Normal boot retained root ADB (`uid=0(root)`, `u:r:init_shell:s0`, SELinux enforcing). A live read of the LK slot matched the V34 package `lk.bin` exactly, followed only by zero padding.

No marker files were found on exposed USB storage. This is expected because V34 used a stock system image with no Rockbox/probe package and contained no marker writer.

Evidence: `Progress logs/v34-physical-pass/`.

## V35 Follow-Up

V35 is the next stepped route test:

```text
no key      -> stock Android
Volume Down -> stock fastboot
Volume Up   -> stock recovery
both        -> stock fastboot (Volume Down priority)
```

It adds a normal-boot init diagnostic collector without changing the launcher or installing an APK. The collector writes separate text snapshots to `/data/local/tmp/Y2_V35_DEBUG` and mounted shared storage.

Artifact:

```text
12_build_outputs/y2-v35-lk-dualkey-bootdiag.zip
SHA-256 4F3041CAC00BEA08B3D98683F613F51F2CD1D2E94E0A82067B635391775E87DE
```

Detailed V35 scope and test instructions: `00_project_docs/Y2_V34_PHYSICAL_PASS_AND_V35_TEST.md`.
