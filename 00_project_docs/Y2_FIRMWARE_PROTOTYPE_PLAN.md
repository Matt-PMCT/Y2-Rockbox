# Y2 Firmware Prototype Plan

This is an offline planning artifact. It does not build, flash, mount, or write firmware images.

## Safety Position

- Keep preloader, MBR, EBR1, lk, boot, recovery, and secro unchanged for initial prototypes.
- Do not build a flashable modified package until a read-only physical backup exists.
- First firmware prototype should prove app launch behavior before attempting dual boot.

## Available Artifacts

- Probe APK exists: `True` size `12698`
- Rockbox APK exists: `True` size `3857419`
- Rockbox ZIP exists: `True` entries `200`
- Rockbox ZIP has `.rockbox/`: `True`

## Prototype Variants

| ID | Name | Changed files | Risk | Status |
| --- | --- | --- | --- | --- |
| `A` | Stock package verifier | `none` | `low-offline` | `available-now` |
| `B` | Probe system-app prototype | `system.img` | `medium-firmware-write-later` | `offline-prototype-validated` |
| `C` | Rockbox app/resources prototype | `system.img, userdata.img` | `medium-high-firmware-write-later` | `deferred` |
| `D` | Button-selection prototype | `system.img` | `high-deferred` | `research-only` |

## Variant Details

### A - Stock package verifier

Keep official stock package unchanged and verify restore inputs.

- Changed partitions: `none`
- Changed files: `none`
- Status: `available-now`

### B - Probe system-app prototype

Add the harmless probe APK as a system app to prove app launch/key/storage behavior without Rockbox.

- Changed partitions: `ANDROID`
- Changed files: `system.img`
- Status: `offline-prototype-validated`
- Candidate additions: `/system/app/Y2Probe.apk`
- Verified offline: `debugfs inserted probe.apk into a disposable raw ext4 copy, dumped APK hash matched the source, read-only e2fsck completed without repair, raw-to-sparse-to-raw round-trip matched byte-for-byte, prototype payload validates with only system.img changed`
- Still blocked by: `read-only physical backup not completed, probe prototype not tested on device`

### C - Rockbox app/resources prototype

Add Y2-safe Rockbox APK and .rockbox resources while preserving stock launcher and boot chain.

- Changed partitions: `ANDROID, USRDATA`
- Changed files: `system.img, userdata.img`
- Status: `deferred`
- Candidate additions: `/system/app/Rockbox.apk, /data/media/0/.rockbox/`
- Still blocked by: `probe prototype not tested, read-only physical backup not completed, userdata layout not verified`

### D - Button-selection prototype

Choose stock/Rockbox mode from a hardware button at startup.

- Changed partitions: `ANDROID`
- Changed files: `system.img`
- Status: `research-only`
- Candidate approach: Android-level launcher/init service first; avoid lk/boot changes unless proven necessary.
- Still blocked by: `Rockbox app/resources prototype not tested, startup key state path not identified, recovery not proven`

## Next Gate

`read-only physical backup and restore confidence before any firmware write`

Before any device write is considered, complete an MBR/EBR-aware read-only physical backup and prove restore confidence on this exact device.

Current offline gate result:

- Raw ext4 insertion: passed.
- Sparse `system.img` recreation: passed on disposable images.
- Flashable modified package: offline prototype folder built; not approved for flashing.
