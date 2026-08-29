# Beta V2 Issue 01: Boot Feedback and Presentation

Active branch: `beta2/01-boot-feedback-presentation-final`

## 2026-08-29 P14 V8 physical pass

The project owner accepted the exact P14 V8 candidate after reviewing
`/Users/bryce/Downloads/IMG_3128.MOV`. Frame-by-frame review records:

- first visible SPYCE frame at 2.9 seconds;
- continuous motion beginning at 10.8 seconds;
- the complete Rockbox title from 25.8 through 27.9 seconds;
- a clean, responsive Rockbox root at 28.0 seconds.

The roughly 2.1-second visible title is longer than the one-second presentation
target, but it fulfils the readability intent and still preserves the hard
under-30-second root requirement. There is no panel-lit black gap after first
visible life, brightness change, animation freeze, restart, upper-right
artifact, or title contamination. The recording also proves immediate wheel
response at root and two successful short-Power sleep/wake cycles.

The returned SD evidence is bound to build
`beta2-p14-boot-presentation-v8` and boot ID
`0bbd0066-c54f-4921-8d44-7ba3bf6f25ad`. It records authenticated title
publication, an authenticated `rockbox-complete-final-title` presentation
release rather than a timeout/fail-open, native root readiness, and exactly one
Android-side one-shot destination haptic. The first-life haptic remains the
unchanged LK event. It also proves `rapidRockboxFailures=0`, an intact
MacClassic-Dark configuration, a complete ten-file database with no temporary
database, and preserved media/resources.

Evidence identities:

- video SHA-256:
  `2EF07F47F38CEF528CAFD17B8B925A24B3BBA27EC2007BD42B08FBFBCBD91439`;
- presentation log SHA-256:
  `7ADA6CEA10B05DCFF175823B6F3968ED4A88ED4FE1D1CD3E882C7CFA2B5560D1`;
- route log SHA-256:
  `77cea10b435d6d744c21bfbdfaaee05640a1b857a8ff359e26d06be6c265f925`;
- runtime marker SHA-256:
  `232B5254D00366655136B8762D419EA051AB7B79EC3E5A1891CF48BB5D930331`.

P14 is passed and approved for merge. V7 remains the documented rollback
benchmark; V8 is the accepted P14 result.

## 2026-08-29 P14 V7 benchmark accepted; V8 ready for physical test

The project owner accepted V7 as the rollback benchmark for stability and
timing, not as the completed P14 gate. Frame review of
`/Users/bryce/Downloads/IMG_3127.MOV` measures first visible SPYCE at about
2.73 seconds, motion beginning around 10.4 seconds, and a clean, responsive
Rockbox root around 26.48 seconds. The sequence has no dimming, freeze, black
gap, restart, title contamination, or upper-right artifact, and short-Power
sleep/wake works. The sole missing gate is a visibly readable Rockbox title.

The V7 SD chronology isolates that omission without changing the proven route:

- native final initialization begins at uptime 20.230 seconds;
- the first Rockbox framebuffer is ready at 20.472;
- the complete title is posted and published at 21.155;
- the authenticated presentation guard observes it around 22.37 and releases
  native animation at 22.39;
- Rockbox root is ready at 22.475 and the final haptic follows at 22.499.

The measured title-publication-to-animation-release delay is therefore about
1.235 seconds. V7 held the title for only 1.25 seconds total, leaving roughly
85 ms between animation release and root draw—too short to perceive.

V8 changes only that bounded native hold to 2.5 seconds. It deliberately does
not add a new process, readiness poll, HOME launch, wake lock, brightness owner,
or haptic. Using the measured V7 path, the title should remain visibly exposed
for about 1.265 seconds and clean root should appear around 27.73 seconds,
inside the 30-second gate.

The APK and complete five-target package were independently built twice and
were byte-identical. Focused validation passes `27/27`; the hash-bound writer
passes `7/7`. The accepted Integrity V3 evidence remains `20/20`. The writer
targets only `UBOOT`, `BOOTIMG`, `RECOVERY`, `LOGO`, and `ANDROID`, preserving
preloader, partition tables, protected regions, cache, userdata, and the
accepted P12 USB path. No device was accessed during build or validation.

Exact V8 candidate SHA-256:
`3FEB37A830A10B9677145B4282415F46A5017F475D69A6629E7848D0BE91E689`.

APK SHA-256:
`E76B3DB371F73B1AABAE57F1CE10C12065AE2E9055B13910AC1D9D7704352F88`.

Raw Android image SHA-256:
`D539B740039D5DA938098787A60FEF28B3609788A7EF60E1CAC4749BBDEA5DEB`.

Package-member manifest SHA-256:
`A65D866CDE6D04EC31C1D336085FAB6662CA0817B357080C1F8C7C9D49B3BF48`.

## 2026-08-29 P14 V6 rejected; V7 ready for physical test

The 73.872-second physical video `/Users/bryce/Downloads/IMG_3126.MOV`
rejects V6 overall. Its first visible SPYCE frame appears at about 4 seconds,
motion begins around 10 seconds, and the responsive Rockbox root appears around
58 seconds. Rockbox itself is functional and short-Power sleep/wake passes, but
the boot exceeds the 30-second gate, changes brightness during the animation,
emits three haptics instead of two, and never exposes the complete Rockbox title.

The current-boot SD chronology isolates the delay:

- package readiness succeeds at uptime 14.01 seconds;
- authenticated nonblocking Rockbox dispatch succeeds at 18.74–18.76 seconds;
- native title readiness is never recognized by the init presentation guard;
- the guard releases only through `rockbox-foreground-transport-fail-open` at
  uptime 53.10 seconds, matching the root transition in the video.

The app/provider path was alive, but the init-shell `/system/bin/content`
client did not receive Android 4.4's canonical runtime environment. It could
therefore launch without the framework context required to read the exported,
boot-ID-authenticated title mailbox. V7 corrects that exact boundary:

- the presentation guard exports the same canonical `BOOTCLASSPATH`,
  `BOOTCLASSPATH_EX`, `ANDROID_ROOT`, `ANDROID_DATA`, and `ANDROID_STORAGE`
  used by the proven route launcher before querying the provider;
- the guard records the query exit/result so a future transport miss is
  explicit rather than inferred from a late foreground fallback;
- the native animation is released by the current-boot title signal, allowing
  the already-posted title to remain visible for about one second before the
  clean root draw;
- the boot coordinator now uses `PARTIAL_WAKE_LOCK` only. The native animation
  remains the single brightness owner; Android can no longer raise the panel
  level when Rockbox launch begins;
- the only Android-side Rockbox boot vibration remains the existing one-shot
  root-ready haptic. Stock and Boot Settings retain their separate destination
  haptic without adding one to the Rockbox route.

The V7 APK and complete package were independently built twice and were
byte-identical. Focused candidate validation passes `26/26`; the exact
state-preserving writer passes `7/7`. The writer targets only `UBOOT`,
`BOOTIMG`, `RECOVERY`, `LOGO`, and `ANDROID`, preserving preloader, partition
tables, protected regions, cache, userdata, and the accepted P12 USB path. No
device was accessed during build or validation.

Exact V7 candidate SHA-256:
`6D498BABA0AE5A80229C0772AE5EC586553BB02DFBB80228EAE4376F718A999A`.

APK SHA-256:
`DFA0AAAB9F9AD9272CAE2900F3DE825221D431E6B2506418EAC9E0667630AE1A`.

Raw Android image SHA-256:
`B651B0CE0196E42BB062302FCB971B52A6A0627FCF968319F524C3F84AB2850F`.

