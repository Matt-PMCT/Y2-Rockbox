# Y2 V78 Physical Findings and V79 Release Polish

Date: 2026-07-24

## Evidence custody

- The SD card mounted as `D:` and was identified as the Apple SD Card Reader.
- 433 files totalling 93,896,605 bytes were copied to
  `E:\Y2-RockBox-evidence\v78-physical-pass-boot-usb-artifacts-20260724`.
- The copy was verified file-by-file with SHA-256: zero missing files and zero
  mismatches.
- The exact reader accepted `CM_Request_Device_EjectW` with return code 0, no veto,
  and `D:` was absent afterward.
- `SD_CARD_EJECTED_V78_20260724.html` was opened once in the foreground after the
  successful eject.

## What V78 proved

The physical route map was the intended default permutation:

| Device input | Physical slot | Effective route | Captured foreground result |
|---|---|---|---|
| No button | `stock` | Rockbox | Rockbox |
| Volume Up | `settings` | Stock | Stock Splash, then Stock UI |
| Volume Down | `rockbox` | Boot Settings | Boot Settings |

Five later cold-boot captures reached their exact selected target at the first
outcome sample. The first post-flash boot used a reset wall clock and spent much
longer in package/first-run initialization; its outcome capture still showed the
Rockbox HOME router rather than Stock. The operator subsequently confirmed the
selected route on screen.

The final Rockbox session also confirms:

- theme state survived a reboot;
- the Android USB mass-storage screen appeared;
- both Windows volumes were exported;
- disabling mass storage returned to Rockbox;
- Stock did not become foreground during the successful USB return;
- no Rockbox crash or Rockbox ANR was recorded.

## Details that were not visible during the test

### Boot Settings had two independent faults

All three labels already existed in the APK, but this Android 4 theme selected the
dialog-mode Spinner. Its choice list was measured as `0,0-316,0`, producing a
320-by-12-pixel dialog surface. The options were real but effectively invisible.

The Save action then attempted to execute `su`. The vendor firmware denied the
application at process creation, so `/data/system/y2_boot_routes.conf` was never
written. This was not an unchanged-settings policy failure; it was a privilege
boundary failure with misleading UI wording.

### Both root helpers raced the effective-route writer

The active HOME guard and USB broker waited only for the route file to exist. They
could open it during the small interval before its `route=` content was populated.
Every recovered V78 guard log therefore exited with an empty route, and the USB
broker did the same. V78's HOME component gate still passed physically. USB worked
through SystemUI's own notification path, which explains why the USB screen needed a
second connection attempt.

### The upper-row artifact was a second Surface replacement

On the first extraction boot, Rockbox attached one framebuffer. On later cold boots
and USB return, both `RESULT_INVOKING_MAIN` and `RESULT_SERVICE_RUNNING` attached a
new framebuffer. The route shield hid after the first full frame, then Android
replaced that good surface with a second surface. This matches the artifact appearing
on boot two and three rather than the initial extraction boot.

### Stock still started once in the background

At 00:49:37 the Stock `PlayControllerReceiver` was started by a broadcast while
Rockbox owned the screen. Its status-bar service later tried to open the deliberately
disabled Stock Main activity and the Stock process crashed with
`ActivityNotFoundException`. It never took foreground, but it was an unnecessary
Stock process and a future ownership risk.

## V79 changes

- Explicit `Spinner.MODE_DROPDOWN` selectors expose Rockbox, Y2 Stock and Boot
  Settings in every row.
- Save rejects duplicate destinations and requires Boot Settings to remain assigned.
- A valid unchanged permutation can be saved.
- The application writes an atomic private request. The root settings guard validates
  it again, atomically writes `/data/system/y2_boot_routes.conf`, acknowledges the
  request, and owns the reboot.
- HOME guard and USB broker wait until `route=` contains Rockbox, Stock or Settings.
- Rockbox attaches at most one framebuffer per Activity.
- `PlayControllerReceiver` is disabled on Rockbox/Boot Settings routes and restored
  on Stock routes.
- V78's proven preferred-HOME router, Stock activity gate, LK key mapping, logo,
  haptic path, boot animation, themes and playback libraries remain unchanged.

## Build and validation

Artifact:
`12_build_outputs/y2-v79-release-polish/y2-v79-release-polish.zip`

Size: 365,499,036 bytes

SHA-256:
`B49EB6181183241162E973BC2EDC36B3D21AE78529D87D8A5DB4B6BE2147406C`

V79 passed 22/22 focused offline checks and the generic firmware validator. The APK,
system image and complete firmware package reproduced byte-for-byte. The final
package was built twice with the same SHA-256.

## Firmware and Rockbox upgrade compatibility

V79 is based on Innioasis Y2 firmware `3.1.7-20260601`. Installing a future official
full firmware over it can overwrite the modified partitions:

- `lk.bin` contains the proven three physical boot slots;
- `boot.img` and `recovery.img` contain early route, guard, diagnostics and USB
  helpers;
- `system.img` contains the Rockbox system APK, HOME router and Android integration.

That would remove or break the installed modification, but it would not destroy this
project's progress. The source patches, builders, validators, base hashes and physical
evidence remain. A new vendor release must be imported, partition-diffed and rebased,
then rerun through the physical route/USB regression suite.

The current builders are layered and versioned, so rebasing is practical, but they
are not yet a firmware-independent one-click patcher. They still assume the 3.1.7
partition layout, component names and binary anchors.

Rockbox revisions are easier to update than the vendor firmware. The Android APK and
resource payload can be rebuilt independently while retaining the Y2 HOME, key,
power, framebuffer and USB integration. The present release builders deliberately
hold the playback native libraries equal to the physically stable V65 set, so a real
Rockbox-core upgrade must deliberately refresh those libraries and rerun playback,
codec, database, power, theme and USB tests rather than silently swapping only Java
or theme resources.
