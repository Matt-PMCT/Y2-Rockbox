# Safety Rules

This project must preserve the Innioasis Y2 stock firmware until recovery and backup are proven.

## Forbidden Without Explicit Approval and Verified Recovery

- Do not flash the device.
- Do not erase partitions.
- Do not format partitions.
- Do not unlock the bootloader.
- Do not write to the Y2 eMMC.
- Do not run Y1 installers, Y1 updaters, or Y1 ROMs on the Y2.
- Do not write to `/proc/tpd_keys_enable` on the real device.
- Do not assume Y1 firmware packages are compatible with Y2.
- Do not let an upstream-version check download firmware, update source,
  change a locked profile, build, package, or flash automatically.
- Do not edit an existing locked build profile. Create a new profile ID for
  every stock, Rockbox, or SPYCE integration change.
- Do not flash V93 or any later experimental build until the physical readback,
  Mac stock restore, V88 reinstall, and repeated Mac stock restore in
  `Y2_MAC_STOCK_RECOVERY_GATE_20260804.md` have passed.

## Allowed Safe Work

- Offline firmware file analysis.
- Decompiled APK analysis.
- Rockbox source comparison.
- Patch drafting.
- Harmless Android app builds.
- Read-only MTKClient exploration only after checking the command.
- Documentation updates.
- Report-only checks of authoritative upstream pages and Git references.

## Current Safe Strategy

Use the official Y2 firmware package and stock launcher decompile as references. Build toward an Android-hosted Rockbox APK or launcher path. Do not modify the real device until backup/recovery and installation paths are understood.

The 2026-08-06 complete protected-range readback supersedes the assumption that
V94/V95 left `PROTECT_F`, `PROTECT_S`, and `EXPDB` zeroed. Their current live
data is structurally intact and must not be overwritten by the older backup.
The updater logs still prove the unsafe cleanup path was scheduled, so this
does not authorize the ordinary updater UI or any future unguarded full write.

## Device-Specific Warning

The official Innioasis Y2 updater should be treated as recovery-only because it formats/updates once started. Do not run it casually.
