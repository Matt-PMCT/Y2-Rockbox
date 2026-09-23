# Beta V2.5 RC5 clean-Stock failure and RC6 correction

Date: 2026-09-23 (Australia/Sydney)

## Release decision

Reset RC5 is rejected for publication. Its five updater targets were written
and read back correctly, but the required dead-Stock 3.2.0 to Beta V2.5 path
failed the visible runtime gate.

The exact manually selected archive was:

- `Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip`
- size `361550344` bytes
- SHA-256 `7711d46a9ae259bf2d3960fdaabeb2c4e69fb7f450594391969028f3f9de3cf8`

The guarded macOS updater reported complete readback success for UBOOT,
BOOTIMG, RECOVERY, LOGO and ANDROID. That establishes correct transport and
partition bytes; it does not establish a passing Android runtime state.

## Physical failure

The first normal Rockbox boot after a genuine Stock 3.2.0 restore reached a
responsive Rockbox root at about 35 seconds. Automatic screen timeout and
centre wake worked. The Stock upper-right status surface appeared with the
Rockbox title and remained visible over Rockbox root beyond 60 seconds.

This invalidates the earlier conditioned-state RC5 acceptance. Those earlier
boots occurred after iterative builds had already disabled Stock components;
they were not evidence for the required clean-Stock installation path.

## Captured proof

Boot ID: `975db835-e25a-4cf7-9d26-fcf1a756cad3`.

Evidence is retained locally under:

`build-intermediates/v25-rc5-clean-stock-failure-975db835/`

Primary files:

- `rc5-clean-stock-975db835-logcat.txt`, SHA-256
  `a0a398e55fa90d8cfd263f766243affa82aed2f55563cf9d0b9968b6080c106a`
- `rc5-clean-stock-975db835-state.txt`, SHA-256
  `12bff0d92fb46ebb5b9ee18fb7c1303fd15d832a5988295dc008fba6a006adfe`

The state snapshot proves current-boot cleanup request and ACK, Rockbox as the
effective route, and real `sys.boot_completed=1`. It also proves RC5 disabled
only BootCompletedReceiver, SDReceiver, PlayControllerReceiver, SplashActivity
and MainActivity. `UnmountSdcardReceiver` remained enabled.

The USB log proves that `UnmountSdcardReceiver` could relaunch
`com.innioasis.y2`. Stock's `Y1Application` unconditionally starts
`StateBarService`, recreating the unwanted surface. The Rockbox USB broker then
force-stopped Stock, but this was necessarily reactive.

Later live snapshots contained no Stock PID, WindowManager window or
SurfaceFlinger layer while the physical panel had retained the unwanted upper
pixels. Therefore process/window/layer absence plus a timed settle is not a
valid redraw proof on this hardware. RC5's successful command ACK was too weak.

## RC6 bounded correction

RC6 must remain a boot/recovery-only derivative of the frozen RC5 payload. It
must not change system.img, the Rockbox APK, LK, logo, kernels, partition layout,
userdata, shared storage or the MicroSD card.

On Rockbox and Boot Settings routes, after a bounded Package Manager readiness
probe but before waiting for `sys.boot_completed` and before dispatching any
Rockbox activity, RC6 must disable exactly these seven Stock components and
then force-stop Stock once:

1. BootCompletedReceiver
2. SDReceiver
3. PlayControllerReceiver
4. SplashActivity
5. MainActivity
6. UnmountSdcardReceiver
7. StateBarService

This ordering prevents the Stock status surface from being created at all. A
late cleanup is insufficient because this panel can retain already-drawn HWC
pixels after the owning process, Android window and SurfaceFlinger layer are
gone.

The Stock route must skip early isolation and symmetrically enable all seven
components before launching Stock. Existing current-boot route authentication,
durable route authority, command watchdogs, 45/75-second presentation
fail-opens and force-stop-last ordering remain mandatory. There must be no
recurring kill loop, package clear, userdata write, preferred-HOME mutation or
Rockbox package mutation during startup.

## Required qualification

Offline validation must prove the exact seven-target early ordering, Stock
enable symmetry, bounded failure behavior, and that only boot.img and
recovery.img differ from frozen RC5.

Physical qualification must restart from a genuine Stock 3.2.0 restore and use
the same manually selected archive intended for publication. It must pass:

- clean Spyce/title/root presentation at the V2 timing gate with zero upper
  artifacts;
- responsive Rockbox root, automatic timeout, centre wake and Power sleep/wake;
- USB entry, storage on/off, clean Rockbox return and unplug with no Stock
  relaunch or status surface;
- Stock route with all seven components restored, Stock 3.2.0 responsiveness,
  timeout/wake and USB;
- Stock-to-Rockbox round trip repeating the clean Rockbox gate;
- the same dead-Stock installation and runtime gates through the Windows
  updater path.

No public release or `rom_y2.zip` directory publication is authorized until
both platform paths pass.
