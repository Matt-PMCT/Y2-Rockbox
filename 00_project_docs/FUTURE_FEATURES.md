# Y2 Rockbox Pre-Release Future Features

Newest updates go at the top of this file. Add new ideas using the template at the end.

> **Historical feature record.** Prior version-specific sequencing is preserved
> as evidence. Current priorities and release gates are governed by
> `BETA_2_RELEASE_CHECKLIST.md`. Beta v1.2.0 must not ship until every checkbox in
> that document's release-blocking section is complete. This file remains the
> historical issue record and source context.

## 2026-08-14 - Beta v1.3.0 Community Feedback Intake

Source: [Rockbox for the Innioasis Y2 - Public Beta v0.1.0 Reddit thread](https://www.reddit.com/r/innioasis/comments/1v9rs6u/rockbox_for_the_innioasis_y2_public_beta_v010/),
including comments visible through 2026-08-14.

This intake has been compared item-by-item with the second-beta (`v1.2.0`)
release gate. The uncovered work is now authoritative in
`BETA_V1_3_0_GATE_FEATURE_LIST.md`. It does not move an existing v1.2.0 gate
into v1.3.0. Bluetooth and baseline PictureFlow stability remain v1.2.0 work
under `BETA_2_RELEASE_CHECKLIST.md`; their entries below are additional
usability and compatibility follow-ups only.

### Beta v1.3.0 feature and fix register

1. **Equalizer crash recovery and settings safety — critical.** A tester
   reported that changing any equalizer setting caused Rockbox to crash, and
   that MP3 playback then immediately crashed/rebooted even after reverting the
   setting; reflashing was their only known recovery. Reproduce with every EQ
   band, preset, enable/disable, reset, Rockbox restart, and cold boot. Reject
   invalid persisted DSP state, make Reset EQ recover without a reflash, and
   retain a fail-safe path that starts playback with EQ bypassed if saved
   settings cannot be loaded safely.
2. **Lyrics support and discoverability.** A tester could not find lyrics while
   music was playing. Prove synchronized and plain-text lyric behavior on the
   480x360 Now Playing screen, define supported embedded/sidecar formats and
   filename rules, add an obvious hardware-button/menu route, and document the
   workflow. Missing or malformed lyrics must not affect playback.
3. **360p theme compatibility, labelling, and diagnostics.** Multiple testers
   tried themes that rendered at the wrong scale and asked whether the build is
   240p or 360p. Identify the Y2 build prominently as native `480x360`, publish
   a curated compatible theme set, and add a preflight/diagnostic that explains
   missing assets, wrong viewport dimensions, unsupported 240p layouts, and
   incomplete `.rockbox` directory copies. Investigate an optional host-side
   240p-to-360p conversion assistant without silently rewriting a user's theme.
4. **Album-art normalization and PictureFlow interoperability.** Testers
   reported that art visible in Stock was missing from Rockbox Now Playing and
   PictureFlow, leading them to manually downscale covers. After the v1.2.0
   cache-corruption/rendering gate passes, accept common embedded cover formats,
   safely scale oversized art within bounded memory, document when PictureFlow
   requires external `cover.jpg`, and offer deterministic cache rebuild and
   missing-art diagnostics. A large or malformed cover must never crash or
   poison the cache.
5. **Library ordering and persistent navigation.** Community discussion values
   Rockbox primarily for predictable organization compared with Stock's upload-
   time ordering. Qualify track-number, disc-number, album, artist, filename,
   and M3U order on large internal/microSD libraries; preserve the selected sort
   and browsing context across restart; and add fast alphabetic navigation so
   large collections do not require long wheel scrolling.
6. **Backup, restore, and update guidance in the installer.** Comments showed
   uncertainty about whether “back everything up” means music, internal storage,
   the operating system, or the microSD card. Add a preflight inventory that
   names each affected storage area, requires a verified user-data backup,
   confirms that official recovery is available, explains what a flash erases,
   and produces a human-readable backup/restore receipt. This complements, and
   does not replace, the existing update-safe installer and rollback gates.
7. **Portable upstream contribution plan.** A commenter asked for the work to
   be upstreamed. Split generic Android/Rockbox fixes from Y2-only firmware,
   routing, and hardware policy; document the delta against the active
   `rockbox-y1/rockbox` lineage and official Rockbox; add focused tests; and
   prepare reviewable patches where maintainers consider the changes in scope.
8. **Community 480x360 theme channel.** Preserve and document community interest
   in PodOne and other minimal iPod-style ports. Define contribution rules,
   screenshots, asset/licence checks, resolution metadata, and a compatibility
   smoke test so community themes can be distributed without bundling broken or
   incomplete payloads.

### Feedback already owned elsewhere

- Bluetooth was reported non-functional. Pairing, A2DP, controls, reconnect,
  and wired fallback remain Beta v1.2.0 release-blocking item 7.
- Missing/corrupt PictureFlow art remains Beta v1.2.0 release-blocking item 8;
  Beta v1.3.0 gate item 5 expands format handling and user diagnostics after
  stability.
- Mac installation was initially reported unavailable, then confirmed working
  in a later comment. Retain it as a regression platform, not a new feature.
- One manually installed-theme report was withdrawn by its author after they
  found their own installation mistake. It is evidence for clearer diagnostics,
  not a confirmed theme-loader defect.
- Questions about Android hosting versus bare-metal Rockbox are documentation
  feedback; the current Android-hosted architecture remains intentional.

## 2026-08-07 - Active Future-Fix Register

V99 implementation update (2026-08-13): a complete physical-test candidate is
built for all non-deferred defects. Menu/resource alignment, time/date broker,
wheel-haptic zero, Bluetooth/FM handoff, PictureFlow cache handling, and USB
first-connect/disconnect repairs pass offline validation. Items already passed
on V98 are retained and user configuration/theme preservation is explicit.
Nothing is marked physically resolved until the V99 flash and one-step-at-a-time
device checklist passes. Items 12, 15, and 17 remain the only deferred work.

This is the consolidated unresolved list after the V96 physical test. Older
version-specific sections below remain historical evidence and must not hide
these current items.

Items 1-11, 13-14, 16, and 18-20 are assigned to the next integrated
physical-test candidate and its associated safety/release work. Power-button
hold/lock with wheel unlock (item 12), Wi-Fi (item 15), and the public
update-safe installer (item 17) are explicitly deferred to future development.

1. Continuous normal-brightness boot animation with no initial static logo,
   ending dim logo, black gap, or upper-menu artifact. Mandatory before the
   next physical-test build: V98 still has delayed first display, unreliable
   initial power-on response, a black/glitched interruption, and animation
   restart. Required sequence: immediate first haptic plus immediate animation;
   on no-button boot, a second haptic at Rockbox readiness followed directly by
   Rockbox title and root; on Volume-Up/Volume-Down boot, a second haptic tells
   the user to release held buttons before a direct animation-to-Stock or
   animation-to-Boot-Settings handoff. Do not carry the V98 boot path forward
   unchanged. A cold V98 Volume-Up test confirms roughly ten seconds with no
   backlight, animation, or haptic before Stock appears, despite correct route
   selection; Volume Down similarly remains lifeless for roughly sixteen
   seconds before cleanly reaching Boot Settings. The defect affects all
   power-on routes.
2. USB-storage screen launch on the first cable insertion.
   Passed on the V98 Rockbox route; failed on Stock, which charges but shows no
   storage screen on its first insertion. The screen appears on the second
   insertion, isolating a first-connect race/state defect.
3. Clean USB enable/eject/disable/unplug behavior on both Rockbox and Stock
   routes.
   Rockbox first-connect, dual-volume mount/eject, and controlled disable/rebuild
   pass V98. Rockbox-route cable unplug raises `Unfortunately, Y1 has stopped`;
   Rockbox survives behind the dialog, but the stock-process crash must be
   fixed. Direct unplug without first enabling mass storage passes, isolating
   the crash to the completed enable/unmount/disable/rebuild sequence. The
   Stock route fails at its first storage-screen launch, but its second-insertion
   dual-volume export, host eject, device disable, and clean unplug pass.
   Unexpected Stock selection beeps appeared and persisted during navigation
   until shutdown; this unwanted feedback regression also requires diagnosis.
4. Rockbox-route suppression of unwanted Stock database/media-scan overlays
   without stopping required Android media services.
   After V98 saved Normal Boot as Stock and restarted, storage-changed popups
   appeared over the Stock root: foreground `Media Scan` (Menu continues it in
   the background), followed by `Storage has changed. Would you like to rescan?`
   with Yes/No. These are expected Stock media-management surfaces; suppress
   unwanted overlays only on Rockbox without disabling Stock scanning.
5. Time and date save, live clock advance, and persistence across sleep,
   complete power-off, Rockbox boot, and Stock boot. V98 save fails with
   `Time/date not saved, check debug log` and resets to the 2022 default. Its
   SD marker proves the request reaches Java but Android denies `SET_TIME`.
6. Wheel haptic intensity with a real `0 ms` off state, clearly different
   non-zero levels, immediate preview, and persistence after restart. V98
   accepts `0 ms` in the menu but the next wheel movement still vibrates; the
   marker logs zero correctly and no subsequent Rockbox haptic call, isolating
   the buzz to a second/system feedback source that must also be disabled.
7. Bluetooth Settings entry, pairing, A2DP playback routing, media controls,
   disconnect/reconnect, and wired-output fallback. V98 glitches and does not
   leave a usable Bluetooth Settings screen. The correct Android settings
   activity starts, but Rockbox resumes roughly 3.3 seconds later; repair the
   foreground ownership handoff.
8. PictureFlow menu access, rendering, cache actions, navigation, and return
   to Rockbox without instability. V98 displays a persistent narrow column of
   random pixels for `AVICII (01)`. Its album PFRAW or the shared missing-art
   PFRAW is malformed; the loader does not validate header, dimensions, file
   length, or full reads. Cache invalidation, validation, and a deterministic
   safe placeholder are required.
   Valid covers also disappear during scrolling because a nonresident RAM
   slide is immediately replaced by the placeholder while the low-priority
   loader reads its disk PFRAW. Pin visible slides, synchronously load the new
   center, prefetch by direction, and never use missing-art UI for a transient
   RAM miss.
9. Current-build theme installation and persistence without losing existing
   music, configuration, database files, or third-party themes.
   V98 exposes all seven expected themes, and `MacClassic-Dark` survives both a
   Rockbox restart and a full shutdown/cold boot; existing music also remains
   present. Installation and persistence pass V98.
10. Faster Centre-button screen wake, with no select-through or interrupted
    playback. Functionally passed on V98 at just under one second; further
    latency reduction is optional polish.
11. Direct Back/Menu navigation from Now Playing to the Rockbox root while
    retaining deliberate access to the previous browsing context. Physically
    passed on V98: short press reaches root and long press returns to Files.
12. Power-button Rockbox hold/lock plus a deliberate full-wheel unlock gesture;
    deferred to future development.
13. Optional volume-button long-press track skipping without changing
    short-press volume behavior. V98 short presses pass, but the setting is not
    visible; move it under Playback Settings in the next build.
14. Complete volume-only Boot Settings behavior and non-lockout mapping rules,
    while retaining fixed Volume-Down settings.
    V98's page exposes only the Normal Boot choice (`Rockbox`/`Y2 Stock`) plus
    `Save & restart`; Volume Up and Volume Down remain fixed and non-editable.
    Saving `Y2 Stock` physically passed and the following no-button restart
    reached Stock after an approximately four-second pre-reboot delay.
15. Wi-Fi Settings entry and full scan/join/reconnect/sleep qualification.
16. FM radio launch, tuning, antenna, audio-route, volume, and clean-return
   qualification. V98 incorrectly opens Bluetooth Settings. Its SD marker
   contains no FM bridge request, so repair visible-menu dispatch first; also
   remove the unsafe broad `com.innioasis.y1` package fallback.
17. Update-safe/public installation that preserves user data and generates a
    validated package from an official user-supplied Y2 firmware package.
18. Fix the guarded launcher's post-success zsh `status` variable error and
    retain the single-process no-cleanup writer guarantees.
19. Complete guarded Stock rollback and recovery qualification.
20. Complete cross-platform reproducibility, release checklist,
    public-history, security, and recovery documentation.

### Deferred to future development

- Wi-Fi Settings entry and full scan/join/reconnect/sleep qualification.
- Public update-safe installer/patcher that preserves user data and builds
  from an official user-supplied Y2 firmware package.
- Power-button Rockbox hold/lock plus a deliberate full-wheel unlock gesture.
- Re-evaluate an optional service/fastboot entry only after the beta route and
  recovery behavior are stable. It has no current button contract.

### Next integrated physical-test scope

- Every non-deferred item in the active register above, including boot/USB
  polish, time/date, haptics, Bluetooth, PictureFlow, themes,
  wake/navigation, optional volume long-press, Boot Settings, FM,
  guarded-launcher cleanup, and the applicable rollback/release-safety checks.

### V97 implementation status

V97 passed guarded installation and reached the Rockbox root, but its first
physical boot failed item 1's presentation gate. Items 12, 15, and 17 remain
deferred and are not part of the active physical-test scope. Work has started
on every non-deferred active item, with these boundaries:

- Candidate fixes are built for the boot presentation, first-connect Stock
  USB screen, direct Now Playing root navigation, optional volume long-press
  track skip, FM component probing, and guarded-launcher `status` failure.
- Existing time/date, wheel-haptic, Bluetooth/A2DP, PictureFlow, theme,
  Rockbox-route overlay suppression, and volume-only Boot Settings work is
  retained for physical requalification on V97.
- USB lifecycle, centre wake, Stock rollback, and release/recovery work have
  begun as physical qualification or probe tasks.
- The focused V98 item-1 repair is built and passes its offline package,
  guarded-writer, and execution-wrapper gates. It is not physically accepted
  until a guarded flash proves direct normal-brightness animation-to-root
  handoff.

## 2026-08-07 - Next-Build Continuous Boot Animation Gate

V96 physically retains two unwanted branding transitions: a static SPYCE logo
before the animation and a dim static logo after it. The next build must remove
both transitions. From the first visible frame, the screen must show the SPYCE
animation at normal brightness, run it smoothly and continuously while Android
and the selected route become ready, then hand directly to either Stock or
Rockbox without a static-logo pause, black gap, dim frame, or upper-menu
artifact.

This is a next-build acceptance gate for both no-button Rockbox and Volume-Up
Stock boots. It must not change the fixed Volume-Down Boot Settings route.

## 2026-07-19 - V66 Regression; V67 Integrated Theme Gate

V66 retained the core V65 functions but regressed clean presentation. Its new
quiescence fast window was unpaced, and immediate service destruction could bypass the
stock service's dialog-cleanup path. The storage-changed prompt also comes from
`BootCompletedReceiver`, not the scan service.

V67 paces the guard, preserves service cleanup, and dismisses only an exact focused
stock window before restoring Rockbox. Its physical gate also selects SNAZZ3, completes
USB return, powers off fully, and proves the theme remains selected on the next cold
Rockbox boot.

Theme persistence itself is already implemented and physically proved by V62. The
remaining release requirement is a non-destructive public update/install profile that
preserves the existing `.rockbox` tree and settings without requiring the development
stock-baseline process.

## 2026-07-19 - V65 Unplug Gate Passed; V66 Route Quiescence

V65 physically passed both clean-unplug paths without visible stock root UI and
preserved playback, volume, sleep/wake, power-menu, and USB behavior.

The remaining media/storage dialog is now attributed to the exact stock
`DatabaseRefreshService`, not Android's required media provider. V66 therefore uses a
bounded Rockbox-route-only cancellation/stop of that service after real boot
completion. The stock process, HOME task, platform services, and V65 unplug response
remain intact.

The observed brief upper-menu artifact remains display/framebuffer polish. It is not
combined with V66. Device-wide centre wake remains V67, and editable volume-only Boot
Settings remains V69.

## 2026-07-18 - V64 Unplug Evidence; V65 Android-Side Response

V64 proved its cable-session latch and disconnect re-arm, but stock still rendered for
about one second because its in-process `BATTERY_CHANGED` handler ran before the shell
guard's later kernel-state response. V65 moves only that response into Rockbox's live
battery receiver and retains the V64 guard as fallback.

The response is bounded to four task reasserts over 350 ms, checks the Rockbox route
and launch state every time, and refuses to wake a sleeping display. Stock is not
killed, force-stopped, disabled, cleared, or modified.

V65 is a clean-unplug gate, not the full quiescence build. Route-aware stock
launcher/database and popup quiescence moves to V66. Device-wide centre-wake work is
V67. The critical editable volume-only Boot Settings gate remains V69.

## 2026-07-18 - V63 Core Pass; V64 Disconnect Latch

V63 physically accepted playback, both volume directions, sleep/wake, the power menu,
and usable USB storage. It did not eliminate stock HOME after physical disconnect.
The original fast window was tied to USB activity close and could expire while the
cable remained connected. V64 latches the entire cable session and re-arms a bounded
window at physical disconnect.

MacClassic was expected in V63 because the controlled baseline/full-package process
left neither the previous configuration nor OneBit resources. The custom scatter does
not download FAT directly, so public update work must distinguish the destructive
development baseline from a user-facing update. Public updates must preserve user
storage, Android app state, Rockbox configuration, and third-party themes.

The media-scan and storage-change dialogs are normal for the currently preserved stock
launcher/database process, but they are not accepted release behavior. V65 will target
route-aware quiescence after real Android boot completion.

Rockbox on Y2 is Android-hosted. Android MountService, SystemUI, and the kernel gadget
provide USB mass storage. The public requirement is therefore a clean Rockbox-facing
workflow even when Android supplies the storage mechanism underneath.

Standard Rockbox Back from Now Playing returns to the file-browser context. A direct
Y2 Back/Menu-to-root mapping is now part of the pre-release navigation gate.

## 2026-07-18 - V62 Theme Gate Passed; V63 Return Race

V62 physically proved that a user can export internal storage from Rockbox, merge a
complete external `.rockbox` tree, select the theme, and retain it across a cold boot.
Direct file copy remains the preferred public theme workflow.

The OneBit test photo shows a working native 480x360 theme. Its large layout is
intentional. Tiny duplicate top-row text is not defined by the skin and is now tracked
as Rockbox visual compatibility rather than stock Android UI.

The remaining USB routing fault is exact: after the USB activity closes, the stock
receiver can display `MainActivity` for about 0.760 seconds before the one-second guard
reacts. V63 adds a bounded eight-second rapid focus window after each USB session and
then resumes the low-duty cadence. It does not alter the stock process, storage
services, or Rockbox payload.

V63 also adds the missing physical volume proof: play audio, use both volume keys, and
require audible change plus OneBit's three-second Now Playing indicator.

## 2026-07-18 - V61 USB Pass; V62 Theme Gate

V61 physically proved persistent SystemUI USB storage, dual-volume Windows access,
storage remount, and Rockbox return. V62 retains that behavior exactly and isolates
the release-critical user workflow: install an external complete `.rockbox` theme tree,
load it, and prove it survives a cold reboot.

The brief stock `MainActivity` exposure after cable disconnect is now measured at about
1.2 seconds and remains assigned to V63. Centre wake remains functional but delayed:
V61 measured 2.199 seconds from raw Centre down to Android screen-on, so V65/V66 remain
unchanged.

## 2026-07-18 - Current Direction

V60 proved that centre wake is supported, though visible wake takes about four seconds,
and isolated the USB failure to the Rockbox foreground guard displacing SystemUI's USB
activity. V61 corrects that one policy conflict.

Boot routing is now intentionally limited to the two proven volume keys. The final
Boot Settings UI will configure No Button, Volume Down, and Volume Up only. No Button
selects Rockbox or Stock; one volume key must remain the alternate UI and the other must
remain Boot Settings so users cannot lock themselves out. No Rockbox-side switch action
is planned.

## 2026-07-16 - Pre-Release Feature Backlog

These items are intentionally separate from the current boot-route and baseline-stability work. USB theme access is a release requirement. The other features should be investigated and either implemented or given a clear documented limitation before public release.

## Priority Key

- **Release gate:** must work before a public release.
- **Pre-release target:** investigate and implement if the Y2 hardware/firmware supports it; otherwise record the limitation and evidence.
- **Optional polish:** useful, but should not destabilize the release baseline.

## Feature Register

| Feature | Priority | Current position | Next milestone |
| --- | --- | --- | --- |
| Continuous boot animation and clean UI handoff | Release gate, next build | V97 is built offline with black normal MTK logo slots and a 39-frame route-animation continuation; physical presentation is unqualified. | Prove normal-brightness animation into both routes with no static, dim, black-gap, or menu-artifact frame. |
| USB access from the Rockbox route and user-installed themes | Release gate | V97 is built offline with a Stock first-connect SystemUI request before Rockbox USB state; the complete lifecycle is unqualified. | Prove first insertion on both routes, then repeat export, safe eject, disable, unplug and clean return. |
| Update-safe Rockbox settings and themes | Future development (deferred) | The development stock-baseline/full-package sequence left V63 without the prior `config.cfg` or OneBit resources, so MacClassic was regenerated. The scatter does not download FAT directly, but current testing does not represent a safe public update. | After the next physical candidate, define a public install/update profile that preserves user storage, Android app state, Rockbox configuration, third-party themes, and rollback safety. |
| Volume-only editable Boot Settings | Release gate | LK already proves No Button, Volume Down, Volume Up, and both-volume states. The UI exists but saved settings do not yet drive LK. Front-button boot detection is retired. | Persist No Button plus both volume mappings durably, enforce a non-lockout mapping, and make LK consume it by V69. |
| Rockbox-route stock UI/database quiescence | Pre-release target, high priority | V65 evidence identifies the exact stock `DatabaseRefreshService` dialog after boot completion and USB remount. Whole-package force-stop remains prohibited. V66 is built with bounded service-only quiescence. | Physically require no stock scan dialog while preserving stock boot, power, USB, clean unplug, and platform media services. |
| Time and date saving | Future fix, high priority | The repaired JNI path is retained in V97; persistence remains physically unqualified and the device clock remains unreliable. | Save once without freezing, prove the clock advances, then prove the same value through sleep, full power-off, Rockbox and Stock. |
| Wheel haptic vibration intensity | Future fix, high priority | The repaired `0-220 ms` path is retained in V97; off/non-zero behavior and persistence remain physically unqualified. | Prove true off, clearly separated non-zero levels, immediate preview and restart persistence. |
| Bluetooth | Pre-release target, high priority | Firmware contains the Android/MTK Bluetooth stack and settings entry points. End-to-end pairing and audio are not yet proven. | Open Bluetooth settings from Rockbox, pair an audio device, and validate A2DP plus media controls. |
| PictureFlow | Future fix | Centre-hold menu worked on V90, but broader rendering/cache/navigation behavior was not requalified on V95/V96. | Test menu, rendering, cache actions, navigation and clean return on the current build; fix any failures found. |
| Wi-Fi | Future development (deferred) | Firmware contains Wi-Fi settings, permissions, firmware, and MTK configuration. Physical Wi-Fi operation is not yet proven. | Revisit after the next integrated physical candidate: open Wi-Fi settings from Rockbox, scan, join, obtain an address, reconnect, and test suspend/resume. |
| FM radio | Beta V3 — in progress, externally blocked | P13 proved tuner power/control but no valid RF signal; rejected P13 implementation is not merged into the post-P12 baseline. | Resume when Innioasis releases Y2 software with demonstrably working FM, then compare its driver, firmware, configuration, and board initialization against the preserved P13 evidence. |
| Centre press to wake screen | Pre-release target | V96 wakes successfully with uninterrupted playback in roughly one second, but the operator wants a snappier response. | Target sub-second visible wake and prevent the wake press from selecting through. |
| Now Playing direct root navigation | Pre-release target | V97 maps short Back/Menu to root, long Back to the prior browser and long Menu to context; physical behavior is unqualified. | Prove every short/long mapping during playback with no accidental action. |
| Power button hold/lock and wheel unlock | Future fix | Design recorded; real power/wheel input behavior still needs validation. | Probe the event stream and implement a safe app-level lock with a deliberate full-wheel unlock gesture. |
| Volume long-press track skip | Optional polish | V97 adds an off-by-default option with delayed short release and exactly one held skip; physical repeat behavior is unqualified. | Prove short volume with the option off/on and one previous/next action per hold. |
| Guarded writer and launcher cleanup | Release safety gate | V97 uses `flash_status`; its exact binding passes 9/9 and wrapper/launcher passes 10/10 offline. The ordinary updater remains forbidden. | Reconfirm offline preflight, then use only the separately approved guarded path for the V97 physical write. |

## Working and Branching Rules

Keep `main` as the stable baseline. Develop and test each feature independently after baseline Rockbox boot, playback, storage browsing, and controls are stable.

Suggested branches:

```text
feature/y2-usb-theme-access
feature/y2-bluetooth
feature/y2-wifi
feature/y2-fm-radio
feature/y2-center-wake
feature/y2-lock-wheel-unlock
feature/y2-volume-longpress-skip
```

Do not require public users to use root ADB commands for normal operation. Root ADB is a development capability for inspection, mount testing, and proving protected Android entry points. Shipping an unrestricted root daemon, especially over Wi-Fi, requires a separate security decision.

## Release Gate: USB Access and Theme Installation

### User goal

A user who booted the Y2 into Rockbox must be able to connect it to a computer, access the user storage, add Rockbox themes, safely eject it, and return to Rockbox without first changing the boot route to stock.

The canonical user-writable Rockbox directory is:

```text
/storage/sdcard0/.rockbox
```

When exported to a computer, the drive letter or mount name will vary. Users should merge a downloaded theme's complete `.rockbox` directory into the `.rockbox` directory at the root of the Y2 internal-storage volume. A typical theme can use several related locations:

```text
.rockbox/themes/
.rockbox/wps/
.rockbox/fonts/
.rockbox/icons/
.rockbox/backdrops/
```

Copying only the `.cfg` file is not sufficient when the theme also includes skins, fonts, icons, backdrops, or bitmap assets.

### How Rockbox themes were installed on the Y1

The Y1 community provided two versions of the same basic workflow:

1. **Manual USB installation:** connect the powered-on Y1, allow data access or enable USB Storage Mode, open the exposed device root, reveal hidden files if necessary, extract the downloaded theme, and merge its `.rockbox` directory into the device's existing `.rockbox` directory. After ejecting, select the theme in Rockbox under `Settings -> Theme Settings -> Browse Themes` or the Y1 build's equivalent `Browse Theme Files` entry.
2. **Smart Drop/theme installer:** the Innioasis Updater accepted a theme folder by drag-and-drop. Its dedicated 360p installer selected the mounted device or `.rockbox` folder, verified write access, downloaded theme ZIPs, and extracted each ZIP's `.rockbox/...` files into the selected `.rockbox` tree. Later updater code could use ADB when available and fall back to a mounted USB-storage volume.

This means the Y1 did not need a special on-device theme format. The important behavior was exposing the normal Rockbox directory tree and safely merging the complete theme payload.

Primary Y1 references:

- [Y1 community installation guide](https://github.com/y1-community/Innioasis-Updater/blob/main/guide.html)
- [Y1 360p theme installer source](https://github.com/y1-community/Innioasis-Updater/blob/main/rockbox_360p_theme_downloader.py)
- [Local archived Y1 guide](../13_external_tools/Innioasis-Updater/guide.html)
- [Local Y1 theme-installer source](../13_external_tools/Innioasis-Updater/rockbox_360p_theme_downloader.py)

### Current Y2 evidence

- Root ADB was physically proven in V33 as `uid=0(root)` with SELinux enforcing and remains available in the later route boot images.
- Stock USB mass-storage mode has already exposed the internal volume and microSD to the PC.
- The internal volume visibly contained `.rockbox/themes`, `.rockbox/wps`, `.rockbox/fonts`, `.rockbox/icons`, and `.rockbox/backdrops`.
- In V38, enabling USB mass storage caused Android MountService to stop Rockbox because Rockbox had files open on the volume being exported. That is expected for safe mass-storage export, not necessarily a crash.
- V39 physically proved that its root init USB guard opens the protected SystemUI USB-storage activity and exports the volumes from the Rockbox route.
- V40 kept that guard and proved clean alternate-route USB export, but failed physical
  acceptance because it reset SNAZZ3 to MacClassic and entered a database/process loop
  on the second return.
- V41 preserves user-managed configs, turns off default automatic tagcache updates,
  removes only empty tagcache temp headers, waits for a quiet/readable remount, and holds
  the black route shield after repeated unexpected process loss. Its physical test failed
  before USB because its return state leaked across routes/boots.
- V42 retained those theme/database safeguards, made return handling current-boot,
  Rockbox-route, and native-session-only, and physically passed one USB return. It then
  failed stock sleep/wake after the Rockbox transition.
- V43 retained the proven V42 USB/theme behavior but failed to recover stock sleep/wake
  on its first no-button boot over the failed V42 state.
- V44 keeps the complete V43 system/APK and replaces V40's package force-stop route
  guard with process-only termination. It requires a proved official-stock baseline,
  then must pass the stock/Rockbox power gates before USB testing resumes.
- V59/V60 restored real boot completion and sleep/wake while preserving the stock
  process. V60 launched the correct USB activity twice.
- V60 failed USB only because its steady Rockbox guard treated the focused USB activity
  as an unwanted foreground takeover.
- V61 preserves the USB activity while the gadget state is connected/configured and
  otherwise retains V60 behaviour.

Related Y2 notes:

- [V33 root ADB findings](Y2_V33_ROOT_AND_V34_LK_FINDINGS.md)
- [V20 USB/theme findings](Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_FM_BT_BOOT_THEME_BUILD.md)
- [V38 result and V39 USB design](Y2_V38_PHYSICAL_PASS_AND_V39_ROUTE_SHIELD_USB.md)
- [FM, Bluetooth, USB themes, and stock switching](Y2_FM_BLUETOOTH_USB_THEMES_AND_STOCK_SWITCHING.md)

### Preferred implementation order

1. **Direct USB mass storage from the Rockbox route.** On cable connection, open the Y2 SystemUI USB-storage screen without allowing the stock launcher to cover it. It is acceptable and expected for Rockbox to stop while its storage is exported. After safe eject, disconnect, or turning USB storage off, wait for the volume to remount and relaunch Rockbox automatically.
2. **Use root only behind the user-facing flow.** The root init/helper path may launch the non-exported SystemUI activity, inspect the USB gadget state, and coordinate the remount. The user should only see a normal USB-storage workflow.
3. **ADB-assisted development fallback.** Root ADB can verify that `/storage/sdcard0/.rockbox` is writable and can push a test theme while USB mass storage is inactive. This proves file placement but is not the preferred public installation method.
4. **Y2 desktop theme installer if direct drag-and-drop is unreliable.** Model it on the Y1 360p installer: accept a ZIP or folder, find a single `.rockbox` payload, auto-detect the Y2 storage volume, preview the merge, and copy files to the correct subdirectories. Prefer mounted USB storage; use ADB only in an explicit development/advanced mode.
5. **On-device importer only if the host paths are insufficient.** It could import a theme ZIP already placed on internal storage, validate it, and merge it into `.rockbox`. This is more work and should not be the first solution.

### Current release-gate sequence

1. Prove one complete V61 USB enable/export/eject/disable/return cycle.
2. In V62, mount the internal volume, merge a complete compatible `.rockbox` theme tree,
   eject safely, return to Rockbox, load the theme, and prove reboot persistence.
3. In V63, cover cancellation, unplug-before-enable, repeated connection, and
   no-stuck-volume cases.
4. If direct file copy is reliable, document it as the primary release workflow.
5. Build the desktop installer only if host file managers or platform-specific hidden
   folder handling make the direct workflow unreliable.

### Installer safety requirements

If a Y2 theme installer is required, it must:

- Accept standard Rockbox theme ZIPs/folders containing a `.rockbox` tree.
- Reject path traversal, absolute paths, symlinks, and writes outside the selected `.rockbox` root.
- Show the destination and files that will be added or replaced before writing.
- Never delete unrelated themes, music, databases, settings, or user files.
- Preserve user-added themes during Rockbox resource upgrades and normal boot.
- Warn when a package appears intended for an incompatible screen resolution or target.
- Handle hidden `.rockbox` folders on Windows, macOS, and Linux without requiring users to change global file-manager settings.
- Report partial copies and dependency problems rather than claiming success.

### USB/theme acceptance criteria

- Start on the Rockbox route, connect USB, and reach the USB-storage screen without the stock home UI appearing.
- Enable USB storage and expose the intended internal-storage volume; expose microSD as well if present.
- The computer can see and write the root `.rockbox` tree.
- Install a complete 480x360/Y1-360p-compatible theme payload, including its dependent fonts and images.
- Safely eject or turn USB storage off; the volume remounts and Rockbox returns automatically.
- The new theme appears in `Settings -> Theme Settings -> Browse Themes`, loads successfully, and survives reboot.
- Existing themes, configuration, music, and database files remain intact.
- Cancelling the USB flow, unplugging without enabling storage, and repeating the process do not leave Rockbox or the volumes stuck.
- Validate the supported workflow on Windows, macOS, and Linux, or clearly document any platform limitation.

## Feature: Bluetooth

### Goal

Allow users to open Bluetooth management from Rockbox, pair headphones or speakers, route audio over A2DP, and use media controls where supported.

### Implementation direction

- Launch `android.settings.BLUETOOTH_SETTINGS` from a Rockbox-visible entry, with the known Settings components as fallbacks.
- Preserve the stock Bluetooth apps, MTK binaries, firmware, libraries, permissions, and configuration in every package.
- Pause/background Rockbox cleanly while settings is visible, then return to Rockbox when the user exits.
- Validate adapter power, pairing, reconnect, A2DP audio routing, volume behavior, and AVRCP play/pause/previous/next.
- Do not replace Android pairing with native Rockbox Bluetooth code for the first version.

### Acceptance criteria

- Bluetooth settings opens from Rockbox without exposing the stock launcher.
- A common headset/speaker can pair, play audio, disconnect, and reconnect after reboot.
- Wired output resumes correctly after Bluetooth disconnects.
- Remote media buttons behave correctly or any unsupported actions are documented.

## Feature: Wi-Fi

### Goal

Expose and validate the Y2's Android Wi-Fi stack from the Rockbox route for future network features and maintenance tools.

### Implementation direction

- Start with `android.settings.WIFI_SETTINGS`, falling back to the known Y2 Settings activity.
- Physically prove that the adapter can turn on, scan, associate, obtain DHCP, reach the network, reconnect after reboot, and resume after sleep.
- Measure idle/battery impact and ensure Wi-Fi can be turned fully off.
- Keep Wi-Fi ADB disabled by default. If retained as a developer feature, make it explicit and temporary.

### Acceptance criteria

- Wi-Fi settings opens from Rockbox without the stock home UI taking over.
- The Y2 can join a protected network and reconnect after reboot.
- Rockbox playback remains stable during network activity and after returning from settings.
- Turning Wi-Fi off leaves no unexpected battery or boot impact.

## Feature: FM Radio

### Goal

Make the Y2's existing FM hardware/software usable from the Rockbox route.

### Implementation direction

- First launch the stock FM activity as an Android-side shortcut from Rockbox.
- Validate tune, seek, region spacing, headphone/antenna requirements, audio routing, volume, and returning to Rockbox playback.
- Keep a native Rockbox FM driver/integration as a later project; do not block the first working FM shortcut on it.

### Acceptance criteria

- FM opens from Rockbox and can tune at least one known station under suitable reception conditions.
- Audio routes predictably and Rockbox playback resumes cleanly after exit.
- Headphone/antenna and regional requirements are documented.

## Feature: Centre Press to Wake Screen

### Goal

Allow a centre click to wake the display or restore the Rockbox view. While already awake, centre remains OK/select.

### Investigation and implementation direction

- Use root diagnostics to capture `/dev/input`/key events and power-state logs while the display is off.
- If the kernel still emits centre while asleep, prefer a keylayout or Android power-policy `WAKE_DROPPED`-style solution so the wake press does not also select an item.
- If the front-wheel controller stops delivering events during sleep, root access alone cannot create the missing event; investigate the controller/kernel path before considering an always-awake workaround.
- Avoid synthetic root `input keyevent POWER` as the normal implementation.
- Debounce the wake press and suppress its matching key-up/select event.

### Acceptance criteria

- One deliberate centre press wakes the screen from the normal screen-off state.
- The wake press does not also open or activate the currently highlighted item.
- Centre still behaves as OK/select while awake.
- Battery use and accidental wakes remain acceptable.

## Optional Feature: Power Button as Hold/Lock

### Intent

- Make the Y2 power button behave like an old iPod Classic hold switch.
- Pressing power enters a Rockbox-level locked state.
- While locked, accidental button presses are ignored.
- Wheel activity may wake the screen or app view, but does not unlock by itself.
- Unlock requires a deliberate full wheel-rotation gesture.

### Implementation preference

- Implement inside Rockbox app-level input handling first.
- Do not write `/proc/tpd_keys_enable`.
- Do not rely on stock/kernel lock behavior for the first version.
- Define a full rotation from real probe data, likely as a sequence/count of wheel events rather than assuming a rotary-sensor event.

### Acceptance criteria

- Power toggles locked mode while Rockbox is active.
- Locked mode ignores normal navigation/playback actions.
- The full-wheel gesture unlocks reliably and resists accidental unlocks.
- The user cannot become stuck in an input-locked state.

## Optional Feature: Volume Long-Press Track Skip

### Intent

- Preserve volume short-press behavior.
- Add an optional long-press action:
  - Volume Up long press = next track.
  - Volume Down long press = previous track.

### Implementation preference

- Implement as an optional Rockbox setting after baseline input is stable.
- Use Android repeat/long-press event data only after a probe confirms what the Y2 emits.

### Acceptance criteria

- Short press still changes volume.
- Long press changes track without an excessive volume jump.
- The behavior is easy to disable if it conflicts with expected volume control.

## New Feature Template

Copy this section to the top of the detailed backlog when adding another idea:

```markdown
## Feature: Name

Priority: Release gate / Pre-release target / Optional polish

### Goal

What should the user be able to do?

### Current evidence

What is already known or physically proven?

### Implementation direction

- First safe approach.
- Fallback approach.

### Open questions

- What still needs investigation?

### Acceptance criteria

- What observable result means the feature is ready?
```
