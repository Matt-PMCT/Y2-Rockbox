# Y2 V92 Runtime Repair Build and Physical Test

Status: local-only V92 package built and byte-for-byte reproduced; 21/21
focused offline checks passed; first connection attempt timed out before BROM
and wrote nothing; V92R1 fresh-extraction retry prepared; physical test
required before any push or beta release

Final local artifacts:

- APK:
  `build-intermediates/rockbox-android-y2-v92-runtime-repair/rockbox-y2-v92-runtime-repair.apk`
  (9,927,061 bytes; SHA-256
  `D9E43F64244F6A945B340939C02B6B397114F7585C394BC9B6EC2BDBC5DEA8F4`)
- System image:
  `build-intermediates/y2-rockbox-system-prototype-v92-runtime-repair/system.img`
  (576,678,256 bytes; SHA-256
  `EDFE4DF645FB814596DC23B8C975BB39A7747BCC8275026EF4C02DE33EFACC45`)
- Complete Innioasis updater package:
  `build-intermediates/y2-v92-runtime-repair-innioasis-full.zip`
  (417,691,031 bytes; SHA-256
  `D9012A58A2E687F33C62DE36110CDEDC116F1A350AB98E6B3A64A4A97653A1C8`)

The APK, system image, and complete package reproduced byte-for-byte. The
package contains all 12 selected restore images, differs from the physically
accepted V88 full package only at `system.img`, contains no sparse FILL
chunks, and passes all five read-only filesystem check phases.

## V92R1 Fresh-Extraction Retry

The first V92 flashing attempt loaded the scatter and all 12 ROM entries, then
failed while scanning for the MediaTek BROM USB port:

```text
SearchUSBPortPool failed!
Connect BROM failed: S_TIMEOUT(1042)
```

No format or download operation began, so this was a connection timeout rather
than a firmware write failure. Every one of the 15 ZIP members matched the
reused extracted directory byte-for-byte. V91 and V92 also use identical
scatter, preloader, boot, recovery, partition tables, LK, secro, logo, cache,
and userdata files.

The package was rebuilt from source and again produced the exact documented
417,691,031-byte ZIP and SHA-256. A byte-identical copy is provided under the
new physical-test filename:

```text
y2-v92r1-runtime-repair-innioasis-full.zip
SHA-256 D9012A58A2E687F33C62DE36110CDEDC116F1A350AB98E6B3A64A4A97653A1C8
```

The new filename forces the local flashing wrapper to use a new
`.y2-v92r1-runtime-repair-innioasis-full_extracted` directory. On the retry,
require the wrapper to report `Extracting to` for that new directory rather
than reusing the V92 directory. Fully power off and disconnect the Y2, start
the flash command, then connect it when USB scanning begins. If detection
still times out, keep the firmware unchanged and troubleshoot the USB cable,
port, MediaTek preloader/BROM enumeration, and the previously proven
cable-connected pinhole-reset sequence.

## Why V91 Failed

V91 compiled the repaired native Rockbox code into the APK, but its firmware
image builder replaced only:

- `/system/app/Rockbox.apk`
- `/system/lib/libmisc.so`

It did not replace `/system/lib/librockbox.so`.

On this Android 4.4 system-app installation, Rockbox loads
`/system/lib/librockbox.so`. The V91 device therefore continued running the
old V88 native core even though the V91 APK contained the new library. An
offline readback proved the mismatch:

- old system native core:
  `DF59DAA8A94AA3D95EDA6BCE17DDB565C7F843313751600160AB87FD57D5B618`
- V92 APK native core:
  `F332CACD3CAD5B4D9C1D4F49E871F6965625EAE0AF4B4C21F97D83F03521783F`

That one packaging defect prevented the native halves of time saving,
seeking, Bluetooth launch, centre-button mapping, and haptic-setting preview
from running. Raising the APK version code alone could not replace the
separate system library.

V92 installs the APK's exact `librockbox.so` into `/system/lib`, restores mode
0644 and the `u:object_r:system_file:s0` label, dumps it back from the
completed filesystem, and requires a byte-for-byte match before building the
sparse image. Focused validation also compares the system copy directly with
the APK copy.

## V92 Feature Repairs

### Time and date

- The complete editor performs one save after Back exits it.
- The native RTC bridge calls the existing Rockbox service instance.
- Android `SET_TIME` and `AlarmManager.setTime()` perform the clock change.
- The UI reports saved or not saved instead of remaining on an indefinite
  success message.
- Permission, requested value, result, and readback difference are written to
  the microSD diagnostics.

### Track seeking

- Previous and Next emit a complete press, repeat, and release sequence.
- A short press remains one-track Previous or Next.
- A held key starts backward or forward seeking.
- Release stops seeking without also changing track.

### Centre press in Now Playing

- A short centre press now toggles play/pause in the Now Playing screen.
- It no longer opens the Rockbox root menu.
- The dedicated Menu key opens the Now Playing menu.

### Bluetooth

- Rockbox calls the Android launcher through the native-to-Java bridge.
- It tries the direct Bluetooth action, two known Y2 Settings components,
  Wireless Settings, and finally the main Settings screen.
- Each resolve/start attempt and exception is recorded on the microSD card.

### Haptic feedback intensity

- The setting uses a valid default index.
- `0 ms` disables wheel vibration.
- The remaining choices use clearly separated bounded durations from 25 to
  220 ms.
- Changing the setting triggers an immediate preview.
- The selected index, requested duration, vibrator availability, and failures
  are recorded in diagnostics.

## Simple Physical Test Order

1. Verify the complete package SHA-256 is
   `D9012A58A2E687F33C62DE36110CDEDC116F1A350AB98E6B3A64A4A97653A1C8`
   before using the already proven manual flashing workflow.
2. Boot Rockbox normally and play one track.
3. In Now Playing, press Centre once. Require pause/resume and no jump to the
   root menu. Confirm the dedicated Menu key opens the menu.
4. Short-press Next and Previous once each. Then hold each for two seconds and
   release. Require one-track short skips, seeking while held, and clean stop
   on release.
5. Set a visibly different time and date, leave the last field with Centre,
   then press Back once. Require a saved/not-saved result without a freeze.
   Power off, reboot, and check persistence.
6. Open `Settings > Bluetooth Settings`. Require an Android Settings screen
   to open. Pair a Bluetooth audio device and check playback if the direct
   screen opens.
7. Set wheel vibration to `0 ms`, scroll several items, then set it to
   `90 ms` and repeat. Require an obvious difference and confirm it remains
   after restarting Rockbox.
8. Recheck normal boot, Stock with Volume Up, controls, sleep/wake, USB
   Storage return, theme persistence, playback, and power-off.
9. Return the microSD card for V92 marker inspection before accepting or
   publishing this build.

Stop the feature test and preserve the SD diagnostics if Rockbox freezes,
seeking continues after release, a short press skips repeatedly, Bluetooth
cannot return to Rockbox, or the basic V88 boot/playback baseline regresses.

## Acceptance Gate

V92 remains local. Do not push or publish it until:

- the returned log contains
  `NativeCore:ready build=92 versionCode=92`;
- centre press no longer opens the root menu;
- seeking passes in both directions;
- time/date saves without a freeze and persists;
- Bluetooth Settings opens and Bluetooth playback is qualified;
- 0 ms and a non-zero haptic setting differ and persist;
- the existing V88 boot, playback, USB, theme, sleep/wake, Stock, and
  power-off baseline still passes.

Offline validation:
`Progress logs/v92-offline-validation/validation.json`