Package-member manifest SHA-256:
`9922DDC1E60CA3BD71D315173DA4A724DE5679FFEF0A33C2C56FF2682A3972D4`.

## 2026-08-29 P14 V5 rejected; V6 closes the isolated-route race

V5 is physically rejected. Its animation ran for more than two minutes without
Rockbox and the operator stopped it with the pinhole reset. The SD chronology
proves the shell route was not stalled: it accepted nonblocking HOME dispatch
at uptime 18.65 seconds. Firmware Home authenticated Rockbox and committed the
session at 18.643–18.708. The already-running `:route` process had handled a
storage broadcast with `route=unset` at 18.677, then entered
`Y2RouteShieldService.onStartCommand` at 18.715 and emitted nothing further.

The exact failure is Android 4.4 cross-process SharedPreferences staleness. V5
silently compared the stale `unset` route with required `rockbox`, stopped the
service, and left no launch owner. The animation then waited indefinitely for a
title that could never be produced.

V6 fixes only that handoff class of failure while retaining the P12 feature
baseline and V5's five-target state-preserving writer:

- Firmware Home and the authenticated route receiver copy the selected route
  and current Linux boot ID into the non-exported service intent;
- `:route` validates that boot ID and establishes its own current session
  before launch validation;
- every mismatch now produces an explicit marker;
- if no Binder launch authorization exists after two seconds, Firmware Home
  performs one boot-bound singleTask Rockbox fallback instead of allowing an
  endless animation;
- the complete final Rockbox title remains for approximately one second before
  the clean root draw.

V6 focused validation passes `24/24`; its state-preserving writer passes `7/7`.
No device was accessed during those checks. The physical criteria remain:
responsive root under 30 seconds, SPYCE animation to a complete title to a
clean root, no dim/black/glitch/artifacts, immediate input, working short-Power
sleep/wake and timeout sleep, and intact user state.

Exact V6 candidate SHA-256:
`59449B90B05DE4B99344C9F0522C781EB23EF6A9180B549300B700B3A057960F`.

APK SHA-256:
`E265377262D86B6DB22D1C39C0C752B63ECE26B9CF912016B54FDCC69ED273B8`.

Raw Android image SHA-256:
`EFDD346F4D2BD1E64EFA875A3A7619D49C58A88FF05B33B42CC19C579D1702DC`.

Package-member manifest SHA-256:
`CBAA6D518479A17DA87BAE1427277A51D8398A71CAB44A243BA3E1364F04B6A0`.

## 2026-08-28 P14 V4 rejected; root causes and V5 boundary

The 76.475-second physical video `/Users/bryce/Downloads/IMG_3125.MOV`
rejects V4. Frame review measures first visible SPYCE at about 3.0 seconds,
motion beginning around 7.5 seconds, dimming at about 57 seconds, the complete
Rockbox title around 66.5 seconds, and a visually corrupt root around 68.5
seconds. The root retains title pixels. It accepts wheel input, but the first
Power sleep/wake test failed. V4 therefore fails duration, brightness,
continuous handoff, clean-root, and sleep/wake gates.

The three fresh SD files are readable and internally consistent:

- `y2_p14_v4_route_latest.txt`, SHA-256
  `89D03312BA8CA2E7A2C44F363EB140CA75F3D8DB53595D69119F2F4679A73508`;
- `y2_p14_v3_presentation_latest.txt`, SHA-256
  `A8D5FA4811A2C283B157701D01D3EF79F3BCF1A791922A7766DD233DD01FF590`;
- `y2_rockbox_v99_runtime_completion_marker.txt`, SHA-256
  `E398A8D84F17F83B2667A4B4F7AC8237BA14B93A215D2AE80013D2243151153`.

The evidence separates five faults:

1. V4 treats `service check package/activity` as command readiness. Its first
   three `pm enable` calls fail with `Could not access Package Manager`, and
   early `am` calls cannot connect to Activity Manager. The accepted
   `am start -W` then blocks for 33.834 seconds before Android reports the HOME
   window drawn. Route dispatch is not acknowledged until uptime 57.59.
2. The presentation guard cannot begin its provider gate until that blocking
   command returns. It then kills each Java `content query` after one second
   under startup load, misses Rockbox's valid title/root publications, and
   releases only through `rockbox-foreground-transport-fail-open` at uptime
   62.13. The handoff is therefore diagnostic, not authenticated.
3. No visible application window owns `FLAG_KEEP_SCREEN_ON` during the native
   animation. Android's screen timeout consequently dims the animation. A
   previously implemented, isolated `SCREEN_BRIGHT_WAKE_LOCK` at submodule
   commit `9444b7c175` directly addresses this fault; the broad candidate that
   later reverted it failed for a separate launch-gate change.
4. Native startup draws the title, waits 2.25 seconds, then enters the root
   menu without clearing the native backing framebuffer. The first root list
   draw is partial, while Android promotes every dirty update to the complete
   surface. Stale title pixels therefore survive into the root. Clearing only
   the backing buffer immediately before `root_menu()` allows the root draw to
   replace the title without posting an intermediate black frame.
5. The P14 V4 guarded writer rewrites all 12 targets, including `CACHE` and
   `USRDATA`. That erases the persisted date/time and forces Android's
   post-system-flash package reconciliation and dex work. The incorrect 2022
   clock is therefore not a P05 runtime regression. Historical V13/V17 writers
   instead wrote only `UBOOT`, `BOOTIMG`, `RECOVERY`, `LOGO`, and `ANDROID`,
   preserving state; V17 physically reached responsive root in 26 seconds.

The Power trace narrows the sleep/wake failure without pretending to prove more
than the marker contains. Android received `KEYCODE_POWER`, paused and stopped
Rockbox, then created/resumed Firmware Home. Rockbox never logged a subsequent
resume. The key itself therefore reached Android; the broken part is returning
from the HOME/screen-off lifecycle to the existing Rockbox task. V5 must add
explicit screen-state markers around the existing `SCREEN_ON` receiver and
make that receiver, rather than an unconditional HOME redispatch, the sole
post-root wake return path.

Under 30 seconds is achievable on an ordinary, state-preserving update/cold
boot; the hardware has already proved 24–26 seconds. It cannot be honestly
guaranteed on the first boot after deliberately rewriting SYSTEM, CACHE, and
USRDATA because Android 4.4 must rebuild package and dex state on that path.

V5 must not be built by incrementally patching V4's timing. Its constrained
design is:

1. Use a guarded five-target writer and preserve `CACHE`, `USRDATA`, partition
   tables, preloader, and protected ranges.
2. Wait for a real package command (`pm path org.rockbox` or an exact component
   query) to succeed before applying component policy. Apply that policy once.
3. Start the authenticated HOME router once with nonblocking `am start -n` and
   mark dispatch accepted immediately; do not wait for a window draw with
   `-W`, and do not mutate either application package on the critical path.
4. Keep the current boot-ID-authenticated provider mailbox, but query it only
   after the Rockbox process/provider is live and give the query a realistic
   bounded timeout. Title/root publication, not a foreground fail-open, owns
   native-animation release.
5. Hold a bounded boot-only bright wake lock from native-animation ownership
   through the title handoff, then release it before normal Rockbox operation.
6. Display the title for one second, clear the native backing framebuffer
   without posting it, draw root, then emit the final readiness haptic.
7. Make Firmware Home sleep-aware after root readiness: it must not use
   `TURN_SCREEN_ON` or redispatch merely because Power blanked the display;
   after a real wake it should return to the existing single-task Rockbox
   activity.

