# Y2 Rockbox Beta V2 Release Checklist

Canonical public release labels are **Beta V1** (released), **Beta V2**
(current), and **Beta V3** (next planned). Legacy semantic-looking names remain
only inside technical identifiers such as filenames, branches, artifact names,
and old links; they are not the public release labels.

Status: **RUNTIME ACCEPTED; PUBLIC INSTALLER RELEASE BLOCKED**

Post-publication safety override, 2026-09-01: the Beta V2 runtime passed its
guarded five-target physical gates, but both public updater package attempts
failed on Windows and all project-owned flash assets were withdrawn. Runtime
acceptance does not approve public installation. The mandatory cross-beta gate
is `BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md`; its acknowledgement and exact
distribution-path qualification are required before any flash asset returns.

This is the authoritative checklist for the next Y2 Rockbox beta release.
Reference this document when selecting, developing, testing, or closing work.

**Do not ship, publish, tag, or describe Beta V2 as complete while any checkbox
in Release-blocking work remains open.** An item may be checked only after its
complete acceptance criteria have passed on physical hardware and the result is
recorded here. Offline implementation alone is not a pass.

Work through the release-blocking items one at a time. Diagnose the selected
item, make a focused change, run its targeted offline checks, and physically
test it when required before closing it. Intermediate development images are
test builds, not Beta V2 releases.

## Release-blocking work

