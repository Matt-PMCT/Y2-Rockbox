# Y2 V96 Save-Readiness Source, Binary, and Full-Package Test

**Recorded:** 2026-08-06 AEST  
**Status:** APK/system/package and guarded launcher built; binary 10/10, package 12/12, binding 10/10, and execution-wrapper 10/10 passed; guarded physical flash and targeted Save & Restart test passed 2026-08-07

## Preserved V95 diagnosis

The V95 Save & Restart transaction did not fail in the route-map writer or
reboot path. Request `134508` was created when the operator pressed Save at
approximately `134.5 s` uptime, but Android held the app's provider insertion
until `243.8 s`. During that roughly 109-second blocking call, the button
remained disabled on `Saving...` with no truthful progress state.

Once Android allowed external provider access, the existing root broker
completed the accepted transaction:

```text
244.08 s  provider-query-ok; request waiting
245.69 s  request 134508 received
245.74 s  root-owned map exactly reread and verified
247.45 s  matching response acknowledged status=ok
249.56 s  reboot issued
```

The next boot used `route_map_source=saved-settings`. V95 therefore proved
that persistence and the root reboot request still work. The defect is the
absence of a readiness gate before the app enters a potentially blocking
provider call.

## Minimal V96 repair

The system-resident V96 broker retains protocol 3 and the complete V87/V95
write transaction. Its only functional addition is a fail-closed readiness
publication after the existing real provider health query succeeds:

```text
y2.boot_save.ready=<current Linux boot ID>
```

The broker immediately reads the property back. A provider error or property
readback mismatch withholds readiness and returns failure.

Boot Settings continues launching early, without waiting for
`sys.boot_completed`. Its Save button initially reads `Finishing startup...`
and remains disabled. A 500-ms lightweight property check enables
`Save & Restart` only when the published value exactly equals the current
`/proc/sys/kernel/random/boot_id`. The activity removes the callback on
destruction and retains a defensive click-time readiness check.

This avoids the V95 blocking call while preserving the V94 early-settings
repair. A value from another boot cannot enable Save.

## Source and build wiring

```text
11_rockbox_android/rockbox-y1/android/src/org/rockbox/
  Y2BootSettingsActivity.java
  Y2FirmwareRouteProperty.java

00_tools/y2_v96_boot_save_broker.sh
00_tools/build_rockbox_y2_v96_save_readiness_wsl.sh
00_tools/build_y2_rockbox_v96_system.sh
00_tools/validate_y2_v96_save_readiness.py
00_tools/build_y2_v96_innioasis_updater_full.py
00_tools/validate_y2_v96_full_package.py
00_tools/run_y2_v96_guarded_writer_offline.py
00_tools/validate_y2_v96_guarded_writer.py
config/y2-v96-guarded-writer-package-manifest.json
```

The Android build wrapper retains the V95 `480x360` configured native build
lineage. The system wrapper injects the exact V96 broker beside the V96 APK.
No boot/recovery guard change is needed because its stable helper interface is
unchanged.

## Focused offline result

```text
Y2 V96 save-readiness focused validation: PASS
Checks: 10/10 passed
Broker SHA-256: AB757062D1C79F00A3E5B8ABA33CE09ED954971E508BDD9A24D62C46CA736A17
APK SHA-256: 1864BC54F679E2E85381BF7D027D1BA22DF854690A6A4518ABEC310626DB9FFB
System image SHA-256: 64988D9A18713D06E639DF6A68674F0827CBD82E4B242E9455A6BD87C82D5FF4
```

The gate covers:

- exact current-boot binding;
- truthful disabled UI and defensive click rejection before readiness;
- preservation of early Boot Settings launch;
- provider probe before property publication;
- fail-closed provider and property-readback errors;
- shell syntax;
- Rockbox and Stock atomic write/readback/acknowledgement/reboot behavior;
- normalized equality with the accepted V87 transaction outside the new
  readiness-only delta;
- V96 runtime identity and build wiring.
- compiled APK CRC, exact `versionCode=96` / `versionName=1.0-v96`, compiled
  readiness tokens, and native `480x360` geometry;
- byte-exact APK, `libmisc.so`, `librockbox.so`, and broker extraction from
  the system image;
- modes, SELinux labels, all five `e2fsck` passes, sparse-image identity, and
  absence of incompatible FILL chunks.

Built artifacts:

```text
build-intermediates/rockbox-android-y2-v96-save-readiness/
  rockbox-y2-v96-save-readiness.apk
  size: 9,929,293 bytes

build-intermediates/y2-rockbox-system-prototype-v96-save-readiness/
  system.img
  size: 522,156,388 bytes
```

