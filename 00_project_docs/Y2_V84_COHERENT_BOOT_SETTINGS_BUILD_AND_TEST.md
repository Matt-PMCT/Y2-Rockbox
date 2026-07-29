# Y2 V84 Coherent Boot Settings Build and Test

Date: 2026-07-28 (Australia/Sydney)

Status: **superseded for physical flashing**. The V84 firmware payload passed
offline validation, but the three-partition package is rejected for
InnioasisUpdater because that frontend hardcodes full `format-download`.
Use `Y2_V84R1_FLASH_FAILURE_RECOVERY_AND_BUILD.md`.

## Physical finding

The returned SD card was inspected read-only and then preserved with a
SHA-256-verified copy:

```text
evidence/v83-physical-mixed-partition-save-timeout-20260728/
files=1,274
bytes=223,881,449
hash mismatches=0
```

The V83 app marker records:

```text
SystemControl:boot-route IPC request submitted id=36678
SystemControl:boot-route IPC broker timeout id=36678
BootSettings:save failed or timed out; controls restored
```

The root guard from the same physical boot records:

```text
build=y2-v81-continuous-handoff
settings_broker=received request_id= route=settings
settings_broker=rejected request_id= reason=invalid-permutation
```

The app was V83, but the executing boot guard was V81. This was a mixed
`system.img`/`boot.img` installation. The V83 provider request was created, but
no V83 root broker existed to query it. The new V83 transport therefore did
not fail its physical operation; it was not running.

V83 is rejected for further testing because its packaging and UI could not
detect that cross-partition mismatch before Save.

## V84 design

V84 removes the changing save broker from boot and recovery:

```text
boot.img / recovery.img
  stable launcher v1
        |
        v
system.img
  Rockbox app + provider + /system/etc/y2_boot_route_broker.sh
```

The launcher has only a stable `ready`/`poll` helper interface. The broker and
app now change together in one system partition.

Before Save is enabled, the app requires the provider status to match:

- protocol `2`;
- broker build `y2-v84-coherent-boot-settings`;
- the current Linux `/proc/sys/kernel/random/boot_id`.

The provider independently verifies the same values and the app checks them
again immediately before submitting a request. Responses must repeat the
matching protocol, build, boot ID, and request ID.

If boot and system do not match, Boot Settings displays:

```text
Firmware update incomplete: boot and system do not match.
```

Save remains blocked. A confirmed transport failure now says that the existing
map was left unchanged instead of ambiguously saying that nothing changed.

The root broker retains the previous safety contract:

- app-only request submission;
- root/system/shell-only broker operations;
- complete unique three-route validation;
- atomic root-owned `/data/system/y2_boot_routes.conf`;
- mode `0600`;
- exact reread before acknowledgement;
- response only for the current request and boot;
- visible two-second success state;
- reboot only after successful acknowledgement.

There is no world-writable or shared-storage command mailbox, permissive
SELinux change, or direct root access to app-private files.

## Research basis

Android 4.4's own `content` command source implements provider `query`,
`insert`, and `delete`, including typed `--bind` values. Android's provider
documentation confirms that `ContentResolver` calls are routed to the provider
process and that `android:process` controls that process. Android's partition
documentation distinguishes the boot ramdisk from `system.img`, consistent
with the observed V83 mixed installation:

- https://android.googlesource.com/platform/frameworks/base/+/android-4.4_r1/cmds/content/src/com/android/commands/content/Content.java
- https://developer.android.com/reference/android/content/ContentProvider
- https://developer.android.com/guide/topics/manifest/provider-element
- https://source.android.com/docs/core/architecture/partitions

The architectural conclusion is an inference from those platform contracts
and the device evidence: keep the stable root launcher in boot, but co-locate
the changing broker and app in system.

## Recommended physical artifact

```text
build-intermediates/y2-v84-required-three-partition-update.zip
size=366,451,605 bytes
SHA-256=224AED552B88AFEE7ACE9D426D5F08FF8EEABB2E633138192A01878F6AFC9B81
```

Its scatter selects exactly:

```text
BOOTIMG   V84_BOOTIMG_REQUIRED.img
RECOVERY  V84_RECOVERY_REQUIRED.img
ANDROID   V84_SYSTEM_REQUIRED.img
```

Every other partition is `file_name: NONE` and `is_download: false`. This
package excludes preloader, MBR/EBRs, LK, logo, secro, cache, and userdata.
All three selected partitions are required for this recovery from the observed
mixed V83/V81 state.

The complete comparison artifact is:

```text
build-intermediates/y2-v84-coherent-boot-settings.zip
size=366,784,468 bytes
SHA-256=DFE8A8E4D1D765C85383C8AC0B381681260FECCC75F92992775571AA39778BDB
```

Supporting hashes:

```text
Rockbox APK:
019C8C93C21CC7756A43457AEACB8C5110DBCE203A9E433446841BD54AD58ECD

system.img:
F0A6059A5CE2F70AF4F51F254C8921FAC33439C859BFB396A2523FACFE1B64C2
```

## Offline validation

Two complete builds produced identical APK, system image, full ZIP, and
three-partition update ZIP hashes. The second package passed 23/23 dedicated
checks plus the generic Y2 validator:

- exact ZIP members, CRCs, sizes, and hashes;
- exact boot/recovery/system delta from V83;
- byte-identical unrelated partitions;
- boot/recovery guard-only ramdisk changes;
- unchanged kernels and MediaTek labels;
- identical boot and recovery stable launchers;
- POSIX shell parsing for the launcher and system broker;
- no provider protocol or persistence implementation in the stable launcher;
- helper protocol/build/current-boot-ID validation;
- atomic `0600` map write, exact reread, acknowledgement, and reboot ordering;
- app-side pre-save gate and immediate pre-submit recheck;
- packaged provider and handshake tokens;
- exact app and helper bytes in the same `system.img`;
- helper mode `0644` and SELinux label `u:object_r:system_file:s0`;
- exactly three targeted scatter selections and all other partitions disabled;
- targeted image bytes and hashes bound to the full package;
- all six valid route permutations;
- end-to-end shell-broker simulation for all six permutations, exact map and
  response fields, reboot request, and mismatched-build rejection;
- valid generic Y2 firmware package shape.

Reports:

```text
Progress logs/v84-offline-validation/validation.json
Progress logs/v84-offline-validation/validation-summary.txt
Progress logs/v84-offline-validation/v84-generic-validation.md
Progress logs/v84-offline-validation/v84-generic-validation.json
Progress logs/v84-offline-validation/v84-reproducibility.txt
```

## Next physical gate

No device write has been performed in this work session. A physical flash still
requires explicit approval, verified backups, the official Y2 3.1.7 restore
package, and the checklist:

`00_project_docs/V84_PHYSICAL_RELEASE_GATE_CHECKLIST.md`

The hard gate begins by verifying the targeted ZIP hash, loading its unique
V84 scatter, confirming exactly three selected partitions, and using SP Flash
Tool **Download Only**. Never use Format All or Firmware Upgrade.

After flashing, Boot Settings must show `Firmware ready.` before Save is
enabled. Both changed-map and unchanged-map saves must be verified, followed by
all three cold-boot routes, duplicate rejection, default-map restore, fixed
fastboot, playback/controls/power/USB/theme regressions, and hashed V84
diagnostics.

V84 remains unapproved until that physical gate passes.