1. [x] **Boot feedback, presentation, and startup duration**
   - Active work record: `BETA_2_01_BOOT_FEEDBACK_PRESENTATION.md`.
   - Full-bright visible SPYCE feedback and the first haptic should appear
     within approximately two seconds. The revised target permits a stable
     initial logo before animation begins.
   - Once animation begins, it must run continuously into the selected UI
     without a freeze, dim logo, black gap, restart, title glitch, or menu
     artifact.
   - The no-button visible order must be `SPYCE animation -> Rockbox title ->
     Rockbox root`. The animation may stop only after a complete title frame is
     ready; the title remains visible for one second, and no black frame may
     separate any of those stages.
   - Verify no-button Rockbox, Volume-Up Stock, and Volume-Down Boot Settings.
   - V99 fails: the backlight appears about four seconds before the haptic and
     animation.
   - v2 passed immediate coordinated haptic/visible-frame feedback, but failed
     overall: the frame remained static for about four seconds, and the later
     animation dimmed, glitched, restarted, and ran another 5–10 seconds before
     Rockbox. Beta V2 issue 1 remains open.
   - v3 failed physically: the pre-Android frame remained static and the native
     boot-animation-to-application-window transition still glitched. SD logs
     prove the old Rockbox timeout/relaunch was removed, but also prove an
     application overlay cannot own the display above native `bootanimation`.
   - v4 failed overall but improved the final handoff: native animation stayed
     continuous into the Rockbox root UI without the previously reported
     black/glitch/restart sequence. The first visible frame still remained
     static, and the screen dimmed while animation was running.
   - v5 failed physically: Rockbox did not launch, animation continued beyond
     two minutes, and the screen still dimmed. A repaired and fully verified SD
     card produced the same result, so the build—not the card—was responsible.
   - v6 recovery candidate restores v4's complete Android system/launch path
     byte-for-byte and changes only the boot/recovery presentation guard. Its
     animation release is independent and must fail open after 75 seconds.
     Functional Rockbox launch recovery is required before aesthetic work
     resumes.
   - v6 restored function, but the later Overlay V2 no-button test required
     approximately 64 seconds to reach the Rockbox root UI. The project owner
     has withdrawn the earlier deferral: startup performance and presentation
     are again a Beta V2 release gate.
   - Overlay V6 timing evidence measured about 68 seconds on its first boot,
     including Android reconciliation of 81 changed system packages and 79
     pre-dex operations. A second cold boot without reflashing still required
     about 38 seconds, confirming that ordinary startup also fails this gate.
   - Superseding target: a responsive Rockbox root UI in under 30 seconds from
     Power. Presentation must remain fail-open and must not block launch,
     sleep/wake, input, or route selection. Exactly two startup haptics are
     expected: first visible life and selected-UI readiness.
   - Final-gate P14 V2 is rejected: its physical video ran SPYCE for more than
     110 seconds without reaching Rockbox. Its route log exposed an unsupported
     Android 4.4 `toolbox usleep` call, which made intended half-second retries
     execute as a tight startup loop. It also signalled title readiness before
     Rockbox initialization was complete and could repeat the ready haptic.
   - P14 V3 fixed the unsupported retry loop and produced a complete, stable
     Rockbox title, but `IMG_3124.MOV` shows the title only at about 66.5
     seconds followed by a lit black screen through the 92.4-second end. SD
     evidence records two rapid Rockbox process losses and the relaunch safety
     block. V3 is rejected.
   - P14 V4 preserves the approved title path and moves all `org.rockbox`
     component repairs before HOME launch. This avoids Android 4.4 Package
     Manager killing the running app after dispatch. Its exact candidate is
     reproduced twice at SHA-256 `ADFE9551...B2C345`; focused validation passes
     `26/26` and its hash-bound guarded writer passes `7/7`.
   - P14 V4 is physically rejected. `IMG_3125.MOV` reaches a visually corrupt
     root only at about 68.5 seconds, after dimming and a glitched handoff; the
     first sleep/wake test then failed. The route log proves synchronous
     `am start -W` blocked for 33.834 seconds, while the presentation guard
     missed the valid title/root provider signals and released only through a
     diagnostic foreground fail-open. The full 12-partition writer also
     rewrote `CACHE` and `USRDATA`, causing first-boot reconciliation and
     resetting the saved clock.
   - P14 V5 implemented that required architecture: a five-partition
     state-preserving update, real package-command readiness, one nonblocking
     authenticated HOME dispatch, bounded authenticated title/root observation,
     a boot-only brightness wake lock, a clean native framebuffer before root
     draw, and explicit post-root sleep/wake handling. The APK rebuilt to the
     same SHA-256, the complete package rebuilt byte-identically twice, focused
     validation passed `22/22`, and the state-preserving guarded writer passed
     `7/7`. It nevertheless failed physically: the animation ran for more than
     two minutes and Rockbox never launched.
   - V5 SD evidence proves the route script dispatched HOME at uptime 18.65,
     but the isolated `:route` process had cached `route=unset` from an earlier
     storage broadcast. It silently rejected the service start at uptime
     18.715. No Rockbox authorization, activity, native-core, title, or root
     marker followed. This is an Android 4.4 cross-process preference race,
     not an SD-card or animation-decoding failure.
   - P14 V6 carries the already-authenticated route and current boot ID in the
     in-package service intent, establishes that session inside `:route` before
     validation, records any rejection explicitly, and adds one two-second
     Firmware Home fallback if service authorization is absent. The final title
     dwell is approximately one second. The package remains a five-target,
     state-preserving update. Focused validation passes `24/24`; its hash-bound
     guarded writer passes `7/7`.
   - P14 V6 is physically rejected overall. `IMG_3126.MOV` reaches responsive
     Rockbox root around 58 seconds and sleep/wake works, but the title is not
     shown, brightness changes during animation, and three haptics are felt.
     SD logs prove Rockbox dispatch succeeded around uptime 18.75; the init
     guard missed the valid provider signal and held presentation until its
     foreground fail-open at uptime 53.10.
   - P14 V7 gives the init `content` client Android 4.4's canonical runtime
     environment, preserves a single native-animation brightness owner with a
     CPU-only wake lock, and retains one Android-side Rockbox destination
     haptic. The APK/package rebuilt byte-identically twice. Focused validation
     passes `26/26`; its hash-bound state-preserving writer passes `7/7`.
   - P14 V7 is the accepted stability/timing benchmark but does not close the
     gate. `IMG_3127.MOV` reaches first visible SPYCE around 2.73 seconds,
     motion around 10.4 seconds, and a clean responsive root around 26.48
     seconds with no dimming, black gap, glitch, or artifact. Sleep/wake works.
     The Rockbox title is not visibly exposed because the guard releases about
     1.235 seconds after publication, leaving only about 85 ms before root.
   - P14 V8 retains the complete V7 path and changes only the native title hold
     from 1.25 to 2.5 seconds. The measured path predicts about 1.265 visible
     title seconds and root around 27.73 seconds. Its package reproduced twice
     at SHA-256 `3FEB37A...91E689`; focused validation passes `27/27` and the
     hash-bound state-preserving writer passes `7/7`. V8 is ready for physical
     testing and is not accepted until the under-30-second title/root,
     two-haptic, responsiveness, and sleep/wake gates pass.
   - P14 V8 physically passes on the exact hash-bound candidate. Frame review
     of `IMG_3128.MOV` measures first visible SPYCE at 2.9 seconds, animation
     at 10.8 seconds, complete title at 25.8–27.9 seconds, and clean responsive
     root at 28.0 seconds. The approximately 2.1-second readable title is longer
     than the one-second target but was accepted by the project owner and stays
     within the hard under-30-second root gate. There is no dimming, black gap,
     freeze, restart, artifact, or root contamination; navigation and repeated
     short-Power sleep/wake pass. SD evidence authenticates the title release,
     one-shot final haptic, healthy root, and preserved user state. P14 is
     passed and merged.

2. [x] **USB Storage screen on the first cable connection**
   - Verify first insertion from both Rockbox and Stock, including after a cold
     boot. Charging without the USB Storage screen is a failure.
   - Physical pass on accepted v6 baseline: Rockbox displayed USB Storage after
     about three seconds on the first insertion; Stock displayed it after about
     four seconds on the first insertion with `Turn on USB storage` active.
     Direct unplug returned immediately and cleanly to each route's root UI.

3. [x] **Clean USB storage lifecycle on both routes**
   - Enable storage, mount both volumes, safely eject them on the Mac, disable
     storage, rebuild Rockbox storage where applicable, and unplug.
   - No crash dialog, frozen background, unwanted foreground UI, lost storage,
     or second-connection requirement.
   - Physical pass on the accepted v6 baseline: both volumes mounted and were
     safely ejected on each route; Stock completed its normal media-scan return;
     Rockbox rebuilt storage and returned to root; unplug left both routes
     usable. SD and runtime-log checks found no filesystem error, fatal
     exception, process death, ANR, or crash dialog. Transient top-edge artifacts
     and feedback beeps are explicitly owned by items 4 and 6.

