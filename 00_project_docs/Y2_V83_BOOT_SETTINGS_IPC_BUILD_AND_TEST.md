# Y2 V83 Boot Settings IPC Build and Test

Date: 2026-07-28 (Australia/Sydney)

Status: byte-for-byte reproduced; 18/18 dedicated offline checks passed;
physical release gate required

## Decision

V82 remains rejected. Do not flash or publish it.

V83 keeps Boot Settings and the root-owned route map, but removes the failed
`run-as` private-file bridge. The app and root guard now exchange one validated
request and its matching acknowledgement through a single-purpose Android
`ContentProvider`.

## SD evidence recheck

The mounted `SD_CARD` was inspected read-only before implementation. Although
V82 reused V81 diagnostic names, its guard lines identify:

```text
build=y2-v82-settings-commit
```

The complete mounted V82 namespace was checked against the preserved
`source-sha256.csv` inventory:

```text
expected files=1,149
checked files=1,149
bytes=188,537,074
SHA-256 mismatches=0
```

The physical finding is unchanged: V82 staged empty request fields, logged
invalid-permutation repeatedly, and produced no verified save,
acknowledgement, or reboot. The app marker contains non-empty submitted IDs and
the matching timeouts.

## V83 transport

Authority and endpoints:

```text
content://org.rockbox.y2.bootroutes/request
content://org.rockbox.y2.bootroutes/response
```

The provider runs in the isolated Rockbox `:bootroutes` process and enforces
the caller boundary in code:

- only the Rockbox package UID can submit a request or read a response;
- only root, system, or shell UIDs can read/consume a request or publish its
  matching response;
- both sides validate the three unique route assignments;
- a response must match the active numeric request ID;
- successful response publication atomically consumes the request;
- malformed provider output is deleted before it can be logged as received;
- an app timeout deletes its still-pending request.

There is no world-writable file, shared-storage mailbox, broad settings
permission, permissive SELinux change, or direct app-private file access.

The root guard retains:

- `/data/system/y2_boot_routes.conf`, root-owned and mode `0600`;
- atomic replacement;
- exact reread of all three assignments;
- acknowledgement only after successful reread;
- the visible two-second success state;
- automatic reboot after acknowledgement.

## Artifact

```text
build-intermediates/y2-v83-boot-settings-ipc.zip
size=366,782,130 bytes
SHA-256=C704816312BDC4D156B493D3ED4E319DC225D7CED2934408D28880EF8CEEB63F
```

Supporting hashes:

```text
Rockbox APK:
39B79A9600CDCAB263C84EDE811E8D8FBAB77B9052788704AABF09269E45E3E4

system.img:
91C245AF1B01BD6DC1887E2B919C8F4594F075CEEE91842DDB1E8D8AFB598E7F
```

The final APK, complete Rockbox resource ZIP, `system.img`, and complete
firmware ZIP each rebuilt byte-for-byte. Recheck the ZIP hash above before the
physical session.

## Exact delta

Relative to rejected V82, only these partitions differ:

```text
boot.img
recovery.img
system.img
```

Inside boot and recovery, only this route guard differs:

```text
sbin/y2v40routeguard.sh
```

Boot and recovery kernels and MediaTek labels are unchanged. Every unrelated
partition is byte-identical to V82, including preloader, MBR/EBRs, LK, secro,
logo, cache, and userdata.

Within the Android payload, the delta is limited to the Rockbox APK/provider
and matching embedded Rockbox resources. Stable V65 playback libraries, V81
Rockbox resources, OneBitMono viewport, boot animation, branding, key timing,
haptic behavior, and storage/USB policy remain unchanged.

## Offline validation

Dedicated validation passed 18/18 checks plus the generic Y2 package validator:

- exact ZIP members, CRC, and SHA-256;
- exact three-partition delta;
- exact bytes for all unrelated partitions;
- guard-only boot/recovery ramdisk delta;
- unchanged boot/recovery kernels and labels;
- identical boot and recovery guard payloads;
- POSIX shell parse;
- packaged provider, client, and isolated process;
- caller-UID checks and matching-response contract;
- all six valid route permutations;
- packaged `/system/bin/content` and `SettingsProvider.apk`;
- no private-file/run-as transport, world-writable mailbox, or permissive
  SELinux change;
- atomic `0600` map write, reread, acknowledgement, and reboot ordering;
- valid generic Y2 firmware shape.

Reports:

```text
Progress logs/v83-offline-validation/validation.json
Progress logs/v83-offline-validation/validation-summary.txt
Progress logs/v83-offline-validation/v83-generic-validation.md
Progress logs/v83-offline-validation/v83-generic-validation.json
Progress logs/v83-offline-validation/v83-reproducibility.txt
```

## Physical release gate

Use `00_project_docs/V83_PHYSICAL_RELEASE_GATE_CHECKLIST.md`. The hard gates
are:

1. Reproduce the exact ZIP SHA-256 above.
2. Flash only after the normal backup/recovery preconditions and explicit
   approval, using SP Flash Tool **Download Only**. Never use Format All.
3. Boot Volume Down directly into Boot Settings.
4. Save `No button=Y2 Stock`, `Volume Up=Rockbox`,
   `Volume Down=Boot Settings`.
5. Require `Saving...`, `Saved - restarting...`, and automatic restart within
   20 seconds.
6. Cold-boot all three inputs and confirm the saved map.
7. Save the same map again and prove idempotence.
8. Reject a duplicate assignment locally without changing the valid map.
9. Restore and verify the default map.
10. Confirm the fixed both-volume fastboot route.
11. Repeat playback, controls, five sleep/wake cycles, power, USB round-trip,
    and theme persistence.
12. Preserve and hash the V83 diagnostics. Require one non-empty request ID
    across received, verified, acknowledged, and reboot events with no timeout
    or repeated malformed request.

Any failed hard gate stops the release.

## Remaining public-release gates

Boot Settings is the last major product-function gate, but it is not the only
public-release gate. After V83 passes physically:

1. Complete one confirmed rollback to official Y2 3.1.7.
2. Publish the Rockbox submodule commits to a reachable fork and update
   `.gitmodules`.
3. Create a reviewed clean public parent history; the private history contains
   a large raw log and must not be pushed directly.
4. Publish a user-side patcher that accepts and verifies the user's own
   official firmware instead of redistributing Innioasis images.
5. Run secret, personal-path, and large-object audits; add CI, checksums, and
   signed or attested release metadata.

The parent repository currently has no remote. Those publication tasks require
the final repository/fork destinations and are intentionally separate from the
firmware correctness gate.
