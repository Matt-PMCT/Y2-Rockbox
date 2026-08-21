# Y2 Rockbox Beta v1.2.0 (Second Beta) Release Checklist

Version naming: this document's historical shorthand `Beta 2` means the second
public beta, version `v1.2.0`. The next planned gate is Beta `v1.3.0`, tracked
separately in `BETA_V1_3_0_GATE_FEATURE_LIST.md`.

Status: **RELEASE BLOCKED**

This is the authoritative checklist for the next Y2 Rockbox beta release.
Reference this document when selecting, developing, testing, or closing work.

Execution priority is defined in `BETA_2_GATE_EXECUTION_ORDER.md`. Original
gate numbers below are stable historical identifiers and no longer imply work
order. `AGENTS.md` defines the mandatory isolated-worktree rules for parallel
branch agents.

**Do not ship, publish, tag, or describe Beta 2 as complete while any checkbox
in Release-blocking work remains open.** An item may be checked only after its
complete acceptance criteria have passed on physical hardware and the result is
recorded here. Offline implementation alone is not a pass.

Focused implementation may occur in parallel only in separate Git worktrees.
Integration, candidate building, device work, and physical acceptance proceed
sequentially in the P01–P16 order. Intermediate development images are test
builds, not Beta 2 releases.

A historical focused physical pass is retained as evidence, but it is not a
final pass after later integrated changes affect the same boot, route, Android
process, system-image, USB, or presentation boundary. Such gates remain open
until they pass again on the exact integrated release candidate.

## Release-blocking work

1. [ ] **Boot feedback, presentation, and startup duration**
   - Active work record: `BETA_2_01_BOOT_FEEDBACK_PRESENTATION.md`.
   - Backlight, first haptic, and normal-brightness animation must begin together
     without an apparently dead or backlight-only interval.
   - Animation must run continuously into the selected UI without a static or
     dim logo, black gap, restart, title glitch, or menu artifact.
   - Verify no-button Rockbox, Volume-Up Stock, and Volume-Down Boot Settings.
   - V99 fails: the backlight appears about four seconds before the haptic and
     animation.
   - v2 passed immediate coordinated haptic/visible-frame feedback, but failed
     overall: the frame remained static for about four seconds, and the later
     animation dimmed, glitched, restarted, and ran another 5–10 seconds before
     Rockbox. Beta 2 issue 1 remains open.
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
     are again a Beta v1.2.0 release gate.
   - Overlay V6 timing evidence measured about 68 seconds on its first boot,
     including Android reconciliation of 81 changed system packages and 79
     pre-dex operations. A second cold boot without reflashing still required
     about 38 seconds, confirming that ordinary startup also fails this gate.
   - Target: usable Rockbox root UI in under 10 seconds from Power. Hard
     acceptance ceiling: 15 seconds. The deep-dive starts immediately after
     item 4 passes and must profile the complete preloader, LK, init, Android,
     route, Rockbox-service, native-main, and first-root-frame critical path.

2. [ ] **USB Storage screen on the first cable connection — focused pass;
   final integrated regression open**
   - Verify first insertion from both Rockbox and Stock, including after a cold
     boot. Charging without the USB Storage screen is a failure.
   - Physical pass on accepted v6 baseline: Rockbox displayed USB Storage after
     about three seconds on the first insertion; Stock displayed it after about
     four seconds on the first insertion with `Turn on USB storage` active.
     Direct unplug returned immediately and cleanly to each route's root UI.

3. [ ] **Clean USB storage lifecycle on both routes — focused pass; final
   integrated regression open**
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

4. [ ] **Rockbox-only suppression of unwanted Stock overlays — focused pass;
   final cross-route regression open**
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
     launch. This focused result remains accepted evidence.
   - Later Bluetooth integration changes boot routing, Stock process isolation,
     animation release, and hidden Stock-process cleanup. Item 4 is therefore
     deliberately reopened as P14, the final combined Rockbox/Stock behavior
     regression before rollback and release evidence.

5. [ ] **Time and date saving and persistence — focused pass; final integrated
   regression open**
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
     non-working `System → Restart Rockbox` action is deferred to v1.3.0. This
     is retained as a focused pass; the P10 integrated regression remains open.

6. [ ] **Wheel vibration intensity — focused pass; final integrated regression
   open**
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
     or armed journal left behind. This is retained as a focused pass; the P11
     integrated regression remains open.

