# Y2 Unlaunch-Style Boot Goal Handoff

Date: 2026-07-15

## 2026-07-15 Current Implementation State

The early held-button problem is no longer hypothetical:

- V34 proved LK can read held Volume Down and route before Android.
- V35 proved no key, Volume Down, Volume Up, and both-key states on physical hardware.
- V33 provides root ADB with SELinux enforcing for route diagnostics.
- V36 is built and offline-validated as the first fixed stock/Rockbox/Settings payload integration.

V36 fixed route map:

```text
No volume key -> stock UI
Volume Down   -> Rockbox
Volume Up     -> Boot Settings
Both volumes  -> fastboot safety route
```

Artifact: `12_build_outputs/y2-v36-firmware-routes.zip`
SHA-256: `FFEE50A1EC7EE34987C890D4CFAF25CDD63C9A571C9F4BF4724FDE516D157E5D`

V36 must still pass physical testing. Its mapping is deliberately fixed and differs from the final requested front-button defaults below. Saved Boot Settings values do not yet control LK, and the APT32F front-button I2C path is not yet ported into LK.

## Goal

Replicate the Nintendo DSi Unlaunch-style power-up behavior on the Innioasis Y2.

The target is not just "launch Rockbox after Android boots." The target is:

```text
Hold a physical button while powering on the Y2.
The earliest practical boot layer detects that held button.
The saved boot settings decide what that button means.
The Y2 launches Rockbox, stock firmware, or Boot Settings with no visible chooser/countdown.
```

This should feel like Unlaunch on DSi: the user can assign actions to buttons, hold a button at power-up, and the machine routes directly to the selected target.

## DSi / Unlaunch Behavior Being Used As The Model

On the user's Nintendo DSi:

- Unlaunch runs before the normal DSi menu.
- Holding `A+B` at power-up opens Unlaunch.
- Inside Unlaunch, the user can configure what each held button does at power-up.
- After configuration, held buttons become boot selectors.
- The normal firmware is still available, but it is only launched when the selected route says to launch it.

The important property is early ownership. Unlaunch can see held buttons because it runs before the normal firmware has fully taken control.

## Desired Y2 Default Mapping

Initial defaults requested by the user:

```text
No button  -> Rockbox
MENU       -> Stock firmware
Centre     -> Boot Settings
Left       -> Default
Right      -> Default
Play/Pause -> Default
```

`Default` means "do whatever no-button power-up currently does." It is not a separate destination.

Each configurable button should eventually be editable in Boot Settings:

```text
Rockbox
Stock firmware
Boot Settings
Default
```

For the no-button row, valid destinations are:

```text
Rockbox
Stock firmware
Boot Settings
```

## Boot Settings Requirements

Boot Settings should only be reachable during power-up by holding the configured Boot Settings button. It should not be a normal Rockbox menu item or ordinary stock launcher shortcut in the final behavior.

Editing rules:

1. User holds the configured Boot Settings button during power-up.
2. Boot Settings opens.
3. User edits button mappings.
4. `Save & Exit` saves the mappings and forces a reboot.
5. On the next boot, the held-button detection runs again and applies the saved mapping.
6. If the user presses Back with unsaved changes, show a prompt with:
   - `Save & Exit`
   - `Cancel`
7. `Cancel` returns to the Boot Settings landing page without saving.

Boot Settings should not automatically launch Rockbox just because settings were opened or closed. Launching Rockbox should only happen when the resolved power-up action is `Rockbox`.

## Rockbox Route Requirements

When the resolved route is `Rockbox`:

- Rockbox launches directly.
- Rockbox stays foregrounded.
- Stock firmware should not become visible after a Rockbox-selected boot.
- USB, storage, media scanner, activity pause/stop, and launcher interruptions should not leave the user in stock.
- Any previous stock lockout state must be cleared.

## Stock Route Requirements

When the resolved route is `Stock firmware`:

