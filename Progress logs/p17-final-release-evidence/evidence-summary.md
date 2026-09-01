# P17 Final Release Evidence

Date: 2026-09-01

Result: **physical pass; corrected P17 candidate accepted for Beta V2**

P17 Centre Context V1 passed exact physical testing at package SHA-256
`B9F0A4459B3C3DE0E9F5A6C99EC2F3246492EA065E43FF5996A5BEB0777D026E`.
Its APK and complete package each reproduced byte-identically twice. Complete
system comparison limits the runtime delta to `/system/app/Rockbox.apk`; the
native core and Rockbox resources remain exact accepted bytes. Focused checks
pass `18/18` and the hash-bound state-preserving writer passes `5/5`.

## Superseded pre-fix candidate

- Candidate: `beta2-p17-final-release-candidate.zip`
- Size: 362,416,571 bytes
- SHA-256:
  `D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5`
- Physically accepted package with identical bytes: P15 V3, reinstalled and
  fully regressed by P16 V2.
- P17 reconstructed the package twice from the locked P15 V2 predecessor and
  the accepted deterministic guard delta. Both outputs were byte-identical to
  each other and to the physically accepted package.

The release-facing filename was an outer rename only, but this candidate is no
longer releasable: the final long-Centre regression failed and requires an APK
runtime change. Its earlier physical evidence remains valid historical evidence
for unchanged behavior, not acceptance of the corrected release candidate.

## Exact accepted candidate

- Candidate: `beta2-p17-centre-context-v1-test.zip`
- Size: 362,410,130 bytes
- SHA-256:
  `B9F0A4459B3C3DE0E9F5A6C99EC2F3246492EA065E43FF5996A5BEB0777D026E`
- APK SHA-256:
  `B4A1F9D63436C716DFBB11338BFE427ACBC4A4317AFB7241C1F30DD0E3315B08`
- Sparse `system.img` SHA-256:
  `3C2370134A533389DBA76B6E26EDA1D6296A695E73969492A2FC0530014983DE`
- Raw ANDROID SHA-256:
  `805ED8A23E1DF13867C5EE789117CA90C6680779D20DD8884AD413DDD98FB00C`

## Offline validation

`validate_y2_beta2_p17_final_release.py` passes `10/10`:

- current source and submodule boundary;
- accepted final baseline lock;
- exact output size and SHA-256;
- ZIP CRC and internal package-manifest integrity;
- focused corrected-runtime validation `18/18`;
- deterministic guarded-writer preflight and five-target full-readback
  contract;
- exact-hash flash-log and focused physical acceptance evidence;
- exact P16 protected-state/recovery evidence; and
- byte-identical Updater CE repeat builds bound to the physical ANDROID hash.

The validator records `device_accessed: false` and
`physical_execution_started: false`.

## Installation, recovery and preservation

P17 was the final installation of the exact accepted bytes. The guarded writer wrote
only UBOOT, BOOTIMG, RECOVERY, LOGO and ANDROID, performed complete readback of
all five targets, and excluded USERDATA, CACHE, PRELOADER and every protected
range. Immediate before/after protected snapshots compared byte-identically.
Private device-unique reports and hashes remain ignored and unpublished.

P16 had already proved the selected theme and settings, Rockbox database/media
flow, known SD playback, saved route state and both USB storage volumes. P17
preserved their backing partitions and changed only the Rockbox APK in system;
known SD playback and Database navigation passed after installation. Together
with the immutable write allowlist, this is the final-install preservation
proof.

## Physical regression

The complete exact-package P16 matrix passed clean Rockbox and Stock boots,
both USB lifecycles, playback and controls, sleep/wake, three consecutive Boot
Settings cold boots, and saved Stock/Rockbox dispatch. A final P17 no-button
cold boot again reached clean responsive Rockbox root in 28 seconds with no
artifacts.

The corrected package was installed through the exact hash-bound guarded
writer. Exact Y2/eMMC identity and partition-table probes passed. UBOOT,
BOOTIMG, RECOVERY, LOGO and ANDROID all wrote successfully and passed complete
readback. ANDROID matched the pinned raw SHA-256
`805ED8A23E1DF13867C5EE789117CA90C6680779D20DD8884AD413DDD98FB00C`.
The writer exited `0` after `STEP:DONE` and `PROGRESS:100`.

Flash log SHA-256:
`988878D232894558A84FE471E711F3547F79D81FCBF081DFB857DFEAA4333247`.

The final focused physical gate passed:

- a cold no-button boot reached clean responsive Rockbox root in 28 seconds
  with no artifacts;
- short Centre paused and resumed exactly once;
- a one-second Centre hold opened the standard context menu once, displayed
  `Bookmarks`, and release did not activate the highlighted item;
- short Power slept while audio continued and short Centre woke directly to
  Now Playing without pause, selection or select-through;
- short Back from Now Playing returned to Rockbox root; and
- long Back from Now Playing returned to the previous Database context.

The original long-Centre failure was caused by Android emitting Centre repeat
without the plain Centre-down prerequisite required by the WPS mapping. The
accepted repair emits a complete down/repeat/release sequence while preserving
the accepted short-Centre and wake-only paths. Offline Now Playing navigation
passes `13/13`; Centre-wake source regression passes `12/12`.

The P15 and P16 complete route, USB, rollback, recovery and protected-state
evidence remains applicable because the only P17 filesystem change is the
Rockbox APK, whose native core and resources are byte-identical. The P17 writer
preserved CACHE, USRDATA, PRELOADER, partition tables and protected ranges.

## Public package derivation

The previous-release-compatible sparse package is the exact physically
accepted candidate above. The canonical Updater CE `rom_y2.zip` was derived
twice from those exact bytes and compared byte-for-byte:

- size: 370,911,657 bytes;
- SHA-256:
  `22195AB5EF775585D73929C05B2FED28BB497C150705A91CC484A02308EB2A46`;
- members: 57; and
- raw `system.img` SHA-256:
  `805ED8A23E1DF13867C5EE789117CA90C6680779D20DD8884AD413DDD98FB00C`,
  identical to the complete physical ANDROID readback.

The known imperfect power-down animation remains explicitly deferred to Beta
V3. FM, branded PictureFlow missing-art artwork and adjacent-cover preload
polish are also existing Beta V3 deferrals and do not change this candidate.
