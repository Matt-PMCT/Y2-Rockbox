# Y2 Rockbox V26 Pre-Android Boot-Chain Build

Status: LK-level wait-window probe built; PreLoader remains stock

Artifact:

- No-flash probe bundle: `12_build_outputs/y2-v26-preandroid-bootchain-probe/`
- No-flash probe archive: `12_build_outputs/y2-v26-preandroid-bootchain-probe.zip`
- Full-shape flash probe bundle: `12_build_outputs/y2-rockbox-v26-lk-wait-probe/`
- Flash probe archive: `12_build_outputs/y2-rockbox-v26-lk-wait-probe.zip`
- Flash archive SHA-256: `9525d6730d6ffd2ba5f7a09d03a43a1a2f5feb03e8c44655d66d9e5f2877806c`

Scope:

- Start V26 from the pre-Android boot chain, beginning with preloader-level evidence.
- Do not depend on Android `BOOT_COMPLETED`, an APK activity, or `getevent`.
- Do not binary-patch or replace `preloader_eastaeon82_wet_kk.bin` until the physical preloader/LK key path is mapped and a restore path is confirmed.
- V26 does intentionally patch `lk.bin` only, because LK is the safer pre-Android layer to test before considering PreLoader.

Why this is not another APK probe:

- V25 proved Android-level capture is too late for held-at-power MENU/Centre detection.
- V25 marker logs had no Android key callbacks for MENU or Centre.
- Root `su -c getevent -lt` failed with permission denied.
- Normal `getevent -lt` produced no useful key line before timeout.

V26 preloader evidence:

- Stock `preloader_eastaeon82_wet_kk.bin`
  - SHA-256: `4621b206b4211bf6f4bc14b7a52564a54ec87b0386fed0e3f6679f3f34caa1e7`
  - Contains keypad/download-mode strings:
    - `Enter mtk_kpd_gpio_set!`
    - `kpd debug column`
    - `kpd debug row`
    - `power key is pressed`
    - `key %d is pressed`
    - `download keys are pressed`
- Stock `lk.bin`
  - SHA-256: `bb1a93b4c1f02eab09ebad1314a8fdc25d94d3ca99771fc14e21cb18a289964a`
  - Contains boot-key strings:
    - `MT65XX_FACTORY_KEY`
    - `MT65XX_BOOT_MENU_KEY`
    - `boot mode select`
    - `DOWNLOAD_BOOT`

Physical V26 Test

This first V26 test does not require flashing. It tests literal powered-off button behavior at the preloader/BROM/LK boundary.

For each test, start with the Y2 fully powered off, then hold the named button before connecting USB. Keep holding for at least 10 seconds.

Test matrix:

1. No button held.
2. MENU held.
3. Centre held.
4. Left held.
5. Right held.
6. Play held.
7. Volume Down held.

Record:

- Windows USB device name.
- USB VID/PID.
- COM port number if shown.
- Whether the device appears as BROM, PreLoader VCOM, DA VCOM, normal storage, or nothing stable.
- Whether the screen turns on before Android.
- Whether Android eventually boots.
- Whether internal FAT and SD volumes mount.

Known prior baseline:

- Volume Down while connecting powered-off previously exposed BROM as `VID_0E8D&PID_0003`.

## Physical Results From 2026-07-15

All tests were run from a powered-off Y2 while watching Windows USB/COM/volume state. Unless noted, no removable FAT/SD volumes mounted and no DA VCOM appeared.

Single-button tests:

| Held input | Observed USB result | Notes |
| --- | --- | --- |
| No button | Brief `MediaTek PreLoader USB VCOM (Android) (COM7)`, `VID_0E8D&PID_2000` | Baseline normal preloader window |
| MENU | Brief PreLoader VCOM, `VID_0E8D&PID_2000` | Same as no-button externally |
| Left | Brief PreLoader VCOM, `VID_0E8D&PID_2000` | Same as no-button externally |
| Volume Down | Brief PreLoader VCOM, `VID_0E8D&PID_2000` | Earlier BROM result was not reproduced in this session |
| Centre | No visible Y2 USB event | Different from no-button; likely changes early key/power path |
| Right | No visible Y2 USB event | Different from no-button |
| Play | No visible Y2 USB event | Different from no-button |
| Volume Up | No visible Y2 USB event | Different from no-button |
| Pinhole | No visible Y2 USB event | User observed screen only lights after releasing pinhole; treat as reset/power hold |

