# Y2 V93 Runtime Fixes Build and Physical Test

Status: local-only physical-test candidate; 21/21 focused offline checks pass;
no device write, push, or public release performed

V93 is based on the physically accepted V88 full firmware. It changes only
`system.img` and carries forward V92R1's working track seeking, Bluetooth
Settings launcher, PictureFlow menu mapping, and Now Playing controls.

## Local artifacts

- APK: `build-intermediates/rockbox-android-y2-v93-runtime-fixes/rockbox-y2-v93-runtime-fixes.apk`
  - 9,928,825 bytes
  - SHA-256 `F6DAD7449CB955414F3A8DFE72D3D33D1DDD7871643AF64CB028D3B0D527B879`
- System image: `build-intermediates/y2-rockbox-system-prototype-v93-runtime-fixes/system.img`
  - 576,678,256 bytes
  - SHA-256 `8358189261495AE7A84A8103DDD018D797B7F28829478BEA17C599C84C022527`
- Full Innioasis package: `build-intermediates/y2-v93-runtime-fixes-innioasis-full.zip`
  - 419,542,311 bytes
  - SHA-256 `8AB054B19B9D2C3B9E4EE0E8A6C291EC7BA6DBF307C2E60B46B34EB2C3F810AF`

The complete ZIP contains all 12 partitions required by InnioasisUpdater
1.1.2. Compared with the accepted V88 package, only `system.img` differs.
The system filesystem passes all five read-only check phases, the sparse image
contains no FILL chunks, and the installed APK, `libmisc.so`, and
`librockbox.so` were read back byte-for-byte.

## Changes in V93

### Time and date

V92R1 reached the native save path but never entered Java. V93 replaces the
borrowed JNI service references with global references, obtains a valid JNI
environment for the calling thread, and logs native entry, Java entry,
permission, AlarmManager request, readback, and JNI failure stages.

### Bluetooth playback

V92R1 opened Settings and paired successfully, but Rockbox's existing music
`AudioTrack` remained on the old output. V93 detects the Android A2DP profile,
restores the media route, requests music audio focus, refreshes an active
track after returning from Settings, and records before/after route state.

### Haptic intensity

V92R1 always logged setting index 5. V93 uses the JNI environment belonging
to the caller, explicitly propagates the selected index, distinguishes a
setting preview from ordinary wheel feedback, clamps the index, and logs the
resolved duration.

### Retained controls

- Short Previous/Next skips one track.
- Held Previous/Next seeks; release stops seeking.
- Centre in Now Playing toggles play/pause.
- Menu opens the Now Playing menu.
- PictureFlow's menu mapping remains installed.

## Simple physical test

1. Verify the full ZIP SHA-256 above, back up internal files, and flash with
   the already proven InnioasisUpdater workflow.
2. Boot Rockbox normally and play a track through the built-in output.
3. In Now Playing, press Centre once. It must pause/resume without opening the
   root menu. Press Menu and confirm the menu opens.
4. Short-press Previous and Next, then hold each for about two seconds. Short
   presses must skip once; holds must seek and stop cleanly on release.
5. Set a clearly different time and date. Exit/save once with the device's
   Menu/Back control. It must show a result without freezing. If it reports
   success, power off fully, reboot, and confirm persistence.
6. Open Bluetooth Settings, connect the headphones, return to Rockbox, and
   start playback. Audio must come from Bluetooth rather than the player.
   Pause/resume, change track, then disconnect and reconnect once.
7. Set wheel vibration to `0 ms` and scroll. Then set it to `90 ms` or
   `220 ms` and scroll again. The non-zero choice must preview and feel clearly
   different; restart Rockbox and confirm it persists.
8. Recheck normal boot, Stock with Volume Up, sleep/wake, USB Storage return,
   theme persistence, playback, and power-off.
9. Return the microSD card for inspection of
   `y2_rockbox_v93_runtime_fixes_marker.txt` and its snapshot before V93 is
   accepted, pushed, or released.

Stop and preserve the SD diagnostics if Rockbox freezes, seeking continues
after release, Bluetooth audio still uses the player output, the clock reports
failure, or the V88 boot/playback baseline regresses.

## Acceptance gate

V93 remains local until physical testing proves:

- `NativeCore:ready build=93 versionCode=93` appears in the marker;
- time/date saves without a freeze and persists after full power-off;
- Bluetooth playback routes through connected A2DP headphones and reconnects;
- `0 ms` and a non-zero haptic setting differ and persist;
- Centre, Menu, short skip, held seek, and seek release behave as documented;
- normal Rockbox boot, Volume Up Stock boot, sleep/wake, USB, themes, playback,
  and power-off retain the accepted baseline.

Offline validation:
`Progress logs/v93-offline-validation/validation.json`