4. [x] **Rockbox-only suppression of unwanted Stock overlays**
   - Stock database/media-scan prompts must not cover Rockbox.
   - Required Stock media scanning and storage services must continue to work
     normally on the Stock route.
   - V1 adds a black fullscreen Rockbox window and reasserts immersive
     ownership on create, resume, and focus, but failed physically after USB
     disable: the `Rockbox Restoring storage...` shield remained indefinitely.
     SD evidence proves Android 4.4 left the Rockbox process with a stale
     cross-process `MEDIA_UNMOUNTED` preference even though both volumes were
     mounted and readable. V2 made live mounted storage authoritative, but
     also failed physically: the restarted Rockbox process read stale
     `selected=unset`, denied its own launch, and left the shield waiting
     indefinitely. Overlay V3 moves relaunch authorization to the existing
     single-owner Binder provider and isolates process-health bookkeeping from
     route/USB state. V3 fixed the permanent restore deadlock and passed the
     Stock regression, but a brief upper-right artifact and unplug popup
     remained. SD evidence showed the route shield was hidden by stale
     preference state before the real framebuffer, while Android reset decor
     visibility to zero. V4 retains route ownership through that stale state,
     applies fullscreen flags to the shield window, and performs bounded
     lifecycle reassertions. V4 proved fullscreen ownership remained at `5895`
     but failed physically: its launch authorization expired without
     transferring USB-session readiness, so the route process ignored export
     events and Rockbox returned only after unplug. V5 publishes boot-bound
     USB-session readiness through the single-owner Binder provider. V5
     restored Rockbox in about three seconds while the cable remained
     connected, but upper-right vendor artifacts remained and cable removal
     produced `Unfortunately, Y1 has stopped`. Evidence tied both symptoms to
     the hidden `com.innioasis.y2` process and its `StateBarService`; the older
     root disconnect force-stop cleared both. V6 moves that proven cleanup into
     a boot-bound root-broker request and keeps the Rockbox shield present until
     root acknowledges completion. It also suppresses the redundant unplug
     relaunch when Rockbox is already foreground. V6 physically removed both
     the artifact and popup, but the USB screen resurfaced on the same cable
     because the root broker treated storage shutdown's transient USB
     reconfiguration as a new insertion. V7 adds a Rockbox-only physical-cable
     session latch and rearms only after five stable disconnected polls; Stock
     behavior and all V6 system/app content are preserved. V7 passed the full
     physical cable lifecycle: clean restore, no same-cable screen regression,
     no artifact or popup, clean unplug, and one prompt after stable
     unplug/reconnect. SD evidence confirms two successful launches for two
     physical cable sessions, one five-poll rearm, and no extra first-session
     launch. Item 4 is complete.

5. [x] **Time and date saving and persistence**
   - Active work record: `BETA_2_05_TIME_DATE_PERSISTENCE.md`.
   - Set a new value, confirm live clock advance, then verify it after screen
     sleep, Rockbox restart, complete power-off, Rockbox boot, and Stock boot.
   - No save error, reversion to the January 2022 default, or route mismatch.
   - V1 proved the RTC-aware writer and live readback: SD evidence records the
     requested August 2026 value, the multi-year wall-clock jump, and broker
     `status=ok`. It then froze on the success splash because Rockbox hosted
     runtime ticks used `CLOCK_REALTIME`.
   - V2 moves the hosted tick and callback timers to `CLOCK_MONOTONIC` while
     preserving the verified V1 writer. Its focused checks pass `18/18`, both
     APK and package repeat builds are byte-identical, and guarded-writer checks
     pass `9/9`.
   - Physical pass on the exact V2 package: two saves cleared automatically,
     navigation remained responsive, seconds advanced across sleep/wake, the
     corrected value survived a full Rockbox cold reboot, Stock showed the same
     time and correct day, and January 2022 never returned. The separate
     non-working `System → Restart Rockbox` action is deferred to Beta V3.

6. [x] **Wheel vibration intensity**
   - Active work record: `BETA_2_06_WHEEL_VIBRATION_INTENSITY.md`.
   - `0 ms` must produce no vibration from wheel movement or selection.
   - Non-zero levels must be clearly distinguishable, preview immediately, and
     persist across restart and cold boot.
   - V99 fails: wheel movement still vibrates after selecting `0 ms`.
   - V99 diagnostics prove its explicit `0 ms` request cancelled the vibrator
     and no later Rockbox vibrator request occurred during the failed scroll.
     V1 disabled the parallel Android View haptic and selection-sound paths,
     but failed physically because MediaTek InputReader started its own fixed
     60 ms vibration before the event reached Rockbox.
   - V2 suppresses that vendor policy only while Rockbox owns the foreground
     and restores the exact previous system value at every pause/handoff. The
     guarded image passed its `18/18` focused checks, deterministic rebuild,
     and `9/9` guarded-writer/launcher checks.
   - Physical pass on the exact V2 package: `0 ms` was silent with no beep;
     `25`, `40`, `90`, and `220 ms` were observably distinct; no wheel step
     produced a duplicate buzz; returning to `0 ms` was silent; sleep/wake was
     normal; and `0 ms` persisted through full power-off and restart.
   - SD evidence confirms all 13 foreground suppression cycles were paired
     with successful exact-value restorations, but Stock's live prior policy
     was already `0`. That did not test Stock enable/disable independently, and
     V2 stored the prior value only in Activity memory, so forced shutdown could
     skip restoration. Item 6 is reopened.
   - V3 persistently journals Stock's independent ON/OFF choice, restores it
     before Stock or Boot Settings routes, and keeps Rockbox's `0–220 ms`
     intensity separate. Focused validation passes `21/21`, repeat builds are
     exact, and guarded-writer validation passes `9/9`.
   - V3 passed both physical directions: Stock ON survived Rockbox `0 ms` and
     forced shutdown; Stock OFF survived Rockbox `90 ms`; re-enabling Stock did
     not alter Rockbox's saved `90 ms`. Sleep/wake remained normal.
   - SD evidence pairs all 18 Rockbox entries with 18 verified restores across
     both Stock states (`0` and `1`), with no failed write, incomplete restore,
     or armed journal left behind. Item 6 is complete.