- Stock firmware is allowed to run.
- Rockbox must not relaunch itself from storage/media/USB broadcasts.
- Rockbox remains blocked until the user later selects a Rockbox route through power-up button behavior or changes the no-button/default mapping.
- This should be route/state based, not a fixed timer lockout.

## What Has Already Been Tried On Y2

The current Y2 Rockbox prototypes have mostly been Android/system-app-level boot routing. That means Android starts first, then Rockbox code tries to take over using `BOOT_COMPLETED`, HOME/default activity routing, or a boot-key capture activity.

This is not equivalent to Unlaunch.

Relevant known results:

- V23/V24/V25 implemented Android-level boot routing and boot-key capture.
- Held MENU and Centre at power-up were not detected by Android.
- Physical marker logs resolved every boot action as `detectedButton=no-button`.
- V25 added full Android key dispatch logging and tried to treat an early `ACTION_UP` as held-at-boot evidence.
- That still did not prove reliable held-button detection.
- Normal `getevent -lt` produced no useful key lines before timeout.
- Root `su -c getevent -lt` failed with permission denied.

Conclusion:

```text
APK/activity/BOOT_COMPLETED-level detection is too late for Unlaunch-style Y2 behavior.
```

By the time Android code is running, the relevant held-button state has either already been consumed by earlier boot code, was never emitted to Android because the key was already down, or is unavailable to the app without lower-level access.

## Current Technical Direction

The next agent should treat this as a pre-Android boot-chain problem, not another APK boot-key problem.

The likely layers to investigate are:

1. `lk.bin` / Little Kernel
2. `boot.img` init or early userspace
3. kernel/input layer
4. preloader, only if necessary and only after recovery is proven

Preferred direction:

```text
Map whether MENU, Centre, Left, Right, and Play/Pause are visible before Android.
If LK can see them, target LK before preloader.
If only preloader can see them, treat that as high risk and require a proven restore path before patching.
```

## Existing V26 Clue

`00_project_docs/Y2_ROCKBOX_V26_PREANDROID_BOOTCHAIN_BUILD.md` already starts this direction.

It notes:

- V25 proved Android-level capture is too late for held-at-power MENU/Centre detection.
- The stock preloader contains keypad/download-mode strings.
- The stock `lk.bin` contains boot-key strings.
- The first V26 test is a no-flash physical test of powered-off button behavior at the BROM/preloader/LK boundary.

The V26 test matrix is:

```text
No button held
MENU held
Centre held
Left held
Right held
Play held
Volume Down held
```

For each test, start fully powered off, hold the button before connecting USB, and record USB identity, VID/PID, COM port, boot mode, screen behavior, Android boot behavior, and storage mounting.

## Current V26 Flash Probe

V26 now has a ready-to-flash LK wait-window probe:

- Archive: `12_build_outputs/y2-rockbox-v26-lk-wait-probe.zip`
- SHA-256: `9525d6730d6ffd2ba5f7a09d03a43a1a2f5feb03e8c44655d66d9e5f2877806c`
- Intentional stock difference: `lk.bin` only.
- PreLoader remains stock.

The LK patch replaces the stock approximately 50 ms boot-mode wait loop at `lk.bin` offset `0x168e` with a 10 second LK delay, then returns to the stock boot-mode/charging decision flow. This does not implement final button routing. It tests whether held buttons are still meaningful at LK time.

V26 test signal:

```text
No button should pause about 10 seconds before normal Android/Rockbox boot.
Held buttons should be held through that full 10 second window.
Any changed route during that window is evidence for the next LK routing patch.
```

V26 physical result showed an apparent delay, but the full-shape V26 package used stock `system.img`. That means it booted stock firmware and removed the Android-hosted Rockbox marker layer, so no marker files were produced.

The corrected evidence build is V27:

- Archive: `12_build_outputs/y2-rockbox-v27-lk-rockbox-probe.zip`
- SHA-256: `0f6774fc6d352dd455a843d480bab784558e7fd755d3052384e39db921d246e6`
- Intentional stock differences: `lk.bin`, `system.img`.
- `system.img` source: V25 USB boot-key Rockbox system image.

