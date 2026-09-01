# P17 Centre Context V1 Physical Test Handoff

Date: 2026-09-01

Status: **PHYSICALLY PASSED AND ACCEPTED**

## Exact candidate

- Package: `beta2-p17-centre-context-v1-test.zip`
- Bytes: `362,410,130`
- SHA-256:
  `B9F0A4459B3C3DE0E9F5A6C99EC2F3246492EA065E43FF5996A5BEB0777D026E`
- Build parent: `7E50B1A8FAABC810669B0753282A89206371D20B`
- Validation/writer commit: `B232BBE368866690B8AE5FE3CA7B97F6CF8D955A`
- Rockbox submodule: `5073CC9D380F8D01016ACE6DCEEA89E0684038C1`
- APK SHA-256:
  `B4A1F9D63436C716DFBB11338BFE427ACBC4A4317AFB7241C1F30DD0E3315B08`
- Sparse `system.img` SHA-256:
  `3C2370134A533389DBA76B6E26EDA1D6296A695E73969492A2FC0530014983DE`
- Raw ANDROID full-readback SHA-256:
  `805ED8A23E1DF13867C5EE789117CA90C6680779D20DD8884AD413DDD98FB00C`

The APK and complete package were each built twice and compared byte-for-byte.

## Bounded change

The package differs from physically accepted P15/P16 only at `system.img`.
An independent complete extracted-filesystem comparison limits that image delta
to `/system/app/Rockbox.apk`. The external native core and complete Rockbox
resource archive are byte-identical to accepted runtime. The APK advances from
version code 126 to 127 so Android 4.4 cannot retain stale compiled classes.

The correction preserves the accepted wake-only and short-Centre paths. At the
one-second Centre hold it emits the complete native down/repeat sequence needed
by the WPS prerequisite, consumes device-dependent Android repeat events, then
emits the matching release.

## Offline acceptance

- Now Playing/Centre focused validation: `18/18`.
- Hash-bound guarded writer: `5/5`.
- Navigation source contract: `13/13`.
- Centre-wake source regression: `12/12`.
- APK and package independent repeat builds: byte-identical.
- Preparation device access: none.
- Physical flash: passed all five full readbacks, `STEP:DONE`,
  `PROGRESS:100`, exit code `0`.
- Focused physical gate: passed completely.

The audited writer remains the proven five-target state-preserving path:
`UBOOT`, `BOOTIMG`, `RECOVERY`, `LOGO`, `ANDROID`. The first four payloads are
byte-identical to accepted P15/P16. It excludes PRELOADER, partition tables,
SEC_RO, CACHE, USRDATA and protected ranges, performs full readback of every
written target, and compares ANDROID to the pinned raw hash above.

## Completed physical sequence

1. Project owner explicitly approves flashing the exact package hash above.
2. Power the Y2 fully off and leave it unplugged.
3. Start the guarded writer in wait-for-device mode.
4. Connect the powered-off Y2 only when requested.
5. Require identity/table probes, five writes, five full readbacks,
   `STEP:DONE`, `PROGRESS:100`, and exit code 0.
6. Unplug and cold boot Rockbox.

## Focused physical gate

1. Confirm clean no-button boot and responsive Rockbox root under 30 seconds.
2. Start a known track and open Now Playing.
3. Short Centre toggles play/pause exactly once.
4. Hold Centre for at least one second: the standard context menu opens once,
   includes Bookmarks, and release does not activate a menu item.
5. Short Power sleeps while audio continues; one short Centre wakes directly
   to Now Playing without select-through.
6. Short Back/Menu returns to root; long Back/Menu returns to the previous
   Database browsing context.

All six focused checks passed on 2026-09-01. The final no-button cold boot
reached clean responsive Rockbox root in 28 seconds with no artifacts. This
candidate is accepted as the Beta V2 runtime.
