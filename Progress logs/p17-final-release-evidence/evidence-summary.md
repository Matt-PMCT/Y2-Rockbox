# P17 Final Release Evidence

Date: 2026-09-01

Result: **exact final candidate reproduced and validated; focused final input
regression in progress**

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

The release-facing filename is an outer rename only. The package bytes remain
exactly those physically accepted, so the immutable hash and all physical
evidence stay valid.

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

Focused final checks still to record:

- Centre wake during playback, with uninterrupted audio and no select-through;
- short Back/Menu from Now Playing to Rockbox root;
- long Back/Menu from Now Playing to the previous browsing context; and
- long Centre from Now Playing to the standard context menu including
  Bookmarks, while short Centre remains play/pause.

The known imperfect power-down animation remains explicitly deferred to Beta
V3. FM, branded PictureFlow missing-art artwork and adjacent-cover preload
polish are also existing Beta V3 deferrals and do not change this candidate.
