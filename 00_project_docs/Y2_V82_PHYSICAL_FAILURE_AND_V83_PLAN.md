# Y2 V82 Physical Failure and V83 Plan

Date: 2026-07-26 (Australia/Sydney)

Status: V82 release stopped; evidence preserved; next build must replace the
private-mailbox transport while retaining Boot Settings

## Decision

Keep Boot Settings.

The feature is required because it gives the user a safe UI for choosing which
destination the no-button boot, Volume Up, and Volume Down inputs open. The
fixed both-volume fastboot route remains outside that editable map.

Do not release or reflash V82. Its normal routing remains useful evidence, but
its settings-save transport failed the physical release gate.

## Preserved physical evidence

The inserted FAT32 diagnostic microSD was identified read-only as `SD_CARD`.
The complete V81-named diagnostic namespace used by V82 and all eight matching
root marker/snapshot files were copied to:

```text
evidence/v82-physical-settings-save-failure-20260726/
```

Copy verification:

```text
files=1,149
bytes=188,537,074
SHA-256 mismatches=0
```

Local evidence records:

```text
source-sha256.csv
copy-verification.txt
```

After verification, the SD was safely ejected through Windows and was no
longer mounted as `D:`.

## Decisive result

Twelve copied guard logs identify V82 with:

```text
build=y2-v82-settings-commit
```

Across those V82 lines:

```text
settings_broker received=409
settings_broker rejected invalid permutation=409
request-access-failed=0
verified=0
acknowledged=0
reboot=0
non-empty request IDs parsed by the guard=0
```

The application marker proves the UI submitted non-empty requests and then
timed out. The copied marker contains:

```text
SystemControl:boot-route request submitted id=51227
SystemControl:boot-route root broker timeout id=51227
```

It also retains the earlier request `37548`. In contrast, every V82 guard
receive was:

```text
settings_broker=received request_id= ... transport=run-as
settings_broker=rejected request_id= reason=invalid-permutation
```

This rules out a dead session broker, missing request, route gating failure, or
UI validation failure. The app writes and atomically renames a complete UTF-8
request in its private files directory. The V82 guard's `run-as` copy produces
no readable fields but is treated as a successful stage, after which the
empty request is rejected. The matching private response is never delivered,
so the UI reaches its 15-second timeout.

## Root cause and V82 defect

V82 assumed that this device's `/system/bin/run-as` could bridge from the
`init_shell` guard into the `org.rockbox` private app-data domain. The physical
result disproves that assumption.

The staging code also has an acceptance defect: shell command success is
enough to accept the staged copy. It does not require a non-zero byte count or
the required request fields before reporting `received`.

The private app mailbox is therefore not a viable release transport on this
Y2 build. Do not weaken app-data modes, make the request world-writable, or
disable SELinux to work around it.

## V83 implementation direction

V83 should preserve the Boot Settings screen and root-owned persisted route
map, but replace the cross-domain private file copy.

Preferred order:

1. Offline-verify whether the Android 4.4 system SettingsProvider path is
   available to the preinstalled Rockbox app and the root guard. If verified,
   exchange the small validated request and matching response through that
   framework IPC rather than through `/data/data`.
2. If SettingsProvider cannot meet both sides' permission requirements, use a
   single-purpose Android IPC component in the Rockbox APK. Restrict it to the
   root/shell caller and expose only the six valid route permutations and a
   matching acknowledgement.
3. Do not use a general shared-storage or world-writable command mailbox in a
   public build. It would let unrelated storage-capable apps remap boot
   destinations or request a reboot.

Whichever transport is selected:

- retain the six-permutation validation in both the app and root broker;
- keep `/data/system/y2_boot_routes.conf` root-owned, mode `0600`, atomically
  replaced, and exactly reread before acknowledgement;
- require a non-empty request ID and every required field before a request can
  be logged as received;
- log transport exit status, byte/field validation, acknowledgement, and reboot
  without suppressing the decisive error;
- consume or quarantine malformed requests so they cannot generate an
  unbounded one-second rejection loop;
- keep the fixed both-volume fastboot route outside the editable map.

## Next-build test gates

Before any physical session:

1. Reproduce the V83 package byte-for-byte.
2. Validate the exact partition and file delta from physically tested V81/V82.
3. Prove the chosen Android IPC command/component exists in the packaged
   system image and has the required Android 4.4 permissions.
4. Test all six valid permutations, duplicate/invalid input rejection, stale
   request handling, mismatched response IDs, and repeated idempotent saves.
5. Confirm no permissive SELinux change, world-writable mailbox, broad
   privileged API, or unrelated system/APK change.

On the physical Y2, after explicit flash approval and the standard recovery
preconditions:

1. Open Boot Settings directly with Volume Down.
2. Save `No button=Y2 Stock`, `Volume Up=Rockbox`,
   `Volume Down=Boot Settings`.
3. Require `Saving...`, then `Saved - restarting...`, and an automatic restart
   within 20 seconds.
4. Cold-boot all three inputs and confirm the saved destinations.
5. Save the same map again and prove idempotence.
6. Attempt a duplicate assignment and confirm local rejection with the prior
   valid map intact.
7. Confirm the fixed both-volume fastboot route.
8. Repeat playback, button, five-cycle sleep/wake, power, USB round-trip, and
   theme persistence regressions.
9. Preserve and hash the diagnostic SD. Require one non-empty request ID across
   received, verified, acknowledged, and reboot events, with no timeout.
10. Complete one proven official-stock rollback before any public release.

## Release state

V82 is not releasable. Public release remains blocked on:

- a physically passing replacement settings transport;
- the complete regression matrix;
- one confirmed official-stock rollback;
- the previously documented clean open-source publication and patcher gates.