No V5 candidate exists yet. V4 remains rejected and must not be merged.

## 2026-08-28 P14 V3 rejected; V4 ready for physical test

The 92.408-second physical video `/Users/bryce/Downloads/IMG_3124.MOV`
rejects V3. Frame review measured the first visible SPYCE frame at about 3.0
seconds, motion starting around 10.5 seconds, the complete Rockbox title at
about 66.5 seconds, and a lit black surface beginning around 68.5 seconds and
remaining through the end of the recording. The complete title and its dwell
were visually correct, but Rockbox root never appeared. V3 therefore failed
the under-30-second, continuous-handoff, visible-root, and functional gates.

The SD runtime marker identifies the black surface as the existing crash
safety shield, not an animation-only gap. At roughly 73.6 seconds it records
`rapidRockboxFailures=2` and `relaunchBlocked=true`; Firmware Home then held the
black shield because two rapid Rockbox process losses had already occurred.

The decisive implementation fault was V3's post-dispatch component policy.
After acknowledged HOME launch, it ran `pm enable` against three components in
the already-running `org.rockbox` package. Android 4.4's `pm enable` calls
`setComponentEnabledSetting(..., flags=0)`; Package Manager can kill the
changed package because `DONT_KILL_APP` is absent. That behavior exactly
matches the two recorded process losses.

Official Android 4.4 references for this diagnosis:

- `pm enable` implementation:
  `https://android.googlesource.com/platform/frameworks/base/+/a8854b2b749482095315e79a568b6f7a1b071641/cmds/pm/src/com/android/commands/pm/Pm.java`;
- Package Manager component-change and kill behavior:
  `https://android.googlesource.com/platform/frameworks/base/+/c2af31f/services/java/com/android/server/PackageManagerService.java`;
- `DONT_KILL_APP` flag contract:
  `https://android.googlesource.com/platform/frameworks/base/+/c4858a2/core/java/android/content/pm/PackageManager.java`.

V4 retains V3's physically approved final native title implementation
byte-for-byte. It repairs all three Rockbox component states before HOME is
started, waits one supported Android 4.4 second for package-change handling to
settle, and only then performs the acknowledged launch. After dispatch, only
the separate Stock package may be changed; static validation proves there is
no post-launch `org.rockbox` mutation.

Exact twice-reproduced V4 candidate:

- package: `build-intermediates/beta2-p14-boot-presentation-v4-p12-base-test.zip`;
- bytes: `362408213`;
- SHA-256: `ADFE9551B2224D65CEB7EADF6BAFC70A4274DC700F96D455546EC43EF1B2C345`;
- APK SHA-256: `BB393731E6209F11F995F8D8870BDE43A5E5631ECC554AC85A71B684D4E3794B`;
- accepted P12 input SHA-256:
  `1127A6E7B9009EC31B37C080F914B5E433848CC7A579B926D7E4CB16AE1BC491`;
- runtime implementation commit: `0efcd8584092ab67bd04cb7376e78dace374c3a0`;
- Rockbox submodule commit: `15a52a9a92b746cea99fc50665428892b68c7f81`;
- focused validation: `26/26`;
- guarded writer validation: `7/7`;
- physical/device action during build and validation: none.

The physical gate is unchanged. V4 is ready for test only and is not passed or
mergeable until hardware proves a responsive Rockbox root in under 30 seconds,
the approved complete title, no black gap or artifact, exactly two haptics, and
working root input and sleep/wake.

## 2026-08-28 P14 V3 ready for physical test

P14 V2 is rejected. The 110.215-second physical video
`/Users/bryce/Downloads/IMG_3120.MOV` shows the SPYCE animation continuing
through the end of the recording, with multiple haptics and no Rockbox title or
root. Its SD route log records 646 nominal readiness attempts between uptime
4.52 and 65.24 seconds. The scripts used `toolbox usleep`, but Android 4.4's
official toolbox does not provide that command; each intended 500 ms delay
therefore returned immediately and turned startup into a tight loop of package
and provider queries. V2 also published title readiness from
`show_logo_boot()`, which upstream Rockbox calls before storage, settings, and
database initialization, rather than immediately before `root_menu()`.

V3 makes the launch and presentation paths truthful and bounded:

- every retry uses Android 4.4's supported one-second `toolbox sleep`;
- the route no longer performs repeated package dumps or writable-storage
  probes before dispatch, and an acknowledged Rockbox HOME frame is dispatched
  before noncritical component policy;
- the presentation guard issues at most one bounded provider query per second;
- Rockbox draws the complete title and publishes title readiness at the final
  pre-root point, after all initialization, then naturally enters root;
- root readiness can safely release presentation if the title transport is
  lost, so presentation cannot block a functional Rockbox launch;
- the root-ready haptic is one-shot per boot, while later root redraws still
  update route state without vibrating again;
- the Java animation loader now agrees with the packaged 39-frame animation.

Official implementation references used for the repair:

- Android 4.4 toolbox dispatcher and supported commands:
  `https://android.googlesource.com/platform/system/core/+/refs/tags/android-4.4_r1/toolbox/`;
- Android 4.4 integer sleep implementation:
  `https://android.googlesource.com/platform/system/core/+/refs/tags/android-4.4_r1/toolbox/sleep.c`;
- AOSP BootAnimation frame-boundary exit behavior:
  `https://android.googlesource.com/platform/frameworks/base/+/dd214a796f8b97070645226d6a61f8651f9e13a0/cmds/bootanimation/BootAnimation.cpp`;
- AOSP `content` provider command lifecycle:
  `https://android.googlesource.com/platform/frameworks/base/+/792926a/cmds/content/src/com/android/commands/content/Content.java`;
- AOSP acknowledged `am start -W` behavior:
  `https://android.googlesource.com/platform/frameworks/base/+/4c5eb22/cmds/am/src/com/android/commands/am/Am.java`;
- upstream Rockbox startup ordering:
  `https://github.com/Rockbox/rockbox/blob/master/apps/main.c`.

Exact twice-reproduced candidate:

- package: `build-intermediates/beta2-p14-boot-presentation-v3-p12-base-test.zip`;
- bytes: `362408253`;
- SHA-256: `BE729DD4F70030A114CC0FD9BDEBDB8B5648B71FA750F35500381D027F4A8286`;
- APK SHA-256: `D5D3410602ADC3067ED8443779B1B4ADAF2759276AA45F2677EE7788860CA7F0`;
- accepted P12 input SHA-256:
  `1127A6E7B9009EC31B37C080F914B5E433848CC7A579B926D7E4CB16AE1BC491`;
- runtime implementation commit: `a66f4bb145696a31a84baccd9a82f3f0020c3718`;
- Rockbox submodule commit: `c509c5ee564a86f40873b45a2488a96dc0c58e34`;
- focused validation: `26/26`;
- guarded writer validation: `7/7`;
- physical/device action during build and validation: none.

The physical gate remains: responsive Rockbox root in under 30 seconds;
`SPYCE animation -> complete Rockbox title -> Rockbox root`; no black gap,
dimming, freeze, upper-right artifact, restart, or extra haptic. V3 is ready
for test only and is not passed or mergeable until the hardware result passes.

## 2026-08-27 P14 V2 ready for physical test

P14 V2 corrects both V1 root causes without importing rejected historical boot
branches. It is built from the same exact accepted P12 package and current P14
branch ancestry.

- Native title readiness now crosses the existing isolated Binder provider at
  `content://org.rockbox.y2.bootroutes/title_ready`; no app-private file is
  read by `init_shell`.
