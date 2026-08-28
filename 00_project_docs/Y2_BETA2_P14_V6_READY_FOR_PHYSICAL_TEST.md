# Y2 Beta 2 P14 V6 Ready for Physical Test

Date: 2026-08-29

Branch: `beta2/01-boot-feedback-presentation-final`

Status: Ready for physical test. P14 V1–V5 are rejected. V6 is an internal
test build, not a Beta release, and remains unaccepted until the physical gate
passes.

## What V6 fixes

V5's shell dispatched Rockbox at about 18.65 seconds, but the isolated Android
route process had cached `route=unset` and silently rejected the launch. V6
passes the already-authenticated route and current boot ID directly into that
non-exported service, refreshes the route session in the receiving process, and
logs any rejection. A two-second Firmware Home watchdog performs one
boot-authorized fallback launch only when the service has not authorized
Rockbox, preventing an endless animation with no launch owner.

## Physical pass criteria

1. Responsive Rockbox root appears in under 30 seconds from Power.
2. Visible order is SPYCE animation, complete Rockbox title for about one
   second, then a clean Rockbox root.
3. No dim animation, black handoff, frozen/glitched animation, title remnants,
   upper-right artifacts, extra haptic, Android popup, or restart loop.
4. Root navigation works immediately.
5. Short Power sleeps and wakes Rockbox; automatic timeout sleep works.
6. Saved time/date, database, MacClassic Dark theme, wheel setting, and user
   media remain intact.

## Exact candidate

- Package: `build-intermediates/beta2-p14-boot-presentation-v6-p12-base-test.zip`
- Package SHA-256: `59449B90B05DE4B99344C9F0522C781EB23EF6A9180B549300B700B3A057960F`
- APK SHA-256: `E265377262D86B6DB22D1C39C0C752B63ECE26B9CF912016B54FDCC69ED273B8`
- Scatter SHA-256: `DC2F0769ED4697FE16846FAB092A2D7FD91F6EA117957C9EC4B8EF5ECA83E658`
- Raw Android SHA-256: `EFDD346F4D2BD1E64EFA875A3A7619D49C58A88FF05B33B42CC19C579D1702DC`
- Package-member manifest SHA-256: `CBAA6D518479A17DA87BAE1427277A51D8398A71CAB44A243BA3E1364F04B6A0`

Focused validation passes `24/24`; the hash-bound state-preserving writer
passes `7/7`. The writer targets only `UBOOT`, `BOOTIMG`, `RECOVERY`, `LOGO`,
and `ANDROID`, verifies the existing partition tables, and performs full
post-write readback. PRELOADER, partition tables, protected ranges, CACHE, and
USRDATA are not written.

No confirmation phrase is used. The physical writer remains disarmed until the
powered-off Y2 is connected at the test boundary.
