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

What to look for:

- If MENU or Centre changes the USB identity or boot mode, the preloader already sees those buttons and we can map that route.
- If MENU/Centre do nothing but Volume Down changes mode, the built-in preloader key table probably only includes a limited hardware key path.
- If LK reacts later, we should target LK before preloader because it is still pre-Android but less dangerous to patch.
- If no target button affects BROM/PreLoader/LK behavior, the next step is static disassembly of the preloader keypad routine and a controlled LK-level key poll, not an APK change.

Safety notes:

- Do not flash a modified preloader from this build.
- Do not use Format All for this test.
- Do not change `preloader`, `MBR`, `EBR`, `lk`, `boot`, or `recovery` until the restore path is proven and the patch target is explicit.