- The route waits for registered Rockbox/Stock components and writable primary
  storage, then requires an acknowledged `am start -W` result and retries only
  real dispatch errors.
- The presentation guard has no clock-only release. It cannot deliberately
  reveal a blank Android surface when no destination frame has been proved.
- Stock receiver isolation still occurs after Stock owns the foreground, and
  Stock/Boot Settings retain their destination haptic.
- Minimal V2 route and presentation breadcrumbs are copied to mounted storage
  so another failed boot is diagnosable without ADB.

Exact twice-reproduced candidate:

- package: `build-intermediates/beta2-p14-boot-presentation-v2-p12-base-test.zip`;
- bytes: `362407577`;
- SHA-256: `65DA82FAEB4B4AFF0F68CF483EDCF575A85AC0C3E70F671A0198E25DD09DDE09`;
- APK SHA-256: `D95AE71DD9D79A8DCC27EA3589F8D7A644CCF9F196EE0B40ECD1C8DD4259F199`;
- accepted P12 input SHA-256:
  `1127A6E7B9009EC31B37C080F914B5E433848CC7A579B926D7E4CB16AE1BC491`;
- Rockbox submodule commit:
  `193e9db762`;
- focused validation: `22/22`;
- guarded writer validation: `7/7`;
- physical/device action during build and validation: none.

The physical gate is unchanged: under 30 seconds to responsive Rockbox root;
`SPYCE animation -> one-second Rockbox title -> Rockbox root`; no dimming,
freeze, lit black handoff, upper-right artifact, or extra haptic.

## 2026-08-27 P14 V1 physical result: rejected

P14 V1 was flashed exactly, but the first ordinary power attempt showed no
life until the pinhole reset. After reset, the 91.528-second physical video
`/Users/bryce/Downloads/IMG_3119.MOV` shows SPYCE for roughly one minute,
followed by a lit black surface and then the vendor status icons over that
blank surface. No Rockbox title, Rockbox frame, or Rockbox root appears.

The supplied SD card contains no P14 route, presentation, title-ready, or
runtime-completion evidence for this boot. This is consistent with the V1
implementation, which removed launch-critical exports and never reached a
successful Rockbox marker path.

Static comparison against the exact accepted P12 route identifies two direct
faults:

1. V1 treated live package/activity Binder services as proof that the Rockbox
   package had been scanned. It then issued an unverified asynchronous HOME
   start and only one early reassert. P12 instead verified the Rockbox and
   Stock components, writable primary storage, the `am start -W` result, and
   retried real launch errors.
2. V1 published title readiness in the private
   `/data/data/org.rockbox/files` directory and attempted to read it directly
   from `init_shell`. The repository's V81/V82 physical evidence already
   proves that this package-UID/SELinux crossing cannot reliably carry data;
   V83 replaced the same failed design with the current narrow Binder
   `ContentProvider`.

The arbitrary 35-second presentation timeout then released the animation
without a proven destination frame, exposing the blank Android/status-bar
surface visible in the video. V1 is evidence only and must not be flashed,
merged, or released.

P14 V2 therefore restores only the essential accepted launch gates and uses a
new boot-ID-bound `title_ready` provider endpoint. It does not reuse the failed
private file and never releases the animation merely because a timer expired.

## 2026-08-27 P14 V1 candidate record

Status: **Ready for test**; no physical execution has started.

The clean post-P12 implementation is complete and hash-bound. It restores the
native Rockbox title, publishes a boot-ID-authenticated title-ready marker only
after the complete framebuffer is posted, and holds that title for one second
before the root menu is drawn. The native Android animation now ends only on
that authenticated title signal, with a bounded 35-second presentation
fail-open. Rockbox root readiness remains a separate signal and owns the second
startup haptic.

Cold-launch work was reduced to the authenticated HOME dispatch: package and
activity service readiness, selected-route component policy, and one
asynchronous activity start. Storage evidence, package dumps, synchronous
`am -W`, and launch-critical copies/syncs were removed. Cold Rockbox startup
uses primary writable storage only; the accepted strict secondary-storage and
quiet-time checks remain on USB/native-exit recovery. Stock-route Rockbox
receiver isolation remains intact and runs only after Stock owns foreground.

The boot animation contains one 39-frame cycle instead of three byte-identical
copies of that cycle. Its pixels, rate, and continuous loop are unchanged. The
boot-animation binary has one same-length property-name substitution and no
control-flow patch. LK, logo, both kernels, preloader, userdata, cache, secro,
partition tables, the accepted USB guard, and the P12 runtime features remain
byte-identical to the accepted P12 package.

Exact physical-test candidate:

- package: `build-intermediates/beta2-p14-boot-presentation-v1-p12-base-test.zip`;
- bytes: `362405972`;
- SHA-256: `EC9C96EB9F144D3A8C19E3D65DFEB8CE0CDD8B5726684E7BE3FAF4096E6D7CFC`;
- APK SHA-256: `EFCDCB2AC122FE8F348D473670A83DDC1DB544643FE8983904C696C859A2FF16`;
- accepted P12 input SHA-256:
  `1127A6E7B9009EC31B37C080F914B5E433848CC7A579B926D7E4CB16AE1BC491`;
- accepted Integrity V3 lineage SHA-256:
  `0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C`;
- build/source commit: `d5ca0d0`;
- Rockbox submodule commit: `a8a4b703c4dad7ce9ec22cd661b67e01b299a90e`;
- guarded-writer support commit: `3dead5c`.

Two complete package assemblies reproduced the exact package and APK hashes.
Focused validation passes `29/29`; the hash-bound guarded writer passes `7/7`
with the accepted 12-write order, no whole-user erase, no protected-range
overlap, and no device access. The Innioasis updater bundle independently
re-verifies its signed seal after the offline preflight.

Physical acceptance must prove, on the same exact package:

1. no-button boot displays `SPYCE animation -> Rockbox title (one second) ->
   Rockbox root`, with root visible and responsive in under 30 seconds;
2. no black gap, dimming, freeze, title tear, restart, or upper-right artifact;
3. exactly two haptics: first visible life and selected-UI readiness;
4. Power sleep/wake and basic root input remain responsive;
5. Volume Up reaches clean Stock and Volume Down reaches clean Boot Settings,
   preserving their accepted route behavior.

Branch handoff: priority P14, original gate 1, branch
`beta2/01-boot-feedback-presentation-final`, worktree
`/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P14-boot-feedback-final`.
Base is local `main` `4a6e436`; runtime implementation ends at `d5ca0d0`, with
writer-only support at `3dead5c`. Changed runtime areas are the Rockbox title
handoff/JNI marker, compact route and presentation guards, fresh accepted-
feature APK/native library, and deduplicated native animation. Physical status
is untested; the branch is **Ready for test**, not passed or safe to merge.

## 2026-08-27 clean final-gate restart

P14 now starts from local `main` commit `4a6e436`, whose runtime source is the
accepted post-P12 baseline. The later `main` commits are documentation-only;
no rejected P13 FM implementation is present. The historical boot branch is
evidence only and must not be merged wholesale because it predates several
accepted gates and contains rejected V7–V18 experiments.

The latest project-owner criteria supersede the earlier 10/15-second target:

- visible full-bright SPYCE feedback and the first haptic should appear within
  approximately two seconds; an initial stable logo is acceptable;
- once motion starts, it must remain smooth and continuous—no freeze, restart,
  dimming, black gap, title glitch, or upper-right artifact;
- a responsive Rockbox root must appear in under 30 seconds;
- the second and final haptic occurs only when the selected UI is actually
  ready;