7. [x] **Bluetooth**
   - Active work record: `BETA_2_07_BLUETOOTH.md`.
   - Open a stable Bluetooth Settings screen, pair a device, route playback over
     A2DP, verify media controls, disconnect/reconnect, and confirm wired-output
     fallback.
   - V92 proved immediate foreground Settings launch and pairing. V99 replaced
     that route with a delayed service-context launch and physically produced a
     brief glitch without opening Settings.
   - V1 restores a resolved synchronous foreground-Activity launch, adds legacy
     MediaTek A2DP state coverage, explicit disconnect-to-wired/local recovery,
     and focused SD diagnostics. It was superseded before flash when Wheel V2
     was reopened.
   - V2 retains the Bluetooth implementation unchanged and integrates it over
     accepted Wheel V3. Its repeat builds are exact, focused validation passes
     `19/19`, and guarded-writer validation passes `9/9`.
   - V2 physically passed with a JBL Flip 6: Bluetooth Settings opened cleanly,
     pairing and A2DP playback worked, Y2 controls and supported JBL remote
     controls worked, disconnect safely paused, manual Play resumed locally,
     reconnect transferred playback back to A2DP, and Back returned cleanly.
   - SD evidence identifies the exact V2 build and records two Settings
     launches, two A2DP connections, one disconnect with local-route fallback,
     successful reconnect refresh, remote media events, and no Rockbox crash or
     ANR. The Rockbox half passes.
   - Stock compatibility was not included in the original gate and is now
     reopened. Accepted integrated V2 left native Stock at `Connecting`, but a
     complete official Stock restore then discovered, paired, connected, and
     played through the same JBL. Stock controls, disconnect pause, automatic
     reconnect, and resumed JBL playback all passed. This proves an integrated
     build regression rather than a manufacturer limitation.
   - SD evidence from the integrated failure records the native Stock connect
     request being accepted, then failing while duplicate live collectors and
     repeated diagnostic snapshots held sustained load around 9–10. Bluetooth
     framework/APK/native files and the kernel are byte-identical to official
     Stock; the runtime diagnostic storm is the isolated material difference.
   - Stock V2 retains the native Stock Bluetooth screen and exact accepted V2
     system image, but quiesces route diagnostics at foreground readiness and
     reduces early diagnostics to one marker. Only two scripts inside boot and
     recovery change; both kernels and every other partition remain exact.
   - Stock V2 physically failed: an actively discoverable JBL did not appear
     during the initial native scan, Bluetooth off/on retry, or page reopen.
     Removing the diagnostic storm was therefore insufficient.
   - Exact comparison also rules out userdata. Stock V3 isolates the remaining
     runtime delta: once Stock Main is foreground it disables Rockbox's route,
     storage, and media receivers, force-stops Rockbox, and exits its persistent
     route guard. It restores those components at every boot and retains the
     accepted root USB broker.
   - Stock V3's isolation worked, but native discovery still failed when Stock
     was entered by Volume Up. A controlled route-map swap then booted the exact
     same image into Stock through normal no-button boot; JBL discovery,
     pairing, A2DP, controls, disconnect, and reconnect all passed. The sole
     remaining variable is Volume Up's MediaTek `FACTORY_BOOT` environment.
   - Stock V4 replaces that LK input with `ALARM_BOOT`, which loads normal boot
     without the factory/meta tag. The route script reconstructs Volume Up from
     `/proc/boot_mode`, preserving saved/default route semantics. Only LK and
     one script in boot/recovery change from V3; system, Stock, Bluetooth,
     userdata, and both kernels remain exact.
   - Stock V4 physically failed because Android correctly treated its
     `ALARM_BOOT` marker as a power-off alarm and opened the alarm screen. A
     pinhole reset recovered cleanly; V4 is rejected.
   - Stock V5 instead uses MediaTek `SW_REBOOT=3`, which loads ordinary
     `boot.img` without factory/meta or alarm behavior. The unchanged kernel's
     `/proc/boot_mode` default text (`UNKNOWN BOOT`) marks this otherwise
     unnamed mode, allowing the route script to reconstruct Volume Up and then
     apply its saved/default mapping.
   - Stock V5 physically proved its `SW_REBOOT` marker and reconstructed the
     correct Volume-Up Stock route, but the Rockbox HOME router recorded
     `stock route, no activity launched` and remained foreground as the black
     screen/upper-right artifacts. Stock Main never launched; V5 is rejected.
   - Stock V6 returns to the exact Stock V3 base (accepted Rockbox Bluetooth V2
     plus the passed Stock runtime isolation), retains only V5's bounded
     Volume-Up marker, and explicitly starts the signed Stock Main activity
     after the router accepts and blocks Rockbox on that route.
   - Stock V6 is ready for physical test at SHA-256
     `D729B48953235E5BA1E248CDE8D32469059675418B575541AFCE7DDF232220A3`.
     Focused validation passes 12/12, writer validation passes 9/9, repeat
     builds are byte-identical, and both full offline preflights report 12
     intended writes, zero protected overlaps, and no device access. Item 7
     remains open until native Stock and Rockbox both pass.
   - Stock V6 then passed both functional Bluetooth halves: native Stock
     discovery/pairing/A2DP/controls/disconnect/reconnect and no-button Rockbox
     reconnect/resume. It remains rejected because Stock exposed about nine
     seconds between animation release and its first real window, while the
     following Rockbox boot retained upper-right artifacts.
   - SD evidence shows the failed Rockbox handoff still had
     `com.innioasis.y2` alive after the paired JBL reconnected. That application
     unconditionally starts vendor `StateBarService`; the prior clean boot had
     no Stock process. The Rockbox single-framebuffer, full-refresh, and
     fullscreen repairs all remained present.
   - Stock V7 keeps native animation until Stock Main is foreground and
     isolated, and removes the hidden Stock process before Rockbox's complete
     framebuffer/root reveal. It changes only two scripts in boot/recovery
     from V6. SHA-256 is
     `1A66A8CD252F3D9997C411EA08991A19A74F8AB6C577530320492D88FA5BB0B8`;
     focused checks pass 10/10, writer checks pass 9/9, and repeat builds are
     byte-identical. Item 7 remains open for the clean Stock/Rockbox physical
     presentation regression.
   - Stock V7 physically reached Stock, but still dimmed and exposed an
     approximately five-second black interval before the language/Stock UI.
     It also did not initiate the normal Stock SD media scan and Music was
     empty. Boot presentation is retained as a final pre-release gate, while
     automatic Stock media indexing is an immediate functional blocker. V7 is
     not accepted or merged.
   - V7 SD evidence proves the first Stock start succeeded into Splash and the
     legitimate first-run language screen. The script incorrectly demanded
     exact Main foreground, relaunched Main ten times, failed its handoff, and
     reached the animation's 75-second fail-open. V8 removes that loop, starts
     signed Stock Splash once, and passively accepts signed Stock Splash,
     language, scan and Main states. Its focused validation passes 10/10,
     writer validation passes 9/9, and repeat SHA-256 is
     `98C09F61598C1E4D39009D28F0B3CFEE7FEC80CE6928A4A84AF1E59774A9504F`.
     Item 7 remains open for Stock automatic media scan, Bluetooth regression,
     and clean no-button Rockbox presentation.
   - V8 passed in both cold-boot orders across two flashes of that exact
     artifact. Stock automatically indexed media without a USB toggle; Stock
     and Rockbox each freshly handled the JBL path when tested first; their
     shared Android bond survived the UI handoff; A2DP playback, Y2 controls,
     disconnect pause, reconnect, and resumed A2DP playback passed in both UIs.
     Rockbox showed no upper-right artifacts in the presentation regression.
   - Four exact-build SD sessions confirm both Stock one-shot native Splash
     handoffs and both Rockbox handoffs completed foreground ownership, runtime
     isolation/hidden-Stock cleanup, and diagnostic quiescence without the V7
     relaunch loop or a route failure. Item 7 is complete.

