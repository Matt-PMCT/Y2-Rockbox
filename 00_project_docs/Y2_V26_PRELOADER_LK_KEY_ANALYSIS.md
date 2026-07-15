# Y2 V26 Preloader/LK Key Analysis

Date: 2026-07-15

## Scope

This is the follow-up to the V26 powered-off button matrix. It is offline static analysis only. No modified preloader or LK image was flashed.

Firmware inputs:

- Stock preloader: `Y2 - Stock/y2_v3.1.7-20260601/y2_v3.1.7-20260601/preloader_eastaeon82_wet_kk.bin`
- Stock LK: `Y2 - Stock/y2_v3.1.7-20260601/y2_v3.1.7-20260601/lk.bin`
- Scatter: `Y2 - Stock/y2_v3.1.7-20260601/y2_v3.1.7-20260601/MT6582_Android_scatter.txt`

No files were moved during this analysis pass.

## Static Analysis Artifacts

Generated reports:

- `04_theme_analysis/v26_bootchain_key_analysis/y2_v26_bootchain_key_analysis.md`
- `04_theme_analysis/v26_bootchain_key_analysis/y2_v26_bootchain_key_analysis.json`

Analyzer script:

- `00_tools/y2_bootchain_key_analysis.py`

The analyzer maps key/boot strings, rejects disassembly that is actually ASCII string data, and checks literal-pool references correctly by reading the loaded pool word instead of treating the pool address as the referenced string.

## Preloader Findings

The stock preloader contains relevant keypad/download strings:

- `Enter mtk_kpd_gpio_set!` at file offset `0x179c1`
- `kpd debug column` at `0x179db`
- `kpd debug row` at `0x17a0e`
- `power key is pressed` at `0x17aa4`
- `key %d is pressed` at `0x17aba`
- `download keys are pressed` at `0x17acd`
- `boot mode: %d` at `0x18b1f`

The corrected literal-pool scan did not find clean direct xrefs to those strings. Earlier apparent Thumb xrefs were false positives caused by decoding the ASCII string table as code.

Interpretation:

- The preloader almost certainly has keypad awareness, because the strings and the physical matrix agree.
- The exact preloader key routine is not yet mapped from strings alone.
- Do not patch preloader yet. It remains the highest-risk target because it lives in the earliest boot path and recovery from a bad patch is less forgiving.

## LK Findings

The stock LK contains expected boot-key and mode strings:

- `kernel_charging_boot` at `0x28308`
- `=> FASTBOOT mode` at `0x28321`
- `boot mode select` at `0x2857e`
- `[LK] boot mode is DOWNLOAD_BOOT` at `0x285a8`
- `MT65XX_FACTORY_KEY` at `0x287fc`
- `MT65XX_BOOT_MENU_KEY` at `0x28818`
- `RECOVERY` at `0x2910c`, `0x396e8`, `0x3a8c8`, and `0x3a908`

The corrected literal-pool scan also did not find clean direct xrefs for these selected strings.

However, disassembly shows real LK code immediately before the boot-mode string cluster:

- `0x27f2c` starts a Thumb function that branches through several string/profile checks and reaches the boot-profile region.
- `0x28090` starts a larger Thumb function that copies/compares boot profile strings and calls common string helpers at `0x1bf90`, `0x1c09c`, `0x1c130`, and `0x1c1e4`.
- `0x28260` starts a small selector function:
  - compares `r0` against `0x15`
  - treats boot mode `5` as a special zero return
  - otherwise indexes a table and returns a mode/profile pointer
  - logs if the mode is out of range

Interpretation:

- LK is still the preferred first patch target if it can see the needed keys, because it is pre-Android but less dangerous than preloader.
- The visible LK key strings prove this LK build includes factory/menu key concepts, but they do not yet prove MENU/Centre/Left/Right/Play are readable in LK on this Y2.
- The next narrow test should instrument or patch LK around boot-mode/key decision flow, not Android.

## Physical Matrix Cross-Check

The V26 powered-off matrix showed:

- Normal PreLoader VCOM path: no button, MENU, Left, Volume Down, Volume Up+Down, Centre+Volume Down, Centre+Volume Up, MENU+Volume Down, MENU+Centre, and pinhole release.
- No visible Y2 USB event: Centre, Right, Play, Volume Up, Pinhole, and Pinhole+Volume Down.

This is pre-Android evidence. It means held button state affects early behavior before Android can run, but the current static pass does not yet tell us which layer owns the useful mapping.

## Next Build Change

Build V26 should become a narrow pre-Android key-capture test, not another Android boot-key test.

Recommended next build:

1. Keep stock preloader unchanged.
2. Target LK first.
3. Add a minimal LK marker path around the boot-mode/key decision area, preferably near the `0x27f2c` to `0x282a8` code region after the exact write-safe marker method is confirmed.
4. The marker should only record which early LK route/key branch was reached, then continue normal boot.
5. Do not implement final Rockbox/stock routing yet.
6. Do not patch preloader unless LK cannot see the needed buttons and a restore path is proven.

Expected test after that build:

- Flash with the normal Y2 flasher only after validation says the package changes only the intended LK payload.
- Test powered-off boot with no button, MENU, Centre, Left, Right, Play, Volume Up, and Volume Down.
- After Android/storage is available, collect the LK marker output and compare each held input.

## LK Wait-Window Patch Decision

The next build is an LK-level wait-window probe rather than a marker-file build. Reason:

- Android marker files are too late for held-at-power evidence.
- Writing marker files from LK would require proving a safe storage write path before Android mounts filesystems.
- The stock LK boot-mode code already has a very narrow pre-Android decision window, around 50 ms.
- A minimal timing patch can prove whether the useful held-button state survives into LK without modifying PreLoader or adding new storage writes.

Patch target:

- Likely function: `boot_mode_select()`
- LK offset: `0x168e`
- Stock code: `mov r0,r4; bl 0x8d94; cmp r0,#0x31; bls 0x168e`
- V26 code: `movw r0,#10000; bl 0x17954; nop`
- Fall-through remains stock at `0x1698`, which calls the existing boot/charging decision helper.

This makes the V26 test visible without marker files: a successful flash should add an approximately 10 second LK-level pause before Android/Rockbox starts.

## Current Decision

Do not proceed to a preloader patch as the next step. Be more aggressive about early detection, but apply that aggression at the safest pre-Android layer first:

```text
LK wait-window probe first.
Preloader patch only after LK is disproven and recovery is proven.
```

Built artifact:

- `12_build_outputs/y2-rockbox-v26-lk-wait-probe.zip`
- SHA-256: `9525d6730d6ffd2ba5f7a09d03a43a1a2f5feb03e8c44655d66d9e5f2877806c`
- Intentional stock difference: `lk.bin` only.