- presentation must fail open and can never block Rockbox launch, sleep/wake,
  input, or the three established routes;
- no-button reaches Rockbox, Volume Up reaches Stock, and Volume Down reaches
  Boot Settings without regressing the accepted route map.

## Final P14 release goals

The 2026-08-27 project-owner decision adds an explicit Rockbox title handoff.
P14 may pass only when one exact integrated build proves all of the following:

1. A no-button cold boot reaches a visible, responsive Rockbox root in under
   30.000 seconds from Power.
2. After the first visible SPYCE frame, no panel-lit black frame appears at any
   point in the boot sequence.
3. A stable initial SPYCE logo is permitted. Once SPYCE motion begins, it stays
   bright and continuous until the Rockbox title framebuffer is ready.
4. The visible no-button order is exactly `SPYCE animation -> Rockbox title ->
   Rockbox root`. The complete title frame remains visible for one second; it
   must never degrade into a torn or single-frame flash.
5. The animation stops only after a complete Rockbox title frame has been
   posted. The root menu then replaces the title naturally; neither transition
   may expose Android, black, a dim logo, or an upper-right artifact.
6. Exactly two startup haptics remain: first visible life and responsive
   selected-UI readiness. Showing the Rockbox title must not add a haptic.
7. Presentation remains fail-open and cannot prevent launch, input,
   sleep/wake, or recovery if a title/readiness signal is lost.
8. No-button Rockbox, Volume-Up Stock, and Volume-Down Boot Settings retain
   their accepted route semantics and clean selected-UI handoffs.

## Post-P12 physical baseline — 2026-08-27

The clean P14 branch was physically baselined before any new implementation.
The device was flashed with the exact accepted P12 V5 package:

- package: `beta2-p12-volume-longpress-v5-p11-base-test.zip`;
- SHA-256: `1127A6E7B9009EC31B37C080F914B5E433848CC7A579B926D7E4CB16AE1BC491`;
- source video: `/Users/bryce/Downloads/IMG_3116.MOV`;
- video SHA-256: `34F98F5C4BD4A5615BDE2566A13D0FEBFDBE4A0D1AE1B32F7AB76EC715525991`;
- video duration: 74.853 seconds.

Frame-by-frame analysis produced this timeline. Absolute timestamps are from
the first video frame because the exact electrical power-on instant is not
visible precisely enough to use as frame zero.

| Event | Video timestamp | Duration to next event |
|---|---:|---:|
| Recording begins; panel is off | 0.000 s | 2.75 s to probable first haptic |
| Probable first haptic in the audio waveform | approximately 2.75 s | 1.75 s to visible feedback |
| Backlight/first faint SPYCE frame | 4.503 s | 0.042 s to full logo |
| Full-bright static SPYCE logo | 4.545 s | 7.882 s static |
| SPYCE animation begins | 12.427 s | 53.586 s animated presentation |
| Animation disappears; black handoff begins | 66.013 s | 6.130 s black |
| Probable destination haptic in the audio waveform | approximately 72.08 s | approximately 0.06 s to root |
| Rockbox root first appears | 72.143 s | — |

The accepted-feature baseline therefore takes approximately 72.14 seconds
from the start of the recording to visible Rockbox root, or 67.64 seconds from
first visible feedback to root. It has three clear P14 presentation failures:
the first visible response is late, the initial logo remains static for nearly
eight seconds, and the animation hands off through more than six seconds of
black. No intermediate Rockbox title screen is visible in the recording; the
handoff is directly from black to the root menu. The video proves root
presentation, but it does not contain enough post-root interaction to time
input responsiveness independently.

## Post-P12 code findings and selected repair

Static inspection of the exact P12 V5 payload and accepted P12 source explains
the measured baseline:

- `/system/bin/bootanimation` still watches Android's generic
  `service.bootanim.exit` property. The baseline animation therefore ends at
  66.013 seconds even though Rockbox does not appear until 72.143 seconds. That
  early generic exit is the direct cause of the 6.130-second black handoff.
- `apps/main.c::show_logo_boot()` explicitly returns without drawing on
  Android. The normal Rockbox title is therefore suppressed by design, so the
  requested title cannot appear in the accepted P12 image.
- `sbin/y2v36route.sh` performs package-wide `dumpsys`, component mutations,
  writable-storage probing, synchronous `am start -W`, repeated evidence
  copying, and `sync` on the cold-boot path. The exact baseline does not submit
  the authenticated HOME route until those gates finish.
- The packaged animation contains 117 frames but only 39 unique frames: three
  byte-identical copies of one motion cycle. Android 4.4 decodes and uploads
  all 117 frames on its first pass, repeating two thirds of the texture work.
- Historical V13 and V17 evidence proves the Y2 can reach responsive Rockbox in
  24–26 seconds when launch enters through the authenticated Rockbox HOME
  router without the inherited diagnostic and component-policy critical path.

The final branch will implement a fresh post-P12 handoff rather than merge an
old boot package:

1. Start from the exact accepted P12 V5 package and current `main`; retain all
   P01–P12 runtime work.
2. Keep the proven LK first-frame/first-haptic behavior. Do not reintroduce the
   rejected LK or early-Linux animation workers.
3. Reduce the Android animation archive to its one byte-identical 39-frame
   cycle, preserving the exact displayed motion while eliminating 78 redundant
   first-pass decodes/uploads.
4. Change the native boot-animation exit owner from Android's generic boot
   completion to a dedicated, bounded `y2.bootanim.titlegate` property.
5. Restore Rockbox's native Android title draw. After its complete framebuffer
   has been posted, publish a boot-ID-bound title-ready signal. The root-owned
   presentation guard validates that signal, opens the title gate, and exposes
   the already-present title without a black interval. Native startup holds the
   title for one second before it is allowed to draw the root menu.
6. Keep root readiness separate from title readiness. Root readiness emits the
   second/final haptic and the root menu naturally replaces the title; it no
   longer decides whether the boot-animation surface disappears.
7. Move Rockbox cold launch onto the previously proven authenticated HOME path
   as soon as native Package/Activity services are ready. Defer diagnostic
   export, Stock component policy, expensive Java clients, and storage evidence
   collection until after foreground dispatch.
8. Retain a bounded route reassert and a presentation-only fail-open. Neither
   the animation gate nor missing diagnostics may block Rockbox launch.

This separates the two deadlines cleanly: the authenticated route is
responsible for achieving the under-30-second functional root, while the
title-ready gate is responsible only for the clean animation-to-title visual
handoff.

V17 is the most useful historical control: it reached responsive Rockbox in 26
seconds with an 11-second stable logo and then smooth motion, but showed a
roughly three-second animation glitch before handoff. V18's cycle-deduplication
idea was never accepted as a physical baseline. The new branch will re-derive a
minimal candidate from post-P12 `main`, using prior binaries and scripts only
as read-only evidence.

## Version history

### v1 — V99 physical result: failed

V99 is the immutable v1 baseline for this issue. Its full package SHA-256 is
`259CFE66B178B90C405BF2408C4CEC92A90BDE8C6014E66E39139E27BE59EB81`.

Observed no-button cold boot:

- the panel backlight turned on;
- approximately four seconds later, the first haptic and SPYCE animation began;
- the device then reached the Rockbox root UI;
- MacClassic-Dark remained selected.

The destination and configuration-preservation parts passed. The coordinated
first-feedback requirement failed because the illuminated blank interval makes
the device appear stalled.

## V99 SD evidence