8. [x] **PictureFlow artwork interoperability and cache stability**
   - Active work record: `BETA_2_08_PICTUREFLOW_CACHE_ARTWORK.md`.
   - Open and navigate PictureFlow without corrupt/glitched placeholder art.
   - Albums with real artwork must settle on the correct cover; faster
     adjacent-cover preloading while scrolling is explicitly deferred to Beta 3.
   - Verify cache generation/rebuild, corrupt-cache recovery, return to Rockbox,
     and stability after restart.
   - V1 adds versioned CRC-protected PFRAW files, real-cover on-demand recovery,
     exact visible-window residency, visible-cover retention, serialized frame
     rendering, and bounded cache diagnostics. Its older focused package is
     superseded.
   - Integrated V2 was rebuilt twice from accepted P01–P09 `main` and reproduced
     exactly. It differs from accepted P09 only at `system.img`; a full extracted
     filesystem comparison limits the payload delta to Rockbox.apk and its
     mirrored resource archive, whose only resource change is PictureFlow.
     Focused validation passes `16/16`; guarded-writer and execution checks each
     pass `7/7`. Physical qualification remains open.
   - V3 superseded V2 and was physically tested at SHA-256
     `6BDEA5A57E7AD5A598ABFFFC562FE56EB6B5F30FC85CE406B64E5ED80940E9AA`.
     It uses exact Integrity V3 as input, reproduced byte-for-byte across two
     clean builds, and passes Integrity `20/20`, P10 `17/17`, guarded writer
     `7/7`, and execution wrapper `7/7`.
   - Test representative artwork already visible in Stock, common embedded
     artwork supported by the Rockbox decoder, oversized artwork requiring
     bounded scaling, and an external `cover.jpg` case.
   - Document the accepted embedded/external artwork rules and provide useful
     missing/invalid-art diagnostics. Missing, malformed, oversized, or
     unsupported artwork must never crash playback, poison the cache, or become
     a persisted false-missing placeholder.
   - V3 failed physically during the first cache-version-6 rebuild with
     `Could not load the empty slide`. The preserved on-device cache proves the
     old 8-byte-header `emptyslide.pfraw` remained in place while the plugin
     reset `cache version` to `0` and exited. V3 must not be reused.
   - P11 must incorporate current `main`, safely replace or recover the stale
     empty-slide cache, rebuild twice, and record a new exact hash. This
     checkbox remains open until the complete physical
     carousel/cache/rebuild/restart and broadened artwork-interoperability
     sequence passes. If the current candidate exposes an unsupported case,
     implementation resumes and a new deterministic candidate is required.
   - V4 packaged the stale-cache repair but did not deploy it: mounted internal
     storage retained old plugin SHA-256 `405D1815...1AF5` because resource
     marker 25 still matched. Its repeated stage-5 error is not a valid V4-code
     result, and V4 must not be reused.
   - V5 deployed the exact plugin but failed at stage 5 with a recorded
     empty-slide decoder failure. V6 repaired stage 5 and opened the carousel,
     but physically failed cover retention: a real cover was evicted after only
     a few albums and a black slot appeared until PFRAW reloaded.
   - V7 is the current physical-test candidate at SHA-256
     `F623EDAD471B2014800CCC1FFA4A38F6BFFF281BF6404CB0E81306D08494D1B3`.
     It makes both companion bitmaps mandatory, advances the resource marker to
     28, rejects old cache with `PFR8`, protects the current cover plus three on
     each side in a 4 MiB plugin buffer, and uses the 192x192 SPYCE missing-art
     cover only for genuinely missing art. It reproduced exactly twice and
     passes P11 `20/20`, guarded writer `7/7`, and execution wrapper `7/7`.
     Physical testing opened a fundamentally working carousel, but the requested
     SPYCE missing-art image fell back to black and cover loading remained slow.
   - V8 retains the physically working carousel and changes only the missing-art
     resource contract: the same supplied flat pixels are stored as an
     uncompressed 192x192 24-bit BMP, cache version 9 / `PFR9` forces regeneration,
     and resource marker 29 forces installation. Its exact twice-reproduced
     candidate SHA-256 is
     `227C3EDED0EEE1E90D5DBFE9E56F979AA4AECB2FFC25619D4510810F15557768`.
     Focused validation passes `21/21`; guarded writer and execution wrapper pass
     `7/7` each.
   - V8 physically flashed with `STEP:DONE` / `PROGRESS:100`, reached Rockbox,
     and opened a functional PictureFlow carousel. The missing-art slide remained
     plain black. The project owner accepted the Beta 2 gate on that functional
     result and deferred both the branded SPYCE missing-art slide and faster
     adjacent-cover loading to Beta 3. P11 is complete for Beta 2.

