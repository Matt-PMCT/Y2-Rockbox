# Y2 V40 Physical USB Failure and V41 Plan

Date recorded: 2026-07-16 (Australia/Sydney)

Implementation update: the repairs below are implemented in the reproducibly built V41
candidate. See `Y2_V41_USB_STABILITY_BUILD_AND_TEST.md` for the artifact hash,
validation, and focused retest order.

## Decision

V40 has failed physical acceptance. Stop the remaining V40 route tests and do not
continue to the Volume Up or both-volume-button tests on this build.

The route isolation work passed its first physical checks, but the USB return path
exposed two release-blocking faults:

1. a user-selected Rockbox theme is overwritten by the Y2 default config; and
2. a second USB storage return entered a Rockbox process/database recovery loop.

V41 should fix these faults before the full route matrix is repeated.

## Physical results

| Step | Result | Notes |
|---|---|---|
| Flash complete ZIP with Download Only | Pass | Flash completed without errors. Format All was not used. |
| Boot with no volume key | Pass | Stock UI worked normally. |
| Boot holding Volume Down | Pass | Rockbox stayed clean: no language selector, stock root UI, scan/rescan popup, or stock status-strip artifact. |
| First USB storage enable | Pass | Both PC volumes mounted. |
| First USB storage disable | Fail | Rockbox returned, but the selected SNAZZ3 theme was lost and MacClassic was restored. The return also appeared to restart Rockbox rather than resume the previous process. |
| Second USB enable | Pass | PC volumes mounted again. |
| Second USB disable | Fail | Rockbox showed database recovery/setup, loaded the database, displayed MacClassic briefly, then showed the database refresh prompt again while Rockbox relaunched. |
| Safely eject, unplug, remain in Rockbox | Deferred | Not continued after the failure. |
| Boot holding Volume Up | Deferred | Not continued after the failure. |
| Final no-key stock boot | Deferred | Not continued after the failure. |
| Both volume buttons / FASTBOOT | Deferred | Not continued after the failure. |

## Confirmed theme-persistence defect

This is a definite V40 code defect, not a damaged theme or user error.

Before the second USB return, the V40 marker recorded SNAZZ3 as the active WPS,
SBS, and font. Rockbox had legitimately rewritten `config.cfg` after the theme
selection, so the private Y2 comment lines were no longer present.

`RockboxService.shouldWriteDefaultConfig()` detects both whether the config was
Y2-generated and whether its embedded version is current, but the final decision
uses only:

```java
boolean shouldWrite = !current;
```

Consequently, any user-written Rockbox config without the private version comment
is considered stale and is replaced with the MacClassic defaults on the next
Rockbox process start. This contradicts the V19 rule that non-generated user
configs must be left alone.

The captured sequence is:

- active theme: `SNAZZ3.wps`;
- `generated=false current=false ... shouldWrite=true`;
- V40 writes its v25 default config; and
- active theme becomes `MacClassic.wps`.

## USB and database loop diagnosis

### Expected part of the USB lifecycle

Android kills Rockbox with the explicit ActivityManager reason `unmount media`
when USB mass storage exports the volumes. That is the expected V38/V39 UMS
behaviour; Rockbox cannot keep running while its open files are exported to the
PC.

### What failed on the second return

On the second return, V40 launched Rockbox as soon as mounted-storage broadcasts
arrived. The marker initially showed:

- no `database_idx.tcd`;
- `database_tmp.tcd` present at 1,109,252 bytes; and
- zero complete database files.

That means the preceding USB export interrupted an active tagcache update. After
the recovery selected by the tester, the next process showed:

- `database_idx.tcd` present at 257,496 bytes;
- ten database files and `complete=true`; and
- `database_tmp.tcd` still present at 12 bytes.

Rockbox's tagcache startup thread treats the existence of *any*
`database_tmp.tcd` as an interrupted update and opens the timed "Database is not
ready / Update Now" recovery dialog. A 12-byte empty temp header can therefore
retrigger the dialog after an abrupt USB-related process death even though the
main database is complete.

The system event buffer records this process sequence:

- PID 5146 resumed at approximately 00:04:23 and died at 00:04:36.956;
- the black firmware-home shield launched PID 5921 immediately;
- PID 5921 resumed at 00:04:37.260 and died at 00:04:47.486; and
- the shield launched PID 6078 immediately.