The user supplied the Y2 microSD card after the test. It was mounted read-only
for analysis as `SD_CARD`; no card files were changed.

Relevant captured files:

- `Y2_V81_DEBUG/20220103-151036-rockbox-route-e351ba12-d0e3-46fb-b93d-4b5a92df9926-117/03-bootprof.txt`
- `Y2_V81_DEBUG/20220103-151036-rockbox-route-e351ba12-d0e3-46fb-b93d-4b5a92df9926-117/08-route-dispatch.txt`
- `Y2_V81_DEBUG/20220103-151036-rockbox-route-e351ba12-d0e3-46fb-b93d-4b5a92df9926-117/app-y2_rockbox_v99_runtime_completion_marker.txt`
- `y2_rockbox_v99_runtime_completion_marker.txt`

Monotonic boot profile:

| Stage | Time from boot |
|---|---:|
| Preloader complete | 0.421 s |
| LK complete | 1.473 s |
| Kernel init complete | 2.369 s |
| Android init starts | 4.036 s |
| eMMC mount starts | 4.232 s |
| eMMC mount completes | 4.498 s |

V99's first haptic is inserted in the init-shell route script and therefore
cannot run before Android init. LK owns the earlier panel/backlight transition.
This explains the physical four-second separation and proves that another
Android scheduling adjustment cannot meet the acceptance criterion.

The application marker begins much later, around 61.5 seconds elapsed, and
shows V99's root route dispatch, 39-frame Android animation shield, resource
refresh, and final native readiness. It is useful for the late handoff but
cannot fix first power-on feedback.

## v2 implementation boundary

The first coordinated feedback must move into the pre-Android boot chain.
Boot-v2 work therefore targets LK-level display and haptic ownership while
preserving:

- accepted V88 preloader and LK safety behavior as the binary preimage;
- Volume Up to Stock;
- Volume Down to Boot Settings;
- charging and error display paths;
- unchanged boot and recovery kernels unless separately justified;
- Android's continuous animation shield for the later handoff.

The v2 candidate must not be built for physical use until exact binary
preimages, patch offsets, control-flow targets, and rollback hashes pass an
offline validator. Any uncertain LK modification remains analysis-only.

## v2 — physical result: partial pass, failed overall

The SD evidence and exact V88/V99 LK disassembly corrected a critical earlier
assumption:

- `0x07A2` calls `set_kpd_pmic_mode()`; it is not a backlight call and must not
  be removed. This explains why V98's NOP experiment was unsafe.
- `0x087C` renders normal logo slot 0 before the common platform exit path.
- `0x084E` then calls `mt65xx_backlight_on()`.
- V99's logo slots 0 and 38 were deliberately black, so LK correctly enabled
  the panel while displaying a black framebuffer. Android init supplied the
  first haptic only after 4.036 seconds.

The v2 focused-test candidate makes four constrained changes to the physically
tested V99 package:

1. Decode the exact first JPEG from V99's installed Android boot animation and
   place its RGB565 image in MTK logo slots 0 and 38.
2. Replace exactly `lk.bin` offsets `0x0836..0x087B` with a 70-byte in-place
   routine. It configures the MT6323 vibrator rail at the Y2 board's verified
   2.8 V value, begins a 60 ms pulse, enables the backlight, retains the
   original platform epilogue, and ends the pulse.
3. Remove V99's obsolete Android-init first haptic from both boot ramdisks, so
   it cannot produce an unwanted second startup buzz four seconds later.
4. Preserve the destination-ready haptic and the installed Android animation.

Safety and scope:

- LK remains 242,440 bytes; all 68 changed bytes are confined to the fixed
  `0x0836..0x087B` range.
- The accepted V88 route patch at `0x1672..0x16A1` remains byte-exact.
- `set_kpd_pmic_mode()` at `0x07A2` and normal logo rendering at `0x087C`
  remain byte-exact.
- Preloader, system image, boot/recovery kernels, partition layout, and MTK
  logo slots 1 through 37 remain unchanged.
- This uses no code cave and does not expand LK.

Focused-test artifact:

`build-intermediates/beta2-01-boot-feedback-v2-focused-test.zip`

SHA-256:

`1129D68507E8B3947455FEC03683511632A7DF6DE242E460581F6AB7510D44BF`

Independent offline validation passed 29/29 checks. The guarded physical flash
also completed successfully with `STEP:DONE`, `PROGRESS:100`, partition-table
verification, and no unnecessary preloader rewrite. This remains an internal
focused-test artifact, not a Beta V2 release.

Its dedicated guarded-writer support independently passes 9/9 safety checks.
The launcher is
`../y2-rbox-toolchains/Launch Y2 Beta2 Boot V2 Guarded Flash.command`; it is
hash-pinned to this package, retains the accepted single-process write order,
performs no whole-user erase, suppresses protected auxiliary resets, and
requires the exact confirmation `FLASH BOOT V2` before physical execution.

Observed no-button cold boot:

- the first haptic and visible SPYCE frame appeared together, removing V99's
  backlight-only dead interval;
- the SPYCE image then remained static for approximately four seconds before
  animation began;
- animation ran for approximately 20 seconds, dimmed, glitched, and restarted;
- a later haptic coincided with another dim transition;
- animation continued for another approximately 5–10 seconds before the
  Rockbox root UI appeared.

The coordinated first-feedback change therefore passes, but the static frame,
dim/glitch/restart sequence, and discontinuous handoff fail the overall issue.
Issue 01 remains open and v3 must address animation ownership and the late
Android-to-Rockbox handoff without regressing the immediate LK feedback.

## v2 SD evidence

The post-test SD capture for boot ID
`4ec32d9a-22ea-485d-914c-9d62d5d5a9a6` brackets both failures:

- preloader completes at 0.418 s and LK completes at 1.524 s;
- Android init starts at 4.029 s;
- Android's boot-animation service starts at 5.486 s and submits its first
  `SPYCE_00000.jpg` frame at approximately 5.967 s;
- therefore the LK first frame necessarily remains static for roughly 4.4 s
  before the Android animator can replace it;
- Rockbox route readiness remains false until primary storage becomes writable
  at approximately 57.42 s;
- route dispatch succeeds at approximately 60.07 s, while the Android
  boot-animation process is still present and `service.bootanim.exit=0`;
- the Rockbox route shield is shown at approximately 63.25 s;
- its native-frame readiness timeout fires at approximately 68.14 s and causes
  a bounded relaunch at approximately 68.31 s.

This confirms two separate ownership defects. No Android log can cover the
pre-Android static interval; LK would need to animate frames itself to eliminate
it. The later dim/glitch/restart is an Android surface-handoff race: the stock
boot animation, route shield, and Rockbox activity overlap, followed by a
timeout-driven relaunch. v3 must use one continuous Android animation owner and
retire it only after Rockbox's first native framebuffer is ready.

## v3 — offline candidate ready; physical result pending

v3 is built on the active `beta2/01-boot-feedback-presentation` branch. It
preserves the physically accepted v2 preloader, LK patch, immediate haptic,
first visible SPYCE frame, logo image, route-button behavior, user-data policy,
and partition layout.

The focused change addresses the later Android-to-Rockbox failure measured in
the v2 SD logs:

1. Start the Rockbox route shield as soon as the Android route service is
   available, before storage readiness delays Rockbox itself.
2. Load all 117 SPYCE frames rather than restarting a 39-frame subset.
3. Enter the shield at the elapsed boot-animation phase, hold normal brightness,
   and keep the display awake.
4. Wait for Android boot completion and quiet writable storage before starting
   Rockbox behind the shield.
