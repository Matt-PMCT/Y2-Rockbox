# Beta v1.2.0 Item 05 — Time/Date Persistence

Branch: `beta2/05-time-date-persistence`

Release state: pending physical acceptance. This branch must not be merged or
shipped until every item 5 persistence check passes.

## Persistent failure traced before V1

- V90 reached the Rockbox time editor but stalled before a trustworthy Android
  clock write.
- V91–V93 repaired the JNI/native delivery path.
- V98 physical evidence proved that the complete selected value
  (`20260813.115736`) reached Rockbox native code and Java. Android then denied
  the app-level `SET_TIME` privilege, Rockbox displayed
  `Time/date not saved, check debug log`, and the clock remained at the stale
  January 2022 value.
- V99 added a current-boot root broker, but its clock implementation treated a
  zero exit code from `date -s` as proof of success. The KitKat Toolbox
  implementation discards the result of its RTC-setting ioctl in the `-s`
  path, so the command can return success without proving that the clock was
  changed.
- The Y2 system image has no `/system/bin/hwclock`, so V99's optional follow-up
  did not run. V99 also acknowledged the request without reading back the live
  time.

The failure is therefore clock-write ownership and false-positive
acknowledgement, not the Rockbox editor or JNI bridge.

## V1 implementation

V1 preserves the existing Rockbox → JNI → Java → current-boot mailbox path and
changes only the privileged system-side clock transaction:

- Add `/system/bin/y2_clock_set`, a 32-bit ARM Android executable.
- Strictly validate the complete local `YYYYMMDD.HHMMSS` calendar value and
  reject normalized invalid dates.
- Write through `ANDROID_ALARM_SET_RTC`, which is the Android kernel interface
  for changing wall time and the persistent RTC.
- If `/dev/alarm` is unavailable, use a controlled `settimeofday` plus
  `/dev/rtc0` `RTC_SET_TIME` fallback; both parts must succeed.
- Read back the live wall clock and require it to be within four seconds of the
  request before returning success.
- Have the root broker send `ok` to Rockbox only when the verified writer exits
  successfully. A missing writer, rejected date, failed kernel write, or failed
  readback produces the existing truthful save-error path.

V1 is based on the physically accepted Overlay V7/main package. Only
`system.img` changes. `boot.img`, `recovery.img`, the Rockbox APK/native core,
all user/data images, and every parked boot-presentation behavior are
byte-identical to main.

## V1 locked physical-test candidate

- Package: `build-intermediates/beta2-05-time-date-v1-test.zip`
- Size: `362378788` bytes
- SHA-256:
  `AE3C8E343B511EDA6B695C0CB003E075B9AD2BC031DF626287D455C0DEAAC22B`
- Changed partition from accepted Overlay V7: `system.img` only
- Verified clock writer SHA-256:
  `A5EA6C4C60D701BA357B4DBDB353BFF5535BB92BF3A6E4BB856C5525BEA36318`
- Focused image validation: `14/14` passed
- Repeat build: byte-identical package hash
- Guarded writer/launcher validation: `9/9` passed
- Physical device action during build and validation: none

## V1 physical pass gate

1. Boot Rockbox and set a deliberately changed, easily recognized date/time.
2. Confirm there is no save-error popup and the displayed seconds advance.
3. Sleep and wake the screen; confirm the value continues correctly.
4. Restart Rockbox; confirm the value remains correct.
5. Fully power off, boot Rockbox again, and confirm the value remains correct.
6. Boot Stock UI and confirm it sees the same date/time.
7. Confirm there is no reversion to January 2022 at any point.

If any step fails, preserve the SD marker and root-broker evidence before
starting V2. Item 5 remains pending until the complete sequence passes.