V27 should be used for the next full flash test because it combines the LK wait patch with the Rockbox marker-capable Android system layer.

## Current V28 Direct LK Key Probe

V27 physical testing showed black-screen pauses and booted Rockbox for no-button, MENU, and Centre, but Android marker files still resolved each route as `detectedButton=no-button`. That means the V27 wait window is active, but Android still does not see held-at-power keys.

The next evidence build is V28:

- Archive: `12_build_outputs/y2-rockbox-v28-lk-direct-key-timing-probe.zip`
- SHA-256: `8695846D0AC6F7B3ACD92D7D5275E3BA753BC0F292BD5B6CCF8AC22939D9D5B0`
- Intentional stock differences: `lk.bin`, `system.img`.
- Preloader remains stock.
- Build notes: `00_project_docs/Y2_ROCKBOX_V28_LK_DIRECT_KEY_TIMING_PROBE.md`

V28 changes the LK wait patch into a direct raw-key timing probe:

```text
Always wait 10 seconds in LK.
Read MT6582 keypad memory at 0x10011004.
If scanned matrix state is not idle, wait another 10 seconds.
Continue normal Rockbox-capable boot.
```

V28 does not implement final routing. It tests whether LK can see the held button before Android. The visible signal is timing:

```text
No button -> about 10 seconds, then Rockbox
Held key seen by LK -> about 20 seconds, then Rockbox
```

If MENU or Centre produces the extra delay while no-button does not, the next build can replace timing with the actual Unlaunch-style boot mapping.

## Current V29 Recovery Debug Build

V28 failed physically: after flashing, the Y2 could not be powered on normally. The user is restoring stock firmware before testing another package.

V28 is rejected as an unsafe approach because it combined two unproven boot-critical changes:

- branching from LK into a late zero-filled code cave,
- reading raw keypad MMIO directly from that new thunk.

The next build is V29:

- Archive: `12_build_outputs/y2-rockbox-v29-recovery-debug.zip`
- SHA-256: `937C67E99418017F58B1C6EC32C4D06E73A39DC116FC01DB43C74F9C6CE4C411`
- Intentional stock difference: `system.img` only.
- Preloader: stock.
- LK: stock.
- Build notes: `00_project_docs/Y2_ROCKBOX_V29_RECOVERY_DEBUG_BUILD.md`

V29 marker/debug files:

```text
y2_rockbox_v29_recovery_debug_marker.txt
y2_rockbox_v29_recovery_debug_snapshot.txt
```

V29 is for safe recovery/debug evidence after stock restore. It is not expected to solve held-button boot routing because the boot chain is intentionally stock.

## Safety Constraints

Do not casually modify or flash:

```text
preloader
MBR
EBR
lk
boot
recovery
secro
logo
```

The project has intentionally used `system.img`-only prototypes where possible because those are much safer. True Unlaunch-style behavior probably cannot be completed as `system.img`-only, so the next step must be evidence gathering and recovery planning before any critical partition patch.

Do not flash a modified preloader unless:

1. the exact button path is mapped,
2. the restore path is proven,
3. the patch target is explicit,
4. the user has approved that risk.

## Plain-English Summary For The Next Agent

The user wants the Y2 to behave like a DSi with Unlaunch:

```text
Power on normally -> Rockbox by default.
Power on while holding MENU -> stock firmware.
Power on while holding Centre -> Boot Settings.
Boot Settings lets the user change what each held button does.
```

The important missing piece is not the settings UI. The missing piece is early held-button detection.

Do not spend more time assuming an Android activity can reliably detect buttons that were already held before Android booted. That path failed, and V34/V35 have now proved the replacement: LK reads active-low bits 0 and 1 from `0x10011004`.

The next work is physical V36 testing in the documented order. If fixed V36 routing passes, move saved mappings into a durable format that LK can consume and port the APT32F I2C read path for MENU/Centre/Left/Right/Play. Do not represent Android shared preferences as firmware settings until LK actually reads them.