5. Remove the six-second timeout relaunch and fail-open path. One Rockbox
   activity remains the owner while readiness is pending.
6. Keep the animation shield until Rockbox reports its root menu ready, trigger
   the destination-ready haptic, then release the shield after 120 ms.

Focused-test artifact:

`build-intermediates/beta2-01-boot-feedback-v3-focused-test.zip`

SHA-256:

`359BCABF54482B49004AF6239769F8E2FD769F3065E191A86BE7D09B5FBD374B`

The package rebuild is byte-identical. Independent candidate validation passes
9/9, and the dedicated hash-pinned guarded-writer support passes 9/9. The
candidate changes only `boot.img`, `recovery.img`, and `system.img` from v2;
the two ramdisk changes are limited to `sbin/y2v36route.sh`, and both kernels
remain unchanged. No device was accessed during construction or validation.

The guarded launcher is
`../y2-rbox-toolchains/Launch Y2 Beta2 Boot V3 Guarded Flash.command`. It is
locked to the package and manifest hashes, retains the accepted 12-partition
single-process write order, performs no whole-user erase, suppresses protected
auxiliary resets, and requires the exact physical confirmation
`FLASH BOOT V3`.

Known boundary: v2 evidence places LK completion at 1.524 s and Android's first
animated frame at approximately 5.967 s. The repository has no Y2 LK/kernel
display source from which to build a safe animator across that pre-Android
interval. v3 therefore retains the immediate haptic and first visible frame,
but the frame may remain static until Android animation starts. Eliminating
that interval remains open and cannot be claimed from this candidate. The v3
physical test is specifically required to determine whether the late dim,
glitch, restart, and delayed Rockbox handoff have been removed without route or
data regressions.

## v3 physical result — failed overall

The guarded physical flash completed with `STEP:DONE`, `PROGRESS:100`, verified
MBR/EBR1/EBR2, and no unnecessary preloader write. A no-button cold boot then
reproduced the static first frame and a visible glitch during the later
animation handoff.

The post-test SD capture for boot ID
`6c032c9f-6a21-4573-b16f-2f7199e5c838` explains both observations:

- preloader completes at 0.421 s and LK at 1.470 s;
- Android init starts at 4.116 s;
- native `bootanimation` opens the SPYCE archive at approximately 5.843 s;
- the first SPYCE frame must therefore remain static for roughly 4.4 s between
  LK completion and Android animation ownership;
- native `bootanimation` sees its exit property at approximately 16.350 s and
  destroys its SurfaceFlinger surface immediately afterward;
- the Rockbox firmware-home activity is not brought forward until
  approximately 17.885 s, and Rockbox starts at approximately 18.152 s;
- Rockbox is displayed at approximately 20.586 s;
- display brightness remains at 128 during the gap, then the v3 application
  window requests 255 and Android visibly ramps the backlight from 132 to 255;
- this native-surface destruction, uncovered interval, application-surface
  creation, and brightness ramp are the observed dim/glitch transition;
- v3's 117-frame shield is present, but an Android application window cannot
  cover the higher-priority native boot-animation surface. It becomes useful
  only after that native surface has already exited;
- the old six-second `frame-timeout-retry` is absent. There is one Rockbox
  launch, one root-ready haptic/signal, and the final shield release occurs
  about 150 ms later. The v3 single-owner Rockbox fix passes.

v4 must not attempt another application-window overlay over native
`bootanimation`. It needs one native animation owner whose exit is delayed
until Rockbox root readiness, followed by a direct surface handoff at fixed
brightness. The pre-Android static interval remains a separate LK-source
constraint.

## v4 — physical result: partial pass, failed overall

v4 implements the native-owner design on the active
`beta2/01-boot-feedback-presentation` branch:

1. The native `bootanimation` binary now watches the same-length custom
   property `y2.bootanim.rootready`, so Android's generic exit request cannot
   destroy its SurfaceFlinger surface early.
2. Rockbox starts behind the still-running native animation once primary
   storage is mounted and writable; it no longer waits for the generic Android
   boot-complete property.
3. When the Rockbox root menu has actually been drawn, the existing second
   haptic fires and the app publishes a current-boot-ID, Rockbox-only readiness
   signal through the authenticated provider mailbox.
4. The root route guard validates that signal and releases the native animation
   within its next one-second poll. Stock and Boot Settings instead mirror
   Android's normal animation-exit signal.
5. The v3 Java cold-boot overlay and its full-brightness window request are no
   longer created, removing the competing surface and brightness ramp observed
   in the v3 logs.
6. A 120-cycle fail-open prevents an unsuccessful Rockbox start from leaving
   the native animation on screen indefinitely.

The 38,312-byte native binary retains its exact size, executable mode,
`root:shell` owner, and `u:object_r:bootanimation_exec:s0` label. Its only
changed bytes are the 20 differing bytes between the equal-length property
names. The package changes only `boot.img`, `recovery.img`, and `system.img`
from v3; preloader, LK, logo, boot/recovery kernels, route-button mapping,
partition layout, and user-data policy remain unchanged.

Focused-test artifact:

`build-intermediates/beta2-01-boot-feedback-v4-focused-test.zip`

SHA-256:

`E8CE2B5C7E0A4DDA6D5C773CA0318216156BEA58558C564CFA4F588D4B4FB59D`

Two full APK/system/package builds are byte-identical. Independent artifact
validation passes 11/11 and dedicated guarded-writer validation passes 9/9.
The guarded flash ultimately completed with `STEP:DONE`, `PROGRESS:100`, and
verified partition tables. An initial connection was accidentally interrupted
after the writer had started; the Y2 was kept powered off and the same complete,
hash-pinned package was immediately written again. The recovery write completed
all partitions and the device cold-booted normally.

The guarded launcher is
`../y2-rbox-toolchains/Launch Y2 Beta2 Boot V4 Guarded Flash.command`. It is
hash-pinned to this package, retains the accepted 12-partition single-process
write order, performs no whole-user erase, suppresses protected auxiliary
resets, and requires the exact confirmation `FLASH BOOT V4`.

Observed no-button cold boot:

- the backlight, startup haptic, and static SPYCE frame appeared together;
- the frame remained static before the Android animation began;
- the native animation then ran continuously for approximately 30 seconds;
- the screen dimmed while the animation was still running;
- Rockbox replaced the animation and reached its root menu; no late
  black/glitch/restart sequence was reported during this test.

The v4 native-owner change therefore materially improves the final handoff, but
the complete issue still fails. Motion does not begin with the first lit frame,
and Android can dim the display before Rockbox is ready.

## v5 implementation finding — three-stage animation ownership required

The static first frame is now explained at the binary level rather than being
treated as an animation-file or cache defect:

- LK renders exactly one compressed RGB565 image from `logo.bin` and enables
  the backlight. The accepted v2/v4 path reaches LK completion at approximately
  1.47 seconds.
- The shipped Linux 3.4.67 kernel inherits and copies that LK framebuffer. Its
  boot profile reaches `Kernel_init_done` at approximately 2.35 seconds and
  Android init at approximately 4.12 seconds.
- Android's native `bootanimation` cannot open the 117-frame SPYCE archive until
  approximately 5.84 seconds.

Consequently, no change confined to `bootanimation.zip` can animate the first
lit frame. A blocking LK loop would begin motion but postpone Linux by the same
amount, increasing total boot time. A ramdisk/init framebuffer process would
also begin too late. The correct v5 design is a phase-matched ownership chain:

1. LK starts the 20-fps SPYCE flip in the same operation that enables the
   backlight and haptic, using a low-priority LK worker rather than delaying the
   bootstrap thread.
