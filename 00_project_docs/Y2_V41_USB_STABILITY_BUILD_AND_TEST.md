# Y2 V41 USB Stability Build and Physical Test

Date: 2026-07-16 (Australia/Sydney)

## Status

V41 was built and passed offline validation, then failed physical acceptance.

Physical update: V41 subsequently failed acceptance. Its first no-key stock boot passed,
but the next cold Volume Down boot timed out with `Storage is not ready for Rockbox`,
followed by unreliable stock sleep and USB control. Do not flash or continue testing
V41. It is superseded by V42; see
`Y2_V41_PHYSICAL_COLD_BOOT_FAILURE_AND_V42_BUILD.md`.

Release artifact:

```text
12_build_outputs/y2-v41-usb-stability.zip
SHA-256 83D5DB334C569290DA2FF2EEEE13149E6094402352976A1E2FFDC2011B3790E2
```

APK:

```text
12_build_outputs/rockbox-android-y2-v41/rockbox-y2-v41-usb-stability.apk
SHA-256 4B928E272A9EFE80BB9D58E309F84CFD34439A23687A7C168B1A9DA003117DA3
```

## Why V41 Exists

V40 passed its route-isolation checks and exposed both USB-storage volumes, but it failed
the return path:

1. a user-selected SNAZZ3 theme was replaced with MacClassic because the Y2 wrapper
   overwrote a Rockbox-managed `config.cfg`; and
2. the second USB return entered a database recovery/process relaunch loop after an
   automatic tagcache update was interrupted by USB export.

The read-only physical evidence and full diagnosis are in
`Y2_V40_PHYSICAL_USB_FAILURE_AND_V41_PLAN.md`.

## V41 Changes

### Preserve user themes and settings

The default-config upgrade decision now requires `generated && !current`. An existing
configuration rewritten by Rockbox after a user selects a theme is not Y2-generated, so
it is preserved. New or genuinely outdated Y2 defaults are still upgraded.

The default now writes `tagcache_autoupdate: off`. Users can opt into automatic updates
later, but the release baseline will not start a background database scan that USB mass
storage must kill.

### Conservative database recovery cleanup

Before native Rockbox starts, V41 checks `.rockbox/database_tmp.tcd`:

- missing: do nothing;
- larger than 12 bytes: preserve it as potentially recoverable data; or
- 12 bytes or smaller: delete the empty/header-only temp file that would otherwise
  reopen the recovery dialog despite a complete database.

V41 does not delete the complete tagcache or a temp file containing payload data.

### Stable USB return

- `MEDIA_UNMOUNTED`, `MEDIA_EJECT`, `MEDIA_SHARED`, `UMS_CONNECTED`, and
  `UMS_DISCONNECTED` cancel a pending Rockbox return.
- Only mounted/scanner-complete events become return candidates.
- Return waits at least five quiet seconds after the latest storage event.
- Internal storage must be mounted, readable, and writable.
- If microSD was readable before export, V41 waits for it to return, with a bounded
  fallback so a removed card cannot block the route indefinitely.
- Repeated broadcasts are coalesced into one foreground/launch request.

A normal USB-storage export may still terminate Rockbox because Android must unmount the
volumes. V41's goal is one clean restart after stable remount, not preserving the same
native PID.

### Rapid-relaunch circuit breaker

V41 records the Rockbox PID, process start, expected USB exit, and a healthy marker after
20 seconds in native main. The first process start after an expected USB export is not
counted as a failure. If two subsequent unhealthy Rockbox processes are lost within 30
seconds, the firmware HOME shield remains black and stops automatic relaunches until the
next device boot. This converts a visible infinite loop into a bounded, diagnosable
failure.

V41 evidence files are:

```text
y2_rockbox_v41_usb_stability_marker.txt
y2_rockbox_v41_usb_stability_snapshot.txt
```

## Offline Build and Validation

Build entry points:

```text
00_tools/build_rockbox_y2_v41_usb_stability_wsl.sh
00_tools/build_y2_rockbox_v41_system.sh
00_tools/build_y2_v41_usb_stability.py
00_tools/validate_y2_v41_usb_stability.py
```

Results:

- the Android Java wrapper compiled and the APK signed with the proven Android 4.4 / NDK
  toolchain;
- the native build stamp was intentionally kept at the V39/V40 baseline, and all 42
  native `.so` files are byte-identical to V40;
