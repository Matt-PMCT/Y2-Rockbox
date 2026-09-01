# P17 Final Release Evidence

Date: 2026-09-01

Result: **long-Centre physical failure; prior exact candidate superseded and
focused runtime repair in progress**

P17 Centre Context V1 is ready for exact physical testing at package SHA-256
`B9F0A4459B3C3DE0E9F5A6C99EC2F3246492EA065E43FF5996A5BEB0777D026E`.
Its APK and complete package each reproduced byte-identically twice. Complete
system comparison limits the runtime delta to `/system/app/Rockbox.apk`; the
native core and Rockbox resources remain exact accepted bytes. Focused checks
pass `18/18` and the hash-bound state-preserving writer passes `5/5`. No device
was accessed while preparing it.

## Exact final candidate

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

## Offline validation

`validate_y2_beta2_p17_final_release.py` passes `8/8`:

- current source and submodule boundary;
- exact output size and SHA-256;
- ZIP CRC and internal package-manifest integrity;
- deterministic second reconstruction;
- guarded-writer offline preflight;
- five-target state-preserving write and full-readback contract;
- exact P16 control-package identity; and
- exact-hash physical, protected-range and recovery evidence.

The validator records `device_accessed: false` and
`physical_execution_started: false`.

## Installation, recovery and preservation

P16 was the final installation of the exact P17 bytes. The guarded writer wrote
only UBOOT, BOOTIMG, RECOVERY, LOGO and ANDROID, performed complete readback of
all five targets, and excluded USERDATA, CACHE, PRELOADER and every protected
range. Immediate before/after protected snapshots compared byte-identically.
Private device-unique reports and hashes remain ignored and unpublished.

This final install retained the selected theme and settings, the Rockbox
database/media flow, known SD playback, saved route state and both USB storage
volumes. Together with the immutable write allowlist, this is the final-install
preservation proof; no additional reflash is needed to reproduce the already
installed package.

## Physical regression

The complete exact-package P16 matrix passed clean Rockbox and Stock boots,
both USB lifecycles, playback and controls, sleep/wake, three consecutive Boot
Settings cold boots, and saved Stock/Rockbox dispatch. A final P17 no-button
cold boot again reached clean responsive Rockbox root in 28 seconds with no
artifacts.

Long Centre from Now Playing failed: no context menu opened. Source diagnosis
found that the Android framebuffer emitted Centre repeat without the plain
Centre-down event required by the WPS mapping. The focused repair emits a
complete down/repeat/release sequence at the one-second hold while preserving
the accepted short-Centre and wake-only paths. Offline Now Playing navigation
passes `13/13`; Centre-wake source regression passes `12/12`. A newly hashed
package and physical retest remain required.

Final Centre-wake regression passed: audio continued through Power sleep and a
single short Centre press returned directly to Now Playing without activating
the highlighted control.

Final Back/Menu navigation passed: a short press from Now Playing returned
directly to the Rockbox root, and a long press returned to the previous
Database browsing context.

The known imperfect power-down animation remains explicitly deferred to Beta
V3. FM, branded PictureFlow missing-art artwork and adjacent-cover preload
polish are also existing Beta V3 deferrals and do not change this candidate.