2. The Linux decompressor periodically advances the inherited physical
   framebuffer during decompression; the earliest display-safe kernel path then
   continues it after virtual-memory and display state are available.
3. The native Android animator begins at the matching elapsed phase, remains
   the sole Android display owner, and v4's root-ready release hands directly
   to Rockbox.

Offline evidence supporting a compact implementation:

- the Y2 LK binary retains Little Kernel thread/timer infrastructure, the MTK
  logo decompressor, and the display update path;
- the stock kernel's kallsyms table was recovered, including the exact
  `mtkfb_probe`, inherited-framebuffer copy, and display-update symbols;
- the running command line identifies the exact panel as
  `st7701_hvga_dsi_vdo_boe`, with a 480x360 framebuffer;
- all visible animation changes are confined to a 244x128 central rectangle;
- the existing animation is 117 frames at 20 fps, and the 16 MiB boot partition
  has sufficient capacity for a focused kernel image;
- released MT6582 3.4 source closely matches the Y2 framebuffer probe, but the
  Y2 kernel contains vendor-specific modifications and no exact saved build
  configuration was found.
- existing late dmesg captures no longer contain the early framebuffer address
  lines. v5 must derive the address from LK's framebuffer state/boot arguments
  and verify it against the kernel's inherited-framebuffer copy path; it must
  not use a guessed constant.

For that reason, v5 must remain analysis-only until its LK and kernel hooks are
assembled against exact binary preimages and independently prove: bounded
control-flow deltas, preserved route/charging paths, valid boot-image
geometry, deterministic rebuilds, and a complete recovery package. No partial
LK-only or Android-init-only candidate should be presented for physical flash.

The dimming is a separate but coupled failure. v5 must hold the existing
normal brightness from native animation ownership through the Rockbox-ready
release, without reintroducing v3's application-window brightness ramp.

## v5 — offline focused-test candidate ready

Further work against the exact v4 boot image recovered its Linux 3.4.67
payload and 54,669-symbol kallsyms map, including `mtkfb_probe`,
`mtkfb_set_fb_lk`, `mtkfb_fb_lk_copy_size`, `DISP_UpdateScreen`, and the
panel-specific DSI paths. It also established a hard safety boundary:

- the compressed kernel embeds no `IKCONFIG` build configuration;
- the exact Y2 vendor build tree is unavailable;
- an LK worker cannot continue executing after LK transfers control to Linux;
- modifying the decompressed kernel requires recompressing and replacing the
  complete kernel payload, not a bounded in-place bootloader delta;
- a new early display thread would need exact framebuffer lifetime, cache, DSI,
  scheduler, and shutdown behavior through the inherited-framebuffer copy.

That is not a recoverable, independently bounded physical-test change. v5 does
not insert a guessed kernel hook and does not claim that the first LK frame now
moves. Instead it fixes the two defects directly measured in the v4 SD capture
while preserving the accepted boot chain byte-for-byte:

1. Start the Rockbox Android coordinator at package/activity readiness. The
   coordinator remains invisible and its existing 100 ms storage gate launches
   Rockbox only when writable storage is actually available behind the native
   animation.
2. Acquire a `SCREEN_BRIGHT_WAKE_LOCK` with no window brightness override for
   all three routes. This prevents Android's 30-second timeout from dimming the
   native animation while preserving the existing normal brightness.
3. Move native release detection into a dedicated one-second root watcher.
   Rockbox's authenticated boot-ID readiness is no longer delayed by unrelated
   broker, focus-repair, or diagnostic work in the main guard loop. Keep the
   no-override wake lock through a 1.2-second release grace so the screen cannot
   dim in the final native-animation-to-Rockbox handoff.
4. Preserve v4's custom native-animation release property and its direct
   handoff to Rockbox, plus Android's normal Stock/Boot Settings release rule.

Focused-test artifact:

`build-intermediates/beta2-01-boot-feedback-v5-focused-test.zip`

SHA-256:

`D357F22B7C2900DE98771D8FA5B85997998A37D287BF611152A5AC4B3D620D93`

Two complete APK/system/package builds are byte-identical. Independent
candidate validation passes 9/9 and guarded-writer validation passes 9/9. The
package changes only `boot.img`, `recovery.img`, and `system.img` from v4; the
preloader, LK, logo, boot/recovery kernels, native bootanimation binary,
partition layout, and route mapping are immutable.

The guarded launcher is
`../y2-rbox-toolchains/Launch Y2 Beta2 Boot V5 Guarded Flash.command`. It is
hash-pinned to the candidate and manifest, retains the accepted 12-partition
single-process write order, performs no whole-user erase, suppresses protected
auxiliary resets, and requires the exact confirmation `FLASH BOOT V5`.

Physical acceptance for v5 is deliberately focused: prove the animation no
longer dims and that the second haptic is followed by Rockbox root within one
second, while confirming the three routes and both-volume safety. The early
static-frame criterion remains open even if those v5 checks pass.

## v5 physical failure and v6 recovery boundary

v5 failed physical testing. The first frame remained static for 6–9 seconds,
the animation dimmed after 20–40 seconds, and Rockbox never appeared after more
than two minutes. Repair and full-file readback of the SD card ruled out its
single orphan FAT cluster as the continuing cause: the clean-card retest failed
identically. No new v5 app marker reached the card.

This failure establishes a stricter architectural rule: presentation may cover
boot, but it must never own or change the Rockbox launch gate and must never wait
indefinitely for application readiness. v6 is therefore a recovery candidate,
not another brightness experiment:

- restore v4's exact Android system image, APK, writable-storage gate, and
  Rockbox launch code byte-for-byte;
- restore v4's exact route script in both boot images;
- change only `sbin/y2v40routeguard.sh` in `boot.img` and `recovery.img`;
- move animation release to an independent one-second watcher;
- release immediately on authenticated UI readiness, but unconditionally fail
  open after 75 seconds or if the physical route changes.

The static-frame and dimming defects remain open. Functional boot recovery is
the only v6 physical gate: Rockbox must launch again, and animation must never
remain indefinitely even if Rockbox does not.

Recovery-test artifact:

`build-intermediates/beta2-01-boot-feedback-v6-recovery-test.zip`

SHA-256:

`B1872735240584535393BE1ADA8201213186347940EFE4F03A273AC51A3F2D4A`

## v6 physical result and Beta V2 disposition

The guarded v6 flash completed with all 12 targets, verified MBR/EBR tables,
and `STEP:DONE`. No-button boot still showed the known static first image,
followed by a long bright animation and then a dim animation. Unlike v5,
Rockbox launched successfully and reached its root UI.

The functional recovery gate therefore passes. By project-owner decision, the
remaining startup presentation defects are accepted for Beta V2 and deferred to
Beta V3: static first frame, excessive animation duration, and dimming before
handoff. The v6 implementation is commit `820938b`; this branch is paused after
recording the physical result. Do not continue aesthetic experiments while
completing the remaining Beta V2 blockers.

## Acceptance criteria

- [ ] Backlight, first haptic, and the first visible animation frame begin as
  one coordinated power-on event.
- [ ] No backlight-only, static-logo, dim-logo, or black interval.
- [ ] Animation remains continuous until the selected UI owns the display.
- [ ] No-button boot reaches Rockbox cleanly.
- [ ] Volume-Up boot reaches Stock cleanly.
- [ ] Volume-Down boot reaches Boot Settings cleanly.
- [ ] Simultaneous-volume input is not exercised or claimed as a Beta V2
      feature.