The exact compiled APK identity is `org.rockbox`, version code `96`, version
name `1.0-v96`. The extracted system broker matches
`00_tools/y2_v96_boot_save_broker.sh` byte-for-byte.

## Full-package offline result

```text
V96 full-package validation: PASS
Checks: 12/12 passed
Package: build-intermediates/y2-v96-save-readiness-innioasis-full.zip
Size: 362,343,223 bytes
SHA-256: 15F818151760486F0FD80D551806334063BEF733370B28A74C39E472897CAD6B
```

Two consecutive builds in the locked legacy container produced the same byte
size and SHA-256. The package has exactly 15 unique CRC-valid members: the
accepted 12-partition firmware payload, exact stock scatter, one V96 read-me,
and one V96 manifest. Compared with the physically accepted V88 base, only
`system.img` differs. The packaged `system.img` is byte-exact to the validated
V96 image.

The manifest binds the accepted V88 base, exact V96 APK/broker/system hashes,
all selected image hashes, and the complete 12-partition selection. Both the
manifest and read-me mark the archive offline-only, forbid the ordinary
InnioasisUpdater, require the guarded single-process writer, and require
separate explicit approval before any future device write.

## Guarded-writer offline binding

The exact V96 package is now bound to the proven V88 Gate C writer logic
without enabling an execution path:

```text
V96 guarded-writer offline validation: PASS
Checks: 10/10 passed
Binding SHA-256: 35CD3B93E016EA57AD8D5668A7B7DCCFEC84238F237EEC90C4FC6F3417494176
Manifest SHA-256: 94040AB34AD2ED189901A3C4E76ACC6624B95E493D654A0398D5ECA19D14713E
Source writer SHA-256: 7AB27A426F8755090CE5AC2A024ECB2CD0198F855A52B54F95646C2550CB2486
Execution enabled: false
Device accessed: false
```

The binding reuses the proven single-process writer source by exact hash and
changes only its locked package, external member manifest, and scatter
identity. Two signed-app offline preflights were identical. Simulated BROM
strategy construction kept the exact 12-write order with PRELOADER last,
performed no whole-USER erase, and converted the verified original
`PROTECT_F`, `PROTECT_S`, `SECCFG`, and `EXPDB` reset list to an empty list.

Fail-closed tests passed for a wrong package hash, wrong package path, unarmed
strategy, wrong order, wrong CID, changed original reset set, and a tampered
post-extraction payload. The binding exposes only `--offline`; `--execute` is
rejected and no launcher exists.

## Execution wrapper and launcher offline gate

The execution-capable wrapper and launcher now exist outside the repository
worktree beside the proven Gate C tooling:

```text
../y2-rbox-toolchains/run_y2_v96_guarded_flash.py
SHA-256: F79DF24647894627D17FB20432ACDE4EB7A4BB124CA1691F1734F0A48BD9D09F

../y2-rbox-toolchains/Launch Y2 V96 Guarded Flash.command
SHA-256: 06FDF62C5118443DA2FBBAC304B00DE2FC22BD19B3AE076388CE747468842677

validation: 10/10 passed
physical execution started: false
device accessed: false
```

The wrapper verifies the offline-binding, package, and member-manifest hashes,
requires the exact approval token before revalidating the complete plan, and
then delegates only to the proven in-process writer. Missing/wrong tokens and
plan drift fail before delegation. The successful delegation test replaced
the real writer with a counter-only mock.

The launcher pins the wrapper and package hashes, rejects competing writer or
updater processes and any pre-attached MediaTek device, runs the signed offline
preflight before displaying its warnings, and requires both `[Y/N]` and the
exact `FLASH V96` phrase. Its real offline path was run once with an automatic
`N`; it reported `Stopped without device access.` and exited successfully.

The Mac development preflight remains 27/27 passed. `git diff --check` passes
for both the parent repository and Rockbox submodule.

## Boundary

The V96 APK, system image, and full firmware payload were built entirely
offline in the locked `y2-legacy-android:20260804` container. No Mac ROM was
built. No updater, writer, device connection, flash, erase, format, reset, or
other Y2 operation occurred. V95 remains installed and the powered-off Y2
still contains the microSD.

The next separately approved action is to start the guarded launcher and stop
at its waiting prompt while the Y2 remains disconnected. Connecting the Y2 or
starting a write still requires explicit physical-session approval. The
ordinary updater path remains forbidden.
