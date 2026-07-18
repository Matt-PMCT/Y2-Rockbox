# Y2 Session Handoff: V62 USB Theme Round Trip

Date: 2026-07-18 Australia/Sydney

## V61 Physical Result

V61 passed stock boot, Volume Down Rockbox boot, normal sleep/wake, the three-second
power menu, persistent USB storage activity, dual-volume UMS export, storage remount,
and automatic Rockbox return.

Centre wake still takes about three seconds visibly. The logs measure 2.199 seconds
from raw `KEY_ENTER` down to Android screen-on.

The upper-right startup marks are not intended Rockbox status information. Rockbox has
both the normal status bar and skinned status bar disabled in the active configuration.
Treat the marks as transient surface residue.

After cable disconnect, the stock storage receiver showed stock `MainActivity` for
about 1.2 seconds before Rockbox returned. That is accepted for V62 and assigned to V63.

Evidence:

```text
Progress logs/v61-physical-usb-pass-centre-wake-delay/evidence-summary.md
files=53
bytes=44,326,437
source_to_copy_sha256_matches=53
mismatches=0
```

## V62 Firmware Artifact

```text
12_build_outputs/y2-v62-usb-theme-roundtrip.zip
Size 363,892,061 bytes
SHA-256 B71FD137477BDA7384F68D19700FF027BF379B79FBB26D3ADE31EC397393EBAE

recovery.img
Size 5,797,888 bytes
SHA-256 8BD8F9340D1C214A61147336DE54767866E6FFDCEFDA61995E752AFEF05B7DBA
```

Build assurance:

```text
base V61 ZIP SHA-256 226F8CBAA1D0999502E4EA78B096350F34F50F343AB8A6A5A5B66DE57848C9BA
three identical complete V62 rebuilds
structural validation 18/18 PASS
generic Y2 package shape PASS
official comparison reference complete
SP Flash configuration PASS
all images fit their scatter partitions
```

## Exact V62 Delta

V62 is exact V61 except `recovery.img`. Inside recovery, only:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

These scripts receive only V62 build identity and debug namespace substitutions.
Their V61 behavior is otherwise byte-for-byte retained.

Intentional non-changes:

- no LK, boot, system, APK, native Rockbox payload, or recovery-kernel change;
- no boot-completion bridge or foreground-policy change;
- no USB launcher, storage receiver, power, wake, or theme-resource change;
- no correction for Centre wake latency;
- no correction for startup surface residue or post-disconnect stock reclaim.

## External Theme Test Payload

```text
12_build_outputs/y2-v62-test-theme-OneBit_OLED_360p.zip
Size 28,305 bytes
SHA-256 17EC3004C22D7BAAD97655295C1371D664BB4F7644C13578AB4557E2845ABEA8
```

The ZIP contains the untouched complete `.rockbox` tree from:

```text
13_external_tools/y1-community-themes/OneBit_OLED_360p
source commit b026e4e55889800bd742dbae85f298698ab702f1
16 files
1,048,994 uncompressed bytes
theme CC BY-SA 3.0; reused asset credits remain in the theme sources
```

This port lists OneBit_OLED as a working theme. It is not bundled by the custom
firmware and uses a distinctive OLED-style interface, making successful external
installation and persistence easy to identify.

## V62 Physical Test

Use only complete-package manual **Download Only**. Never use **Format All**, the
automatic updater, or individual partition selections.

1. Restore/pass official stock first.
2. Flash the complete V62 ZIP.
3. Pass no-key V62 stock and one stock sleep/wake cycle.
4. Fully power off and cold-boot while holding Volume Down.
5. Let the boot-completion bridge finish without input; require stable Rockbox.
6. Confirm one normal Rockbox short-power sleep/wake cycle.
7. Connect USB while Rockbox is awake.
8. Require the USB-storage screen to remain visible for at least ten seconds.
9. Enable USB storage exactly once.
10. Record both Windows volumes. The internal volume is the one containing `.rockbox`;
    during V61 it was expected to be `G:`, while the removable microSD was `D:`.
11. Extract the V62 test-theme ZIP and merge its complete `.rockbox` directory into
    the root of the internal-storage volume. Do not replace or delete the existing
    `.rockbox` directory.
12. Verify these transferred files exist on internal storage:

```text
.rockbox/themes/OneBit_OLED.cfg
.rockbox/wps/OneBit_OLED.wps
.rockbox/wps/OneBit_OLED.sbs
.rockbox/fonts/62-LanaPixel.fnt
.rockbox/icons/modone.bmp
```

13. Safely eject both Windows volumes, then turn USB storage off on the Y2.
14. Require storage remount and automatic Rockbox return. A brief stock screen is
    recorded but is not the V62 gate.
15. Open `Settings > Theme Settings > Browse Theme Files` and select
    `OneBit_OLED.cfg`.
16. Require the root menu and Now Playing screen to render. Test navigation, volume,
    one short sleep/wake cycle, and the three-second power menu.
17. Fully power off, cold-boot Volume Down again, and require OneBit_OLED to remain
    selected without recopying it.
18. Power off and return the SD to the PC for evidence preservation.
19. Stop at the first failure. Do not repeat a failed USB cycle before preserving
    `Y2_V62_DEBUG`, root `y2_v62_*_latest.txt`, and current Rockbox marker files.
