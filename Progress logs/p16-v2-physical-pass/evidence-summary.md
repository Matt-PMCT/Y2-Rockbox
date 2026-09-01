# P16 V2 Physical Pass — Stock Rollback and Accepted-Runtime Recovery

Date: 2026-09-01

Result: **physical pass; P16 accepted for Beta V2**

## Identity

- Accepted `main`: `f24999288f5d6968a2d49747a7395258fe54afdd`
- P16 V2 control package:
  `build-intermediates/beta2-p16-stock-rollback-recovery-v2-control-test.zip`
- P16 V2 SHA-256:
  `52C3B0A6C18F64505266A91340F3DACC08140C801AD69C33575996BE7FB2D6BC`
- Exact accepted P15 runtime package:
  `beta2-p15-stock-overlay-regression-v3-active-usb-suppression-test.zip`
- Accepted P15 SHA-256:
  `D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5`
- Final focused validation rerun: `PASS 16/16`, `device_accessed: false`.

## Guarded writer and protected-state proof

- The official Stock 3.1.7 rollback wrote and verified its exact 12-target
  allowlist. Its immediate pre/post protected snapshots compared
  byte-identically before Stock was booted.
- The isolated accepted-runtime reinstall wrote only UBOOT, BOOTIMG, RECOVERY,
  LOGO and ANDROID. Exact Y2/eMMC identity and MBR/EBR probes passed.
- Full readback passed for all five targets. The 820 MiB ANDROID readback
  matched the accepted image, and the writer completed with `STEP:DONE`,
  `PROGRESS:100` and exit code 0.
- With no intervening boot, the immediate post-writer read-only capture compared
  directly with its immediate pre-writer baseline. The comparator exited 0
  with `pass-byte-identical-protected-ranges`.
- `PROTECT_F`, `PROTECT_S`, `EXPDB`, MBR, EBR1, EBR2, the pre-protected sentinel
  and SECCFG were byte-identical. The runtime-dependent ANDROID head was
  deliberately excluded from immutable comparison.
- Private reports and device-unique hashes remain only under ignored
  `local-inputs`; none are reproduced or published here.

## Post-capture hardware boundary

The read-only BROM capture intentionally performs no reset and leaves the Y2 in
the MediaTek DA/loader session. An attempted Power boot directly from that
session was not a valid cold-boot gate: it showed a transient upper artifact,
could not sleep and did not enumerate USB. The cable was removed and one
physical pinhole reset established the required powered-off hardware boundary.
The actual cold-boot regression then passed completely. Future protected-read
workflows must include this explicit post-capture pinhole reset before any
runtime test.

## Final accepted-runtime physical regression

### No-button Rockbox and playback

- No-button cold boot reached a clean, responsive Rockbox root in 28 seconds.
- The accepted animation and title remained artifact-free.
- Root navigation, automatic timeout sleep, Power sleep, Centre wake and Power
  wake passed.
- SD playback through the speaker, Play/Pause, Next, volume and long-hold
  volume track skip passed.

### Rockbox USB

- USB Storage appeared exactly once with no upper artifact.
- Active storage remained clean; both `SD_CARD` and internal `NO NAME` mounted
  on macOS and were safely ejected.
- Disable returned immediately to clean Rockbox. The cable-attached wait,
  unplug, five-second reconnect and second unplug were all clean, with no popup,
  black screen, artifact or foreground regression.

### Stock isolation

- Volume-Up cold boot reached clean, responsive Stock with no Rockbox
  interference.
- Stock USB entry and active storage remained artifact-free. Both Mac volumes
  mounted and were safely ejected.
- Disable produced the normal media-scan popup and clean Stock return; unplug
  remained clean.

### Boot Settings and saved routes

- Three consecutive powered-off Volume-Down boots reached Boot Settings with
  no loop or pinhole recovery.
- Selection movement was clean. Saving Stock restarted into responsive Stock.
- Re-entering Boot Settings, saving Rockbox and restarting reached responsive
  Rockbox.
- Final Power/Centre/Power sleep-wake passed, and Rockbox remains the saved
  normal route.

The previously accepted imperfect final power-down animation was observed
again. It remains explicitly deferred to Beta V3 and does not reopen Beta V2.

## Disposition

P16 is passed and may be merged. P17 final reproducibility, safety and release
evidence may now begin. No P17 result is implied by this P16 acceptance.