Combination tests:

| Held input | Observed USB result | Notes |
| --- | --- | --- |
| Volume Up + Volume Down | Brief PreLoader VCOM, `VID_0E8D&PID_2000` | Normal preloader path |
| Centre + Volume Down | Brief PreLoader VCOM, `VID_0E8D&PID_2000` | Volume Down overrides Centre's no-visible-USB solo behavior |
| Centre + Volume Up | Brief PreLoader VCOM, `VID_0E8D&PID_2000` | Combination differs from either solo button |
| MENU + Volume Down | Brief PreLoader VCOM, `VID_0E8D&PID_2000` | Normal preloader path |
| MENU + Centre | Brief PreLoader VCOM, `VID_0E8D&PID_2000` | MENU appears to neutralize Centre's no-visible-USB solo behavior |
| Pinhole + Volume Down | No visible Y2 USB event | Pinhole dominates and keeps device reset/off |
| Pinhole release after 2s | Brief PreLoader VCOM, `VID_0E8D&PID_2000` after release | Confirms pinhole is reset/power gating, not a boot selector |

Interpretation:

- The Y2 shows repeatable pre-Android differences between held button states.
- Centre, Right, Play, and Volume Up are not simply invisible to early boot; they alter whether the normal PreLoader USB window appears.
- Combination behavior is matrix-dependent, which matches the stock preloader strings for `mtk_kpd_gpio_set`, keypad rows/columns, and `key %d is pressed`.
- No tested combination produced a stable BROM, DA, recovery, or storage mode during this session.
- Pinhole should not be used as a boot-routing input. It is useful as a reset/power control only.

What to look for:

- If MENU or Centre changes the USB identity or boot mode, the preloader already sees those buttons and we can map that route.
- If MENU/Centre do nothing but Volume Down changes mode, the built-in preloader key table probably only includes a limited hardware key path.
- If LK reacts later, we should target LK before preloader because it is still pre-Android but less dangerous to patch.
- If no target button affects BROM/PreLoader/LK behavior, the next step is static disassembly of the preloader keypad routine and a controlled LK-level key poll, not an APK change.

## Next Analysis Target

Move from physical USB-mode probing to static key-path analysis:

1. Locate the preloader keypad scan routine around the strings:
   - `Enter mtk_kpd_gpio_set!`
   - `kpd debug column`
   - `kpd debug row`
   - `key %d is pressed`
   - `download keys are pressed`
2. Locate LK boot-key handling around:
   - `MT65XX_FACTORY_KEY`
   - `MT65XX_BOOT_MENU_KEY`
   - `boot mode select`
3. Identify whether LK has enough keypad visibility for MENU/Centre/Left/Right/Play.
4. Prefer an LK patch over a preloader patch if LK can read the needed buttons, because LK is still pre-Android but less dangerous than preloader.
5. Only consider preloader patching after the exact key path and restore path are proven.

## Static Analysis Update From 2026-07-15

Detailed note: `00_project_docs/Y2_V26_PRELOADER_LK_KEY_ANALYSIS.md`

Findings:

- Corrected static analysis now rejects false xrefs caused by decoding ASCII strings as Thumb code.
- No clean direct literal-pool xrefs were found for the selected preloader keypad strings or LK boot-key strings.
- LK has real Thumb code directly before the boot-mode string cluster, especially around offsets `0x27f2c` through `0x282a8`.
- The small selector at `0x28260` handles a boot-mode value, special-cases mode `5`, and returns a table-derived mode/profile pointer.

Next build direction:

- Keep stock preloader unchanged.
- Target a narrow LK marker probe first.
- Do not implement final Rockbox/stock routing until LK button visibility is proven.
- Treat preloader modification as blocked until LK is disproven and a restore path is proven.

## V26 LK Wait-Window Flash Build

Build script:

