# Y2 Rockbox V28 LK Direct-Key Timing Probe

Date: 2026-07-15

## Purpose

V28 is a pre-Android boot-flow evidence build for the Unlaunch-style Y2 boot goal.

V27 proved the LK wait-window patch runs, but the Android marker layer still resolved no-button, MENU, and Centre as `detectedButton=no-button`. V28 therefore probes below Android by reading the MT6582 keypad memory path directly from LK.

This is not the final boot router. It deliberately uses timing as the test signal so a wrong key read should still continue into the normal Rockbox-capable Android system.

## Build

- Flash package: `12_build_outputs/y2-rockbox-v28-lk-direct-key-timing-probe.zip`
- SHA-256: `8695846D0AC6F7B3ACD92D7D5275E3BA753BC0F292BD5B6CCF8AC22939D9D5B0`
- Build script: `00_tools/build_y2_v28_lk_direct_key_timing_probe.py`
- Validation report: `12_build_outputs/y2-rockbox-v28-lk-direct-key-timing-probe-validation.md`
- Package shape validation: passed.
- Intentional stock differences: `lk.bin`, `system.img`.
- Preloader: stock and unchanged.
- `system.img` source: V25 USB boot-key Rockbox fullraw image.

## LK Patch

Patch site:

- LK offset: `0x168e`
- Original bytes: `204607f080fb3128fad9`
- Patched bytes: `38f0a7f900bf00bf00bf`
- Patched behavior: branch to a Thumb thunk in a zero-filled LK code cave, then fall through to the stock boot flow at `0x1698`.

Code cave:

- LK offset: `0x399e0`
- Patch length: `62` bytes.
- The code cave was zero-filled before patching.

Thunk behavior:

1. Wait 10 seconds in LK by calling the existing LK delay routine.
2. Read MT6582 keypad memory at `0x10011004`.
3. Scan halfword offsets `0x0`, `0x4`, `0x8`, `0xc`, and `0x10`.
4. Treat any scanned halfword not equal to `0xffff` as possible held matrix-key evidence.
5. If that condition is seen, wait another 10 seconds.
6. Continue the original boot path.

The raw keypad path is based on the MT6582 LK/preloader key routine shape: matrix keys read `KP_MEM1 + (key_index << 2)` and pressed bits are active-low. The Y2 preloader disassembly agrees with `KP_MEM1` at `0x10011004`.

## Expected Physical Test

Flash with the normal Y2 flasher.

Primary signal:

- No button: expect roughly a 10 second pre-Android pause, then Rockbox.
- Held key seen by LK raw keypad memory: expect roughly a 20 second pre-Android pause, then Rockbox.
- If no-button also takes roughly 20 seconds, the scan is too broad or the idle assumption is wrong.
- If MENU or Centre takes roughly 20 seconds while no-button stays roughly 10 seconds, LK can see that held key and V29 can replace timing with actual boot routing.

Recommended first tests:

1. No button held.
2. MENU held before power-on.
3. Centre held before power-on.
4. Left, Right, Play, Volume Up, and Volume Down only if the first three tests show a useful difference or need more mapping.

Android marker files are still secondary evidence for V28. The timing difference is the main result because the button probe happens before Android.

## Project Folder Notes

No project files were moved for V28.

No preloader files were modified.

Existing V27 physical marker logs remain in `Progress logs/`:

- `Progress logs/y2_rockbox_v27_lk_rockbox_probe_marker_root.txt`
- `Progress logs/y2_rockbox_v27_lk_rockbox_probe_marker_app.txt`