7. [ ] **Bluetooth — active combined Rockbox/Stock integration gate (P01)**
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
     ANR. This closes the Rockbox-only half, not the combined gate.
   - The original physical test omitted native Stock Bluetooth. Official Stock
     later proved the same JBL discovery, pairing, A2DP, controls, disconnect,
     and reconnect path works, while the integrated image failed it. The gate
     was correctly reopened as an integration regression.
   - Stock V6 produced a combined image on which native Stock Bluetooth and the
     following no-button Rockbox Bluetooth regression both functioned. It is
     not accepted because Stock exposed a long black handoff and the following
     Rockbox boot retained upper-right Stock-process artifacts.
   - Stock V7 preserves both functional Bluetooth implementations and changes
     only route/presentation cleanup in boot and recovery. Offline focused and
     guarded-writer checks pass. Physical presentation plus complete Stock and
     Rockbox Bluetooth regression remain required before item 7 can close.

8. [ ] **PictureFlow artwork and cache stability**
   - Active work record: `BETA_2_08_PICTUREFLOW_CACHE_ARTWORK.md`.
   - Open and navigate PictureFlow without corrupt/glitched placeholder art.
   - Covers must remain visible while scrolling and after revisiting albums.
   - Verify cache generation/rebuild, corrupt-cache recovery, return to Rockbox,
     and stability after restart.
   - V1 adds versioned CRC-protected PFRAW files, real-cover on-demand recovery,
     exact visible-window residency, visible-cover retention, serialized
     foreground rendering, and focused cache diagnostics. Its candidate changes
     only `system.img` from accepted Bluetooth V2; focused checks pass `19/19`
     and guarded-writer checks pass `9/9`. Physical qualification remains open.

9. [ ] **User data and configuration preservation**
   - Preserve existing music, database files, Rockbox settings, selected theme,
     and installed/third-party themes across focused development updates and the
     final Beta 2 installation.
   - V99 has already preserved MacClassic-Dark; the complete data gate remains
     open until all listed data is checked.

10. [ ] **Centre-button screen wake**
    - Wake must be responsive, return to the previous screen, cause no
      select-through, and never interrupt playing audio.

11. [ ] **Back/Menu navigation from Now Playing**
    - Short press returns directly to the Rockbox root.
    - Long press deliberately returns to the previous browsing context.

12. [ ] **Volume-button long-press track skipping**
    - The option must remain under Playback Settings.
    - With it disabled, short and long presses must only change volume.
    - With it enabled, short presses change volume and long presses perform
      previous/next track without accidental repeats or stuck input.
    - V99 passes setting placement; functional testing remains open.

13. [ ] **Boot Settings and route persistence**
    - Fixed Volume-Down Boot Settings, Volume-Up Stock, and both-volume fastboot
      safety must remain reliable and non-editable.
    - Save each Normal Boot choice and prove it survives restart and cold boot
      without lockout.

14. [ ] **FM radio**
    - Open the actual FM application, tune and seek stations, verify antenna and
      audio routing, control volume, and return cleanly to Rockbox.

15. [ ] **Stock rollback and recovery**
    - Complete and document a guarded Stock rollback and recovery test without
      damaging protected ranges or losing the known recovery path.

16. [ ] **Final reproducibility, safety, and release evidence**
    - Rebuild the exact final candidate deterministically.
    - Pass all offline validators, guarded-writer checks, full physical
      regression, safety/recovery checks, and final documentation review.
    - Record immutable hashes and physical results before approving Beta 2.

## Deferred until after Beta 2

These items are intentionally outside the Beta 2 release gate. Do not silently
move them into Beta 2 or mark them complete without an explicit scope decision.

1. [ ] **Power-button Rockbox hold/lock and full-wheel unlock gesture**
2. [ ] **Wi-Fi settings and scan/join/reconnect/sleep qualification**
3. [ ] **Public update-safe installer/patcher that preserves user data**
4. [ ] **Beta v1.3.0 boot-animation polish: immediate motion, shorter duration,
   and no dimming before UI handoff**

## Completed evidence retained for Beta 2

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

## Beta 2 approval

- [ ] Every release-blocking checkbox above is complete with recorded physical
  evidence.
- [ ] No unresolved regression or release-safety exception remains.
- [ ] Final candidate hashes match the physically accepted build.
- [ ] Project owner explicitly approves Beta 2 shipment.

Until all four approval boxes are checked, the release status remains
**RELEASE BLOCKED**.