- `00_tools/build_y2_v26_lk_wait_probe.py`

Flashable artifact:

- `12_build_outputs/y2-rockbox-v26-lk-wait-probe.zip`
- SHA-256: `9525d6730d6ffd2ba5f7a09d03a43a1a2f5feb03e8c44655d66d9e5f2877806c`

Archive contents:

- `MT6582_Android_scatter.txt` - stock, unchanged
- `preloader_eastaeon82_wet_kk.bin` - stock, unchanged
- `MBR` - stock, unchanged
- `EBR1` - stock, unchanged
- `EBR2` - stock, unchanged
- `lk.bin` - patched
- `boot.img` - stock, unchanged
- `recovery.img` - stock, unchanged
- `secro.img` - stock, unchanged
- `logo.bin` - stock, unchanged
- `system.img` - stock, unchanged
- `cache.img` - stock, unchanged
- `userdata.img` - stock, unchanged
- `y2-rockbox-v26-lk-wait-probe.json`
- `y2-rockbox-v26-lk-wait-probe.md`

LK patch:

- Function area: likely `boot_mode_select()`
- Offset: `0x168e`
- Original bytes: `204607f080fb3128fad9`
- Patched bytes: `42f2107016f05ff9c046`
- Original behavior: `get_timer()` loop until elapsed time exceeds `0x31`, roughly the stock 50 ms key-decision window.
- V26 behavior: call LK delay helper `0x17954` with `10000`, then resume stock boot-mode decision at `0x1698`.

Validated patched disassembly:

```asm
0x168e movw r0, #0x2710
0x1692 bl   #0x17954
0x1696 mov  r8, r8
0x1698 bl   #0x16978
```

Expected test procedure:

1. Flash the V26 LK wait probe with the normal Y2 flasher/SP Flash Tool flow. The package is full-shape because the flasher requires all images, but only `lk.bin` is changed from stock.
2. Boot once with no buttons held. Expected result: the Y2 should pause for about 10 seconds before Android/Rockbox starts.
3. Repeat from fully powered off while holding one input before power/USB: MENU, Centre, Left, Right, Play, Volume Up, and Volume Down.
4. Keep holding the input for the full 10 second LK window.
5. Record whether boot remains normal, stalls, enters charging/factory/recovery/fastboot-like behavior, shows a different USB identity, or changes screen timing.

Interpretation:

- If no-button does not show an approximately 10 second pause, the LK patch did not execute or the flashed partition was not the active LK.
- If a held button changes route during the 10 second window, LK has useful visibility for that input and the next build can route on that key path.
- If all held buttons still behave like no-button after the 10 second LK window, the current LK boot-mode helper is probably not reading those Y2 face buttons and the next analysis should go deeper into LK keypad driver calls or PreLoader.

Safety notes:

- Do not flash a modified preloader from this build.
- Do not use Format All for this test unless explicitly restoring the whole stock package.
- V26 intentionally changes `lk.bin`; do not mix it with unrelated `boot`, `recovery`, `system`, `MBR`, or `EBR` changes.

## V27 Follow-Up

V26 physical result:

- Startup appeared delayed for all tested routes, which is consistent with the LK wait patch executing.
- All routes booted stock firmware and showed stock media scanning/rescan prompts.
- No marker files were found after mounting `F:` internal storage and `G:` `SD_CARD`.

Interpretation:

- V26 could not prove button-specific routing because the corrected full-shape package used stock `system.img`.
- Flashing stock `system.img` removed the Android-hosted Rockbox marker layer.

Corrected evidence build:

- `12_build_outputs/y2-rockbox-v27-lk-rockbox-probe.zip`
- SHA-256: `0f6774fc6d352dd455a843d480bab784558e7fd755d3052384e39db921d246e6`
- Package size: `363978246` bytes.
- Intentional stock differences: `lk.bin`, `system.img`.
- `system.img` source: V25 USB boot-key Rockbox system image.

V27 test goal:

- Confirm the 10 second LK wait still happens.
- Restore Rockbox/marker behavior after Android starts.
- Check whether any held button through the LK window changes route, marker contents, boot timing, or visible behavior.