9. [x] **User data and configuration preservation**
   - Preserve existing music, database files, Rockbox settings, selected theme,
     and installed/third-party themes across focused development updates and the
     final Beta V2 installation.
   - P09 passed on the exact integrated candidate. Immutable before/after
     manifests covered 2,998 files with zero missing, changed, or added files;
     music, database, settings, selected theme, and theme assets all reported
     preserved.
   - The cold-boot regression retained MacClassic-Dark, the functional database
     and known SD-card playback, the saved silent `0 ms` wheel setting, and all
     seven installed themes. iClassic-MOD loaded correctly and MacClassic-Dark
     restored cleanly.
   - P17's final writer preserved CACHE, USRDATA, PRELOADER, partition tables
     and protected ranges. The only system-filesystem delta was Rockbox.apk;
     known SD playback and Database navigation passed after installation.
     Combined with P16's immediate protected-range comparisons and complete
     route/storage regression, the final installation preservation proof
     passes.

10. [x] **Centre-button screen wake — final integrated pass**
    - Active work record: `BETA_2_10_CENTRE_BUTTON_WAKE.md`.
    - Wake must be responsive, return to the previous screen, cause no
      select-through, and never interrupt playing audio.
    - V98 physically demonstrated the complete behavior: audio continued
      through sleep and one short Centre press returned directly to Now Playing
      in just under one second without visible navigation or select-through.
    - P02 confirms that V99 inherits the complete implementation with no new
      runtime delta. Its dedicated deterministic source contract passes
      `12/12`; the project owner accepted the evidence-only branch and it is
      merged into local `main`.
    - Final P17 regression passed on the exact integrated candidate: audio
      continued through Power sleep and a single short Centre press returned
      directly to Now Playing without select-through.

