# Y2 Rockbox V26 Pre-Android Boot-Chain Build

Status: preloader-level probe bundle built; do not flash a modified preloader yet

Artifact:

- Probe bundle: `12_build_outputs/y2-v26-preandroid-bootchain-probe/`
- Probe archive: `12_build_outputs/y2-v26-preandroid-bootchain-probe.zip`
- Archive SHA-256: `0F27C6561FA40DAAB136A9B4748E9FBC7BCA6C02770D92B102B6808567E64574`

Scope:

- Start V26 from the pre-Android boot chain, beginning with preloader-level evidence.
- Do not depend on Android `BOOT_COMPLETED`, an APK activity, or `getevent`.
- Do not binary-patch or replace `preloader_eastaeon82_wet_kk.bin` until the physical preloader/LK key path is mapped and a restore path is confirmed.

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

Safety notes:

- Do not flash a modified preloader from this build.
- Do not use Format All for this test.
- Do not change `preloader`, `MBR`, `EBR`, `lk`, `boot`, or `recovery` until the restore path is proven and the patch target is explicit.
