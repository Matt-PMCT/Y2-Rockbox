# Beta V2.5 V11 corrected native-readiness physical handoff

Date: 2026-09-13 (Australia/Sydney)

Status: local physical-test candidate only. Publication remains blocked.

## Scope

Beta V2.5 remains the accepted Beta V2 Rockbox baseline paired with the
official Innioasis Stock UI 3.2.0 system. FM radio work is deferred to V3.
The V11 payload delta from frozen Stage1 V7 is limited to the route and
presentation scripts in `boot.img` and `recovery.img`.

## Proven first-boot diagnosis

The V8 clean-install capture reports `PackageManager: No settings file;
creating initial state`. Android then scans the stock system packages and
runs 79 first-time dex optimizations. That reconciliation accounts for about
41 seconds before HOME can run. Rockbox's own dex optimization takes only
about 0.2 seconds. This proves the long clean boot was caused by a genuinely
uninitialized Android data partition, not residual Rockbox files.

V8 made the result worse by changing live Rockbox components with `pm enable`,
which killed and restarted the foreground package three times, and by allowing
a blind timed presentation release. V9 removed those faults. Its next cold
boot authenticated the route at 15.7 seconds, published the title at 19.0
seconds, completed supervision at 26.7 seconds, and physically reached a
responsive Rockbox root in about 27 seconds.

## V10 failure and V11 correction

V10 failed closed on the physical Y2: its animation remained foreground past
70 seconds and neither the title nor Rockbox root appeared. The cause is
deterministic. V10 concatenated the outputs of two `service check` commands
and attempted to match `package: found` directly adjacent to `activity:
found`. The real output contains a second `Service` prefix between those
fragments, so the combined pattern could never succeed and the presentation
gate could never open.

V11 tests package and activity readiness independently, requiring both flags
before dispatch. Its validator explicitly rejects the broken V10 combined
predicate. The presentation gate remains fail-closed if authenticated title
evidence never appears; an indefinite animation is therefore diagnostic, not
a timer-based route release.

## Retained route hardening

- Replace repeated Java `pm path` readiness probes with native Binder
  discovery using `service check package` and `service check activity`.
- Never mutate an `org.rockbox` component on Rockbox/settings startup.
- Allow a five-second stable `sys.boot_completed` grace before the maximum
  one final-framework reassert.
- Require a current-boot authenticated native title record; retain no blind
  timer release.
- Allow one bounded SurfaceFlinger commit beat after title authentication.
- Move Stock component isolation seven seconds beyond title release and
  persist successful isolation, keeping later boots off the title-to-root
  critical path.
- Export both `latest` and boot-ID-specific route/presentation logs to internal
  shared storage, so a successful later boot cannot overwrite failed-boot
  evidence.

## Locked candidate

Package:

`build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v11-corrected-native-readiness-TEST-ONLY.zip`

SHA-256:

`21356df3187c0b814ebdf5375f9fcec9557ecb579ec6202248f4874d39159206`

The archive has eight top-level members and exactly five enabled write
targets: UBOOT, BOOTIMG, RECOVERY, LOGO, ANDROID. It contains no preloader,
MBR/EBR, cache, userdata, FAT, or formatting payload. Offline validation passes
47/47 checks. A deterministic rebuild reproduced the archive and writer
manifest hashes byte-for-byte. The guarded writer is hash-bound to this exact
archive and plans
five writes plus full readback without whole-USER erase.

## Updater CE boundary

The standalone macOS updater's generic legacy verifier cannot safely complete
this Class-A five-target archive: it incorrectly requires a written MBR/EBR
after completing the five safe writes. Adding or enabling partition-table
payloads would violate the Class-A safety contract. The final public archive
must remain five-target and be hash-routed through Updater CE's guarded Y2
Class-A path, where MBR/EBR are proved unchanged and all five written targets
receive full readback verification.

## Next physical gate

1. Flash the exact V11 candidate with the guarded local writer.
2. Cold boot with no MicroSD installed.
3. Confirm Spyce static logo and first haptic appear promptly.
4. Confirm animation begins at the accepted Beta V2 timing and shows no upper
   artifacts or late glitch.
5. Confirm the Rockbox title is visible and responsive root is reached near
   the established 27-28 second primed-data baseline.
6. Confirm screen timeout, centre wake, and power sleep.
7. Enable USB, capture both boot-ID-specific V11 logs, then turn USB off and
   confirm Rockbox returns cleanly.

An intentionally blank userdata test is a separate recovery qualification:
its one-time Stock 3.2 package/dex initialization may extend the first boot,
but it must remain visually clean and its next cold boot must meet the normal
Beta V2 timing gate.

Do not publish, create a GitHub release, update the public manifest, or create
`rom_y2.zip` until physical and cross-platform gates pass.