11. [x] **Back/Menu navigation from Now Playing — final integrated pass**
    - Short press returns directly to the Rockbox root.
    - Long press deliberately returns to the previous browsing context.
    - P03 confirms the inherited Back/Menu mappings and accepted prior physical
      evidence. The evidence-only branch is merged into local `main`.
    - The 2026-08-22 extension retains short-Centre play/pause and adds a
      one-second Centre hold for the standard Now Playing context menu,
      including Bookmarks. Its expanded deterministic contract passes `12/12`;
      physical regression remains open on the next integrated P11 candidate
      and the exact final candidate.
    - Final P17 physical testing passed short Back/Menu and long Back/Menu but
      failed long Centre: no context menu opened. The source-integrated keymap
      was correct, but Android emitted the repeat without the prerequisite
      Centre down. The focused repair now emits down/repeat/release around the
      one-second hold while preserving short Centre and wake-only suppression;
      its updated navigation contract passes `13/13` and Centre-wake regression
      passes `12/12` offline. A newly hashed physical candidate is required.
    - P17 Centre Context V1 was hash-bound for that retest at SHA-256
      `B9F0A4459B3C3DE0E9F5A6C99EC2F3246492EA065E43FF5996A5BEB0777D026E`.
      Its two APK and package builds are byte-identical, complete filesystem
      delta is only `/system/app/Rockbox.apk`, focused checks pass `18/18`, and
      the state-preserving guarded writer passes `5/5`.
    - The exact candidate then passed physically. Short Centre paused/resumed
      once; a one-second Centre hold opened the standard context menu once with
      Bookmarks and no release select-through; Centre sleep/wake and both
      short/long Back behaviors passed. The clean final cold boot reached
      responsive Rockbox root in 28 seconds with no artifacts.

12. [x] **Volume-button long-press track skipping**
    - The option must remain under Playback Settings.
    - With it disabled, short and long presses must only change volume.
    - With it enabled, short presses change volume and long presses perform
      previous/next track without accidental repeats or stuck input.
    - V99 passes setting placement. P12 V1–V4 proved awake behavior and the
      raw-key/JNI boundaries but failed screen-off skipping.
    - V5 replaces the unproven implicit helper broadcast with an explicit
      Rockbox receiver, bounded wake lock and persistent SD transport log. Its
      twice-reproduced package SHA-256 is
      `1127A6E7B9009EC31B37C080F914B5E433848CC7A579B926D7E4CB16AE1BC491`;
      focused validation passes `12/12` and the guarded writer passes `7/7`.
      Physical qualification passed: enabled and disabled behavior worked
      awake and asleep, restart persistence passed, and Stock retained normal
      short/held volume-only controls.

13. [x] **Boot Settings and route persistence — final integrated pass**
    - Fixed Volume-Down Boot Settings and the derived opposite-player Volume-Up
      route must remain reliable and non-editable.
    - Save each Normal Boot choice and prove it survives restart and cold boot
      without lockout.
    - Focused pass uses retained physical evidence: released V88 proved both
      saved maps and route consumption; V96 proved unchanged-Rockbox save,
      automatic restart, Volume-Up Stock, and later no-button Rockbox cold boot;
      V98 proved the minimal Volume-Down UI and saved-Stock restart.
    - Integrity V3 repaired the combined-build saved-Stock plus Volume-Up
      Rockbox regression. The exact current-boot map authenticated, the real
      Rockbox activity became foreground, and the project owner observed no
      upper-right artifact, black stranding, or timeout. V3 is the accepted
      development baseline.
    - P16 completed the final integrated regression: three consecutive
      Volume-Down cold boots reached Boot Settings, selection movement passed,
      saved Stock dispatched cleanly, saved Rockbox dispatched cleanly, and the
      final sleep/wake matrix passed with Rockbox left selected.
    - Fastboot and the simultaneous-volume chord are outside Beta V2 scope;
      they are neither a release feature nor a required physical check.

14. [ ] **FM radio**
    - **Deferred to Beta V3; still in progress.** Completion resumes when
      Innioasis releases a Y2 software version with demonstrably working FM
      radio. P13 does not block the remaining Beta V2 gates, and none of its
      rejected implementation is merged into the post-P12 `main` baseline.
    - Open the actual FM application, tune and seek stations, verify antenna and
      audio routing, control volume, and return cleanly to Rockbox.

15. [x] **Stock rollback and recovery**
    - Complete and document a guarded Stock rollback and recovery test without
      damaging protected ranges or losing the known recovery path.
    - Final P16 V2 control package SHA-256:
      `52c3b0a6c18f64505266a91340f3dacc08140c801ad69c33575996be7fb2d6bc`.
      It rebuilt identically twice and passes `16/16` offline checks with no
      device access.
    - The first physical action is a read-only capture of `PROTECT_F`,
      `PROTECT_S`, and `EXPDB`. Stock rollback, the second capture, accepted
      P15 reinstall, and the final capture are separate gated operations.
    - Both isolated post-write comparisons passed byte-identically. Official
      Stock regression and the exact accepted P15 Rockbox/Stock/Boot Settings,
      playback, sleep/wake and USB regression all passed.
    - Evidence:
      `Progress logs/p16-v2-physical-pass/evidence-summary.md`.

