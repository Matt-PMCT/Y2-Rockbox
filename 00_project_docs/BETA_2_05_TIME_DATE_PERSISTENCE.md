# Beta v1.2.0 Item 05 — Time/Date Persistence

Branch: `beta2/05-time-date-persistence`

Release state: physically accepted on Time/Date V2, merged, and passed the
Integrity Baseline V3 combined regression.

## Integrity V3 regression

The full V3 development flash rewrote `USRDATA`, so the immediate reset clock
was expected and is not a persistence failure. A new value saved inside V3
returned root-broker `status=ok`; the next cold boot recorded
`Fri Aug 21 20:42:56 GMT 2026`. The accepted clock writer, broker and monotonic
native runtime are locked into the V3 package SHA-256
`0e800fdbc28231dbf3dea3b64580cd3799b03ce290396eb7b8098d21f3e9f35c`.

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

## V1 physical result and SD evidence

V1 proved the privileged clock transaction but failed the UI-continuation
gate. The Y2 displayed `Time and date saved`, then remained frozen on that
message. Back/Menu, Centre, and Play/Pause still produced Android haptic input,
and Power could sleep and wake the screen, but Rockbox did not advance or
redraw.

The SD runtime marker records the complete transaction:

- selected value: `20260818.002136`
- before wall clock: `1640995693926` ms
- broker response wall clock: `1787012496762` ms
- broker response: `status=ok`
- elapsed-time progression remained sane: `552717` ms before submission and
  `557136` ms at acknowledgement

This proves the live clock jumped to the requested August 2026 value and the
verified writer returned success. It also isolates the freeze to Rockbox after
the wall-clock jump rather than the editor, JNI bridge, broker, RTC writer, or
Android input/display layer.

## V2 root cause and implementation

Rockbox draws the success message and then calls `splash(HZ, ...)`, which waits
for the Rockbox tick scheduler. On this hosted target, both the fundamental tick
timer and hardware-style callback timer were created with `CLOCK_REALTIME`.
The multi-year wall-clock correction disrupted that runtime timer source on the
Y2's Android 4.4/Linux stack, so Rockbox's tick-dependent UI continuation never
completed while Android remained responsive.

V2 changes only the two hosted runtime timers in
`firmware/target/hosted/kernel-unix.c` to `CLOCK_MONOTONIC`. Wall-clock display
and RTC saving remain realtime-based; only elapsed-runtime scheduling becomes
immune to civil-time changes. The V1 broker and verified RTC writer are
preserved byte-for-byte. Boot presentation remains parked and untouched.

The compiled ARM object was disassembled after the repeat build. Both
`timer_create` call sites load clock ID `1` (`CLOCK_MONOTONIC`) immediately
before the call.

## V2 locked physical-test candidate

- Package: `build-intermediates/beta2-05-time-date-v2-test.zip`
- Size: `362380925` bytes
- SHA-256:
  `70F66416D5614DBAA23E78E31E388F901DC0C40B7A03AB38242BC82F379833EF`
- Changed partition from Time/Date V1: `system.img` only
- Changed APK payload from V1: `lib/armeabi/librockbox.so` only, excluding
  regenerated signing metadata
- V2 APK SHA-256:
  `924F79FA13A5874B06EEAC3991DB8093016D61F83AF31FDE9ED522134E218AD5`
- V2 `librockbox.so` SHA-256:
  `4D1D5DFAF0962CF95F124EED9E53F96ECD551487A31789B0B0D277A52F40D284`
- Focused image validation: `18/18` passed
- Repeat APK build: byte-identical
- Repeat package build: byte-identical
- Guarded writer/launcher validation: `9/9` passed
- Physical device action during V2 build and validation: none

## V2 physical pass gate

1. Boot Rockbox and set a deliberately changed, easily recognized date/time.
2. Confirm `Time and date saved` clears automatically after about one second
   and returns to the Time & Date screen.
3. Confirm Back/Menu exits normally and the Rockbox UI remains responsive.
4. Reopen Time & Date and confirm the displayed seconds advance.
5. Sleep and wake the screen; confirm the value continues correctly.
6. Restart Rockbox; confirm the value remains correct.
7. Fully power off, boot Rockbox again, and confirm the value remains correct.
8. Boot Stock UI and confirm it sees the same date/time.
9. Confirm there is no reversion to January 2022 at any point.

If any step fails, preserve the SD marker and root-broker evidence before
starting V3. At candidate lock, item 5 remained pending until the complete
sequence passed.

## V2 physical acceptance — 2026-08-19

The exact locked V2 package flashed with `STEP:DONE`, `PROGRESS:100`, exact Y2
CID/geometry verification, complete MBR/EBR readback, protected auxiliary
resets suppressed, and PRELOADER skipped because it already matched.

- Rockbox reached its responsive root UI after the flash.
- The first save displayed `Time and date saved`, cleared automatically after
  about one second, and returned to the Time & Date page.
- Back/Menu returned normally to the main Settings page.
- A second corrected save also completed and returned normally.
- Reopening the editor showed the corrected value with advancing seconds.
- Screen sleep and Centre-button wake retained the page and advancing clock.
- A full power-off and Rockbox cold boot retained the corrected date/time.
- Volume-Up Stock boot showed the same accurate time and the correct Wednesday
  day label for 19 August 2026.
- The clock never reverted to January 2022 and no save-error message appeared.

`System → Restart Rockbox` did not respond to Centre. That is a separate menu
action fault, not a clock-persistence failure: the full cold reboot recreated
the complete Rockbox/Android process stack and retained the value. The project
owner deferred repair of that action to Beta v1.3.0.

This remains accepted focused evidence. Under the reordered Beta v1.2.0 gate
model, P10 must repeat the time/date regression on the exact integrated release
candidate before checklist item 5 closes finally.