Neither of the first two post-USB deaths has an `am_kill`, `am_crash`, Java
exception, relevant native tombstone, or `RockboxService:native main returned`
record. The evidence therefore proves repeated Rockbox process loss but does not
yet distinguish a native self-exit, SIGKILL/low-memory event, or another
unlogged native failure. It was not a full Y2 reboot: the firmware route remained
`rockbox`, and the route shield was what relaunched Rockbox.

The loop visible to the tester was the combination of:

1. Rockbox process loss;
2. the firmware-home shield automatically relaunching Rockbox; and
3. the surviving tagcache temp file reopening database recovery on each launch.

### Return timing risk

`Y2StorageReceiver` currently treats `MEDIA_MOUNTED`, scanner completion, and
`UMS_DISCONNECTED` as immediate return signals. `Y2BootLaunchService` waits only
one second and debounces requests for five seconds. It does not require a quiet
period after the final storage broadcast.

The V40 snapshot also caught `/storage/sdcard1` existing but not yet readable on
the first return request; it became readable about 2.5 seconds later. Since the
default database scan paths include the SD card, starting Rockbox/tagcache during
this transition is unsafe even when internal storage already reports mounted.

This timing is a credible contributor, but it is not claimed as the proven cause
of the two unlogged native process deaths.

## What V40 did prove

The V40 route guard achieved its main visual-isolation goal during the tested
path:

- Rockbox booted directly with no language or stock UI overlays;
- the stock root UI and status strip did not appear;
- stock media-receiver launches were repeatedly force-stopped; and
- USB mass-storage volumes were exposed successfully to the PC.

These passes should be retained in V41.

## V41 release-blocking work

### 1. Preserve user Rockbox configuration

- Never overwrite an existing non-Y2-generated `config.cfg`.
- At minimum, make the upgrade decision require `generated && !current`.
- Prefer a separate durable Y2 version marker so Rockbox rewriting its own config
  cannot erase ownership/version state.
- Add an automated regression check: select SNAZZ3, restart the Rockbox process,
  and confirm SNAZZ3 remains active.

### 2. Make USB return a single stable transition

- Do not use `UMS_DISCONNECTED` alone as proof that storage is ready.
- Wait for internal storage to be mounted, readable, and writable for a quiet
  interval after the last USB/media broadcast.
- If the configured database paths include the SD card, wait for that volume to
  become readable or explicitly defer tagcache startup.
- Coalesce the return into one Rockbox launch instead of multiple foreground
  requests during broadcast flapping.

### 3. Prevent tagcache recovery from becoming a relaunch loop

- Decide whether automatic tagcache updates should remain enabled for the default
  release configuration while Android UMS necessarily kills Rockbox.
- Recognize a complete database plus a valid empty 12-byte temp header as a
  distinct case; confirm it contains zero entries before any cleanup is allowed.
- Preserve and recover a real non-empty temp database exactly once.
- Do not repeatedly present database recovery merely because the process shield
  relaunched after a native process loss.

### 4. Add a Rockbox relaunch circuit breaker and better evidence

- If Rockbox dies repeatedly within a short window, leave the black route shield
  visible and stop automatic relaunches instead of creating a user-visible loop.
- Record the native main exit path, process start time, last storage event, and
  database state for every launch.
- Capture or preserve kernel/native death evidence early enough that it is not
  rotated out of the device buffers.

## V41 focused retest before the full matrix

1. Boot Rockbox and select SNAZZ3.
2. Leave Rockbox idle long enough for any database activity to settle.
3. Enable USB storage and confirm both PC volumes mount.
4. Safely eject/disable storage once and confirm one clean Rockbox return.
5. Confirm SNAZZ3 remains active and no database prompt appears.
6. Repeat the USB cycle and verify the same result.
7. Only after those checks pass, repeat the complete boot-route matrix.

## Preserved evidence

Read-only device evidence was copied to:

`Progress logs/v40-physical-usb-remount-loop/`

Files:

- `route-guard-events.txt`
- `y2_boot_state.xml`
- `y2_rockbox_v40_route_isolation_marker.txt`
- `y2_rockbox_v40_route_isolation_snapshot.txt`

No firmware, configuration, or database files were modified during this
diagnosis. Device commands were limited to read-only inspection and evidence
collection.
