# Y2 Beta 2 P14 V5 Ready for Physical Test

Date: 2026-08-28

Branch: `beta2/01-boot-feedback-presentation-final`

Status: **Physically rejected.** P14 V1–V5 are rejected. V5 ran the native
animation for more than two minutes without launching Rockbox and was stopped
with the pinhole reset. Use the separately documented V6 candidate only.

## V5 physical failure evidence

The root route script completed its nonblocking HOME dispatch at uptime
18.65 seconds. Android then created Firmware Home, authenticated the Rockbox
route, and committed the new route session. A storage broadcast in the
separate `:route` process had already cached `route=unset`, however. The route
service logged `onStartCommand` at uptime 18.715 and produced no launch,
authorization, native-core, title, or root event afterward.

V5 silently rejected the service start because Android 4.4's cross-process
SharedPreferences view was stale. No code remained to launch Rockbox, while
the native animation gate correctly continued waiting. The empty presentation
export is consistent with the pinhole reset interrupting its final copy and is
not used as evidence that the guard never ran.

## Physical pass criteria

1. Responsive Rockbox root appears in under 30 seconds from Power.
2. The visible order is SPYCE animation, Rockbox title for about one second,
   then a clean Rockbox root.
3. No dim animation, black handoff screen, frozen animation, title remnants,
   upper-right artifacts, extra haptic, Android popup, or restart loop.
4. Root navigation works immediately.
5. Short Power sleeps and wakes Rockbox, and automatic timeout sleep works.
6. Saved time/date, database, theme, wheel setting, and user media remain intact.

## V4 root causes addressed

- Removed the 33.834-second synchronous `am start -W` launch wait.
- Replaced binder-only readiness with a bounded real `pm path` readiness check.
- Moved every Rockbox component repair before one nonblocking authenticated
  HOME dispatch; nothing mutates the Rockbox package after launch.
- Bound title and root readiness to the current Android boot ID.
- Replaced the one-second provider timeout with a bounded query that can observe
  the real title/root result.
- Added a 45-second boot-only bright wake lock, released at handoff, so Android
  cannot dim the native animation while Rockbox is starting.
- Clears the native title backing framebuffer without posting a black frame
  before the root menu draws.
- Keeps HOME from turning the panel back on after root; the SCREEN_ON receiver
  only restores the already-running singleTask Rockbox activity on a real wake.
- Replaced the V4 12-write flash with the proven five-target state-preserving
  Download Only layout. CACHE, USRDATA, PRELOADER and partition tables are not
  written.

## Exact candidate

- Package:
  `build-intermediates/beta2-p14-boot-presentation-v5-p12-base-test.zip`
- Package SHA-256:
  `48EFD12D0AFE50F22A900878CD99A7967C371EBBB61EEE3E87905A9014655147`
- APK SHA-256:
  `E99D0455801BC884FFE626070A0B2A8CB36C77F0023AF5BBDE52CE298B01125A`
- Scatter SHA-256:
  `DC2F0769ED4697FE16846FAB092A2D7FD91F6EA117957C9EC4B8EF5ECA83E658`
- Raw Android image SHA-256:
  `4C43651A837D3C5FD37924C7B38A3B2DC2FA7A6405983CE623E5C970D41695C2`
- Package-member manifest SHA-256:
  `BAEF4A7812B58BA345FAD2B1C59E6141312943DA994189CDC1B6EA2389AFAB8C`

The APK hash matched the earlier clean build. Two complete post-commit package
builds were byte-identical. Focused firmware validation passes `22/22` and the
guarded-writer validation passes `7/7`.

## Flash safety contract

The physical writer accepts only the exact Y2 MT6582/eMMC identity. It writes,
in order, `UBOOT`, `BOOTIMG`, `RECOVERY`, `LOGO`, and `ANDROID`. It performs no
whole-user erase, no auxiliary reset, and no PRELOADER, MBR, EBR, SEC_RO, CACHE,
or USRDATA write. Before writing, it verifies the existing MBR/EBR1/EBR2 bytes.
After writing, it performs and hashes a full readback of all five targets,
including all 859,832,320 bytes of the raw Android filesystem.

No confirmation phrase is part of this workflow. Execution remains disarmed
until the powered-off Y2 is physically connected at the test boundary.