- the injected APK and all system-library dumps exactly match their staged inputs;
- `e2fsck -n -f` completed on the rebuilt raw system image;
- the final sparse `system.img` contains RAW and DONT_CARE chunks only, with no FILL
  chunks;
- the complete V41 ZIP differs from V40 only in `system.img`;
- the V41 validator passed 19/19 checks;
- the generic analyzer passed the Y2 MT6582/eastaeon82 package-shape check with no Y1
  markers; and
- two consecutive deterministic package builds produced the same ZIP SHA-256.

The generic stock comparison reports `lk.bin`, `boot.img`, and `recovery.img` as critical
differences from official stock. Those are the already physically proven V39/V40
firmware-route files and are byte-identical to V40; V41 adds no new boot-critical change.

Validation evidence:

```text
Progress logs/v41-offline-validation/v41-structural-validation.md
Progress logs/v41-offline-validation/v41-structural-validation.json
Progress logs/v41-offline-validation/v41-generic-dry-run.md
Progress logs/v41-offline-validation/v41-generic-dry-run.json
Progress logs/v41-offline-validation/v41-reproducibility.md
Progress logs/v41-offline-validation/v41-reproducibility.json
```

The old build system still prints its known missing-icon-directory and Terminus-font
warnings. They did not stop compilation, packaging, or validation.

## Physical Test Safety

- Use the same complete-ZIP SP Flash Tool workflow already proven for V40.
- Select `Download Only`.
- Never select `Format All` or `Firmware Upgrade`.
- Do not use the Innioasis updater's automatic XML; its inspected command is
  `format-download` / `FormatAll`.
- Confirm the ZIP hash before flashing.
- Keep the existing recovery package and proven restore workflow available.
- If storage is still exported to the PC, safely disable/eject it before powering off or
  disconnecting the cable.

## Ordered V41 Physical Test

1. Verify the V41 ZIP SHA-256 is
   `83D5DB334C569290DA2FF2EEEE13149E6094402352976A1E2FFDC2011B3790E2`.
2. Flash the complete ZIP with the same proven `Download Only` workflow. Never use
   `Format All`.
3. Boot with no volume key. Leave the stock UI visible for 30 seconds and confirm it
   works normally.
4. Power off. Boot while holding Volume Down, then release it after the route is chosen.
   Leave Rockbox for 30 seconds. Require:
   - no language selector;
   - no stock root UI;
   - no scan/rescan or database setup popup; and
   - no stock status-strip artifact.
5. Select the SNAZZ3 theme, return to the Rockbox root screen, and wait at least 30
   seconds. Confirm SNAZZ3 is still active before connecting USB.
6. Connect USB, open the USB-storage control, enable storage, and confirm both expected
   PC volumes mount.
7. Safely eject/disable USB storage while leaving the cable connected. Allow roughly
   5-15 seconds for the deliberate quiet/readiness gate. Require one Rockbox return,
   SNAZZ3 still active, no stock UI, and no database prompt.
8. Repeat the USB enable/disable cycle once. Require the same result: both volumes mount,
   one clean Rockbox return, SNAZZ3 persists, and no database/recovery loop.
9. With storage disabled/ejected, wait for Rockbox to return fully, then unplug the
   cable. Rockbox must remain foreground with SNAZZ3 active.
10. Power off. Boot while holding Volume Up. Boot Settings must remain visible for 30
    seconds with no stock overlay.
11. Power off. Boot with no key again and confirm the stock UI remains usable.
12. Power off. Boot while holding both volume buttons and confirm unchanged LK FASTBOOT
    mode. Do not issue fastboot write or erase commands.

## Stop Conditions and Evidence

Stop the test immediately if any of these occur:

- SNAZZ3 is replaced by MacClassic after USB return;
- any database setup/update/recovery prompt appears;
- Rockbox repeatedly restarts or visibly loops;
- the black route shield remains for more than 20 seconds;
- stock UI/status overlays appear on Rockbox or Boot Settings; or
- either expected storage volume does not return safely.

If a stop condition occurs, do not keep cycling USB or testing other routes. Ensure USB
storage is disabled/ejected, power the device off when safe, and preserve both V41 marker
files plus the route-guard event log before another boot or flash.

## Gate After This Test

If all steps pass, V41 becomes the stable route/USB baseline. The next release-gate test
is the complete user theme workflow: mount internal storage from the Rockbox route, merge
a compatible theme's full `.rockbox` directory, eject safely, load the theme, and prove it
survives another Rockbox boot. A desktop theme installer is needed only if direct mounted
storage is unreliable across supported host platforms.