16. [x] **Final reproducibility, safety, and release evidence**
    - Rebuild the exact final candidate deterministically.
    - Pass all offline validators, guarded-writer checks, full physical
      regression, safety/recovery checks, and final documentation review.
    - Record immutable hashes and physical results before approving Beta V2.
    - P17 initially reconstructed the physically accepted candidate twice at
      SHA-256
      `D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5`,
      but the final long-Centre physical failure supersedes it for release.
    - The former Updater CE `rom_y2.zip` rebuilt byte-identically at
      SHA-256
      `C75168837BC64BA13BCE18C5D985B94411966AE583E57D41CC02977783B3AA90`;
      it is also superseded. New deterministic hashes and physical acceptance
      are required before the release gate can pass.
    - The corrected final sparse candidate reproduced twice at SHA-256
      `B9F0A4459B3C3DE0E9F5A6C99EC2F3246492EA065E43FF5996A5BEB0777D026E`
      and physically passed its guarded five-target flash, all five complete
      readbacks, 28-second clean boot and focused input regression.
    - Its corrected Updater CE `rom_y2.zip` reproduced byte-identically twice
      at SHA-256
      `22195AB5EF775585D73929C05B2FED28BB497C150705A91CC484A02308EB2A46`.
      The exact merged-source release directory then passed `12/12`, including
      complete asset hashes, ZIP CRCs, sparse/raw format separation, checksum
      coverage, sanitized public metadata and source packaging. P17 is closed.

17. [ ] **Public updater and distribution-path safety qualification**
    - This gate was added after the two 2026-09-01 Windows field failures.
    - Complete every requirement in
      `BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md`.
    - Acknowledge the exact safety-gate document commit and SHA-256 before the
      next public/tester release candidate is compiled or packaged.
    - Replace the destructive full-format custom-beta path with a guarded,
      state-preserving update path, while keeping exact official Stock recovery
      separate.
    - Physically qualify the exact distributed archive through Windows and
      macOS independently. CLI runtime testing is not a substitute.
    - Keep every project-owned flash asset, catalogue entry, and mirror input
      offline until exact-path physical qualification passes.
    - Current status: release-blocking; no Beta V2 flash artifact is approved
      for publication.

## Outside the Beta V2 and Beta V3 release gates

- Power-button Rockbox hold/lock and full-wheel unlock work is cancelled.
- Wi-Fi research is retained but implementation is parked indefinitely until
  community demand justifies it.
- The previous Updater CE packaging decision is rejected after two physical
  Windows failures. Public installer qualification is now release-blocking
  item 17 and may not be deferred to a later beta.
- Boot presentation and startup duration remain owned by Beta V2 P14; do not
  duplicate that work in Beta V3.
- The separately observed power-down-animation glitch is accepted for Beta V2
  and is explicitly retained under Beta V3 baseline/non-regression gate 1.

## Completed evidence retained for Beta V2

- [x] Track Seeking is built, physically passed, and merged. Holding Previous
  seeks backward, holding Next seeks forward, and release stops seeking. The
  project owner reconfirmed both directions on 2026-08-21 while playing a
  database-selected track on the current integrated Y2. This addresses the
  request from the public Beta V1 Reddit discussion. Detailed record:
  `BETA_2_TRACK_SEEKING.md`.
- [x] Integrity V3 is the physically accepted development baseline for P11
  onward. Exact package SHA-256 is
  `0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C`;
  deterministic validation passed `20/20`; guarded flashing and the focused
  clock, saved-route, USB-return, feedback and playback regression passed.
- [x] V99 guarded physical flash completed with `STEP:DONE`, `PROGRESS:100`,
  partition-table verification, protected auxiliary resets suppressed, and no
  unnecessary PRELOADER rewrite.
- [x] V99 corrected the top-level Settings labels and actions: Bluetooth, FM
  Radio, and Android System Settings are visible; duplicate Restart Rockbox is
  absent.
- [x] Volume Long-Press Track Skip is visible under Playback Settings.
- [x] V99 normal boot reached the Rockbox root UI with MacClassic-Dark retained.
- [x] V99 deterministic offline candidate gates passed: runtime/package `9/9`,
  guarded writer `7/7`, and execution wrapper/launcher `7/7`.
- [x] Boot-feedback v2 guarded flash completed with `STEP:DONE`,
  `PROGRESS:100`, and verified partition tables; immediate haptic and visible
  SPYCE feedback began together on the no-button cold boot.

## Beta V2 approval

- [x] Every release-blocking checkbox above is complete with recorded physical
  evidence.
- [x] No unresolved regression or release-safety exception remains. Explicitly
  accepted Beta V3 deferrals are not Beta V2 blockers.
- [x] Final candidate hashes match the physically accepted build.
- [x] Project owner explicitly approves Beta V2 shipment and instructed the
  release process to continue through public posting.

All four approval boxes are complete. Beta V2 was published as the
`v0.2.0-beta` GitHub prerelease on 2026-09-01. All 14 uploaded asset states
and server-computed SHA-256 digests were verified against the local release
set. Current feedback is tracked in GitHub issue #9; the direct Updater CE
catalogue change is ready for review in
`y1-community/Innioasis-Updater#42`.
