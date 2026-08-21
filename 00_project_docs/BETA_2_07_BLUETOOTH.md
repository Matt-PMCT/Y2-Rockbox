# Beta 2 Item 07 — Bluetooth

Date: 2026-08-20

Branch: `beta2/07-bluetooth-stock-ui`

Status: **passed on Stock V8; merged and retained in accepted Integrity V3**

## Integrity V3 lineage

The narrow V3 physical test did not repeat Bluetooth, because the combined
Bluetooth V2/Stock V8 behavior had already passed in both boot orders. V3 was
built from that exact accepted firmware lineage, not the incomplete P09/V99
assembly, and its `20/20` validator confirms the Bluetooth route and fallback
contracts remain in the APK. Any later candidate must retain this V3 lineage
and still stop if Bluetooth visibly regresses.

## Acceptance gate

- Bluetooth Settings opens as a stable foreground screen from Rockbox.
- A Bluetooth audio device can be discovered and paired.
- Active Rockbox playback routes over A2DP without stopping or restarting the
  track from the beginning.
- Bluetooth-device media controls operate Rockbox once per press for each
  action the paired device exposes; Y2 play/pause and previous/next remain
  functional while A2DP is active.
- Disconnect and reconnect both recover cleanly.
- Disconnecting Bluetooth pauses playback so audio cannot unexpectedly start
  from the Y2 speaker. A manual Play resumes through wired headphones when
  connected, otherwise through normal local output.
- Back returns cleanly from Android Bluetooth Settings to the Rockbox root UI.
- Stock UI must open a functional Bluetooth manager, connect the same saved
  audio device, route Stock playback over A2DP, and return cleanly to Stock.

## Evidence and root cause

V92 physically opened Android Bluetooth Settings and completed pairing. That
implementation started the resolved Settings activity immediately from the
foreground path.

V99 changed external-app launch behavior to a delayed runnable owned by a
service-context manager. The menu reported that the request was scheduled, not
that Android had actually started Settings. Physical V99 behavior was a brief
screen glitch followed by no Bluetooth screen. The code transition and the
hardware regression align at that delayed service-context launch.

The system image still contains the Android Bluetooth application, Settings,
A2DP policy, and MediaTek Bluetooth audio libraries. The failure is therefore
not caused by a missing Bluetooth stack.

## V1 implementation

- Prefer the live Rockbox Activity as the launch context.
- Resolve each Bluetooth Settings route before launch and reject unresolved
  fallbacks.
- Start the resolved activity synchronously. A successful return now means
  Android accepted the actual start rather than only a queued runnable.
- Retain a `NEW_TASK` service fallback only when no Activity exists.
- Recognize the standard A2DP connection broadcast plus the legacy MediaTek
  A2DP and sink-state broadcasts present on Android 4.4 vendor builds.
- Refresh an active AudioTrack on A2DP connection and explicitly release stale
  A2DP state on disconnect so wired or normal local output can be selected.
- Record Settings resolution/start, Bluetooth route state, wired fallback, and
  Bluetooth media-key delivery in the SD diagnostics.

V1 was deliberately not flashed after Wheel V2's Stock-isolation requirement
was reopened. Its Bluetooth implementation is retained unchanged in V2.

## V2 integration

- Merge the physically accepted Wheel V3 haptic-isolation implementation into
  the Bluetooth branch, without bringing in parked boot-presentation work.
- Retain V1's synchronous Settings launch, A2DP route recovery, media-control,
  and diagnostic changes exactly.
- Give the combined APK a distinct Bluetooth V2 identity.
- Use the exact physically accepted Wheel V3 package as the baseline. Boot,
  recovery, userdata, cache, storage layout, native Rockbox libraries, codecs,
  themes, and resources remain byte-identical. Only `system.img` changes;
  inside the APK, only `AndroidManifest.xml` and `classes.dex` change, excluding
  signature metadata.

## V1 candidate

```text
build-intermediates/beta2-07-bluetooth-v1-test.zip
size: 362385727 bytes
SHA-256: E96F8D29BC80DC0876794293A9384EF7530CF62FFB3FB38AFA7354F5A0413C76

Rockbox APK SHA-256:
ABFE9C2DFF7AF069C47430792EC314D63B5F6AF82432EF45EC7F35F5C5F25808
```

This is an internal focused test image, not a Beta release.

V1 was superseded before physical flashing.

## V2 candidate

```text
build-intermediates/beta2-07-bluetooth-v2-test.zip
size: 362388778 bytes
SHA-256: 0893FCB424C400DB1D8E1AFA2317A3B5B6A32592D47B6F71A20F47646CA167AA

Rockbox APK SHA-256:
2A941913B350B8C38502197CED34BEE1A7410DC6C8905745A03514B56C1F9DB6
```

This is an internal focused test image, not a Beta release.

## Offline evidence

- Legacy Android 19/Android 4.4 compilation succeeds.
- Focused candidate validation passes `19/19`.
- Candidate partition delta is `system.img` only.
- V2 APK delta from the accepted Wheel V3 candidate is
  `AndroidManifest.xml` and `classes.dex` only, excluding signature metadata.
- All native libraries, codecs, and Rockbox resources are byte-identical to
  accepted Wheel V3.
- Packaged sparse system converts to the exact validated raw system.
- Filesystem passes e2fsck stages 1–5.
- Independent V2 APK and full-package repeat builds are byte-identical.
- Guarded-writer and launcher safety validation passes `9/9`; offline
  preflights bind the exact candidate and do not access a device.

## Focused physical test order

1. Boot normally to the Rockbox root UI.
2. Open `Settings → Bluetooth`; require a stable Android Bluetooth Settings
   screen rather than a glitch or silent return.
3. Turn Bluetooth on if needed, discover the test audio device, and pair it.
4. Return to Rockbox, start a track, and confirm audio routes through the
   Bluetooth device.
5. Test Y2 play/pause, next, and previous. Test the Bluetooth device's supported
   remote controls once each.
6. Disconnect Bluetooth during playback; require a safe pause. Press Play and
   confirm wired output when headphones are connected, or normal local output
   otherwise.
7. Reconnect Bluetooth and confirm playback routes back over A2DP.
8. Reopen Bluetooth Settings and press Back; require a clean, responsive return
   to Rockbox.
9. Power off and return the SD card for diagnostic verification before the
   branch can pass.

Stop the focused test if Settings does not remain foreground, pairing fails,
audio does not route, supported controls double-trigger or do nothing,
wired/local fallback fails, reconnect fails, or an accepted baseline feature
regresses.

## V2 physical result

Physical result: **passed on the exact V2 candidate**.

- Normal boot reached a responsive Rockbox root UI with no upper-right overlay
  artifacts.
- `Settings -> Bluetooth` opened Android's dedicated Bluetooth Settings screen
  cleanly. Bluetooth enabled, discovered, paired, and connected to a JBL Flip 6.
- Rockbox playback routed to the JBL without an app or device restart. Wheel
  volume, both Y2 play/pause controls, and Y2 next/previous operated normally.
- The JBL's supported remote actions passed: single press toggled play/pause and
  double press selected the next track. Its triple press is not a previous-track
  command; it was interpreted by the speaker as next plus pause and is not a Y2
  failure.
- Powering off the JBL safely paused playback. Manual Play resumed from the Y2
  speaker, and reconnecting the JBL automatically transferred active playback
  back over A2DP.
- Reopening Bluetooth Settings and pressing Back returned cleanly to the Rockbox
  Settings menu. No blank screen, foreground loss, crash, ANR, or overlay
  artifact occurred.
- SD runtime evidence identifies `beta2-07-bluetooth-v2`, records two successful
  resolved Settings launches, two A2DP connections, one disconnect, local-route
  fallback, reconnection refresh, 23 play/pause and 11 next key-down events, and
  no Rockbox crash or ANR.

The Rockbox half of the Bluetooth gate is complete. The candidate remains an
internal focused test image until the reopened Stock compatibility half and the
remaining Beta 2 checklist items pass.

## Stock compatibility discovery

The original V2 physical gate did not exercise Bluetooth from the Stock UI.
That omission was found before PictureFlow V1 was flashed.

Physical evidence on the exact accepted Bluetooth V2 image:

- Stock displayed the saved JBL Flip 6 bond shared with Android Settings.
- Stock did not auto-connect after the speaker was powered on.
- Selecting the saved JBL left Stock at `Connecting` indefinitely. Bluetooth
  off/on repeated the same indefinite state, and Stock playback stayed on the
  Y2 speaker.
- The same saved JBL connected immediately when selected through Android's
  standard Bluetooth Settings screen, and Rockbox A2DP playback still worked.

The accepted system image contains the signed Stock launcher unchanged. Its
SHA-256 is `AD39091E24CB0542FFEBF0D2E922860B3A51EA13B5A2F95233FED159F62CB1BD`.
Decompilation of that exact APK confirms that Stock uses its own private
`com.innioasis.y1.bluetooth.BluetoothActivity` and a reflection-based hidden
`BluetoothA2dp.connect()` flow. It does not use the Android Settings activity
that passed. The later untouched-Stock isolation pass disproved the initial
manufacturer-defect hypothesis: this native page and its A2DP connection path
work correctly when the integrated runtime interference is absent.

## Stock V1 design

Branch: `beta2/07-bluetooth-stock-ui`

- Keep the signed Stock launcher, accepted Bluetooth V2 `system.img`, and all
  userdata byte-for-byte unchanged.
- On the Stock route only, detect the exact broken Stock Bluetooth activity.
- Clear that activity back to Stock Main before opening the proven
  `android.settings.BLUETOOTH_SETTINGS` action. This makes Back return to the
  Stock root instead of reopening the broken screen.
- Launch once per Stock Bluetooth entry and rearm only after Stock Main is
  foreground again.
- Record redirect start, both activity results, and rearm in the existing SD
  route diagnostics.

Stock V1 passes only when Android Bluetooth Settings opens from the Stock menu,
the JBL connects, Stock playback routes to it, controls work, disconnect and
reconnect are clean, Back returns to Stock root, and Rockbox's already accepted
Bluetooth behavior remains unchanged.

## Stock V1 physical-test candidate

Artifact: `build-intermediates/beta2-07-bluetooth-stock-v1-test.zip`

SHA-256: `E0BD19D122209271F62952286F139AA4BB7A98F35D8C365B40B2F267F1FE9233`

Offline result:

- Focused firmware validation passed 13/13 checks.
- Guarded-writer validation passed 9/9 checks without accessing a device.
- A repeat build was byte-identical to the first build.
- Only `boot.img` and `recovery.img` differ from accepted Bluetooth V2; within
  both images, only `sbin/y2v40routeguard.sh` differs and both kernels remain
  exact.
- `system.img`, the signed Stock launcher, Rockbox APK, userdata, preloader,
  LK, logo, cache, partition tables, and scatter remain exact.

Physical progress:

- The guarded 12-partition flash completed successfully with partition-table
  and sample readback verification.
- The Y2 booted normally into the Rockbox root UI after the flash.
- Testing is parked with the Y2 powered off. Stock Bluetooth connection, Stock
  audio routing/controls, clean Back behavior, and the Rockbox regression check
  remain pending.

Status: flashed successfully; not yet physically passed or merged.

## Untouched Stock isolation test

Stock V1 redirected correctly, but a fresh pairing test did not discover the
JBL Flip 6 even though the speaker was visibly discoverable from a phone. The
Y2 did discover an unrelated Tuya device, proving that inquiry was active. The
user requested a complete untouched Stock restore before any further branch
change so the manufacturer baseline can decide whether this is a pre-existing
Stock limitation or a build regression.

Locked source:

- Official Innioasis Y2 Stock 3.1.7-20260601 ZIP SHA-256:
  `AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306`.
- All 13 firmware files match the embedded manifest and two independent
  extracts; CRC, partition fit, and Windows-to-Mac provenance pass.
- The dedicated direct writer passes 9/9 offline checks. Its plan contains
  exactly the 12 official Download Only writes, suppresses protected auxiliary
  resets, performs no whole-USER erase, and writes PRELOADER to EMMC_BOOT_1
  last.

The Stock baseline is a diagnostic restore, not a branch candidate.

Physical result: **untouched Stock passed**.

- The native Stock Bluetooth page discovered, paired, and connected the JBL
  Flip 6.
- Stock playback routed through the JBL. Play/pause and next worked.
- Powering off the JBL paused playback. Powering it back on reconnected, and
  playback resumed through the JBL.

This rejects Stock V1's Android-Settings redirect and proves the accepted
integrated image contains a regression despite retaining the signed Bluetooth
binaries.

## Stock V2 root cause and design

The failed integrated Stock trace records the native Stock activity finding
the saved JBL, entering A2DP `CONNECTING`, and invoking the hidden connection
API successfully. The native stack then returned `DISCONNECTED` about nine
seconds later while the device was under sustained load averages around
8.5–10.3.

Filesystem comparison against official Stock proves the framework Bluetooth
code, Stock launcher, Bluetooth APKs, native libraries, kernel, and firmware
are byte-identical. The material runtime delta was the integrated boot
diagnostics: two live logcat collectors, repeated system snapshots and storage
copies, and thousands of short-lived helper processes continued long after the
selected UI was foreground. This also explains the independently observed
rapid battery drain.

Stock V2 starts from the exact accepted Bluetooth V2 image and:

- retains the native signed Stock Bluetooth screen; no redirect remains;
- stops route diagnostics as soon as the selected UI reaches foreground;
- replaces the second long-running early collector with one small marker;
- preserves routing, Stock-component, USB, and Rockbox behavior;
- changes only `sbin/y2v36route.sh` and `sbin/y2v54earlydiag.sh` inside both
  `boot.img` and `recovery.img`; both kernels and every other partition remain
  exact.

## Stock V2 physical-test candidate

Artifact: `build-intermediates/beta2-07-bluetooth-stock-v2-test.zip`

SHA-256: `83C9AFF38D545A84948A549BE5E1040CDBD07726E96E60CD570648F833C174F1`

Offline result:

- Focused firmware validation passes 12/12 checks.
- Guarded-writer validation passes 9/9 checks without device access.
- Clean repeat firmware and writer-support builds are byte-identical.
- The candidate retains the accepted Bluetooth V2 system image and its exact
  signed Stock/Rockbox Bluetooth implementations.

Physical acceptance requires the native Stock page to pair/connect the JBL,
route Stock playback and controls, pause/reconnect cleanly, and retain normal
Back behavior. Rockbox Bluetooth must then repeat its already accepted
connection, playback, controls, disconnect/reconnect, and Back checks.

## Stock V2 physical result

Physical result: **failed**.

- Native Stock booted and its Bluetooth page enabled normally.
- The actively discoverable JBL Flip 6 did not appear during the initial scan,
  a Bluetooth off/on retry, or after leaving and reopening the page.
- The earlier continuous diagnostic storm was absent, so V2 proved that load
  reduction alone was insufficient.
- V2 produced no fresh external-SD trace because its bounded diagnostics finish
  before removable storage mounts. Historical failed-integrated evidence
  remains valid but cannot be attributed to this V2 run.

Further exact-image comparison rules out `userdata.img` as well as the Stock
launcher, Bluetooth framework/APKs/native libraries, kernel, and firmware. The
remaining Stock-route runtime difference is that Rockbox's route, storage, and
media receivers plus its persistent route guard remain active after Stock is
foreground. Untouched Stock has no competing Rockbox package runtime.

## Stock V3 design and candidate

Stock V3 starts from the exact physically failed Stock V2 candidate and keeps
its bounded diagnostics. It adds a Stock-only handoff boundary:

- restore all Rockbox receivers at the beginning of every boot so Rockbox,
  Boot Settings, and later route changes remain available;
- after native Stock Main is confirmed foreground, disable the Rockbox route,
  storage, and media receivers and force-stop the Rockbox package;
- write a per-boot Stock-isolation marker and terminate the persistent route
  guard after that marker exists;
- retain the root USB broker, accepted first-connect USB behavior, and every
  non-Stock route behavior.

Artifact: `build-intermediates/beta2-07-bluetooth-stock-v3-test.zip`

SHA-256: `D073603CD4730291BAB33B2F25A921F827DB7EF81BC546409A56D4F6CF989D18`

Offline result:

- Focused firmware validation passes 11/11 checks.
- Guarded-writer validation passes 9/9 checks; both offline preflights bind the
  exact candidate and report no device access.
- A repeat build is byte-identical.
- Only `boot.img` and `recovery.img` change from Stock V2. Within both
  ramdisks, only `sbin/y2v36route.sh` and `sbin/y2v40routeguard.sh` change;
  both kernels remain exact.
- `system.img`, both Bluetooth implementations, the signed Stock launcher,
  `userdata.img`, preloader, LK, logo, cache, partition tables, and scatter are
  byte-identical to Stock V2.

Physical acceptance first requires the native Stock Bluetooth page to discover,
pair, and play through the JBL. Stock controls, disconnect/reconnect, and Back
must remain clean. A later Rockbox regression pass remains required before item
7 can close.

## Stock V3 physical result and isolated root cause

Physical result: **failed only when Stock was entered through Volume Up**.

- Stock V3 correctly stopped Rockbox, disabled its three receivers, stopped the
  route guard, and retained the native signed Stock Bluetooth page.
- In that Volume-Up boot, Android inquiry ran and Stock displayed a nearby TV,
  but the actively discoverable JBL Flip 6 was not found.
- The same exact installed image was then booted into Stock through the normal
  no-button route by temporarily swapping only the saved route map. Stock
  immediately discovered both the JBL and the TV, paired the JBL, routed audio,
  passed play/pause and next, paused on disconnect, reconnected, and resumed
  through the JBL.
- Direct device inspection also confirmed the cached JBL is a valid unbonded
  Audio/Video device (`majorClass 1024`, `deviceClass 1044`), matching the
  native Stock activity's discovery filter.

This controlled A/B test isolates the regression to the boot environment, not
the Stock APK, Android Bluetooth stack, radio, JBL, userdata, or Rockbox route
isolation. MediaTek LK entered `FACTORY_BOOT` for Volume Up. That boot mode
selects the factory/meta initialization path and changes the Android runtime
environment before Stock is launched.

## Stock V4 design and candidate

Stock V4 starts from the exact Stock V3 candidate. It changes Volume Up in LK
from MediaTek `FACTORY_BOOT` (`4`) to `ALARM_BOOT` (`7`). On this platform,
`ALARM_BOOT` loads the normal `boot.img` and avoids the factory/meta boot tag,
so Stock receives the same working Android environment as a no-button boot.
The route script recognizes `ALARM BOOT` as the physical Volume-Up input and
then applies the existing saved/default `volume_up` route. Therefore Boot
Settings route swaps remain functional.

The exact bounded LK patch preserves:

- no button as normal boot;
- Volume Up as the saved/default Stock route;
- Volume Down as Boot Settings/recovery;
- all other LK code and all partition layout.

Fastboot is not a Beta v1.2 feature and no simultaneous-volume behavior is
claimed or required by this Bluetooth candidate.

Artifact: `build-intermediates/beta2-07-bluetooth-stock-v4-test.zip`

SHA-256: `014CA7E2F6B462EF25BD8BA42C0BE6D6C60A9331A8843428E405C8649F530A00`

Offline result:

- Focused firmware validation passes 12/12 checks.
- Guarded-writer validation passes 9/9; the complete offline writer preflight
  binds the exact candidate, plans 12 intended writes, finds zero protected
  overlaps, performs no whole-user erase, and reports no device access.
- Two clean package builds are byte-identical.
- Only `lk.bin`, `boot.img`, and `recovery.img` differ from Stock V3. Within
  boot and recovery only `sbin/y2v36route.sh` changes; both kernels are exact.
- `system.img`, both Bluetooth implementations, signed Stock launcher,
  userdata, cache, preloader, logo, partition tables, and scatter remain exact.

Physical acceptance requires Volume Up to boot Stock, the native page to
discover/pair the JBL, Stock A2DP playback and controls to pass, and
disconnect/reconnect to remain clean. A normal no-button Rockbox boot and its
already accepted Bluetooth behavior must then pass before item 7 can close.

## Stock V4 physical result

Physical result: **failed safely**.

- Volume Up reached MediaTek `ALARM_BOOT`, but Android correctly interpreted
  that as a power-off alarm wake and displayed the `00:00` alarm screen.
- The normal power menu was unavailable in that mode. A single pinhole reset
  turned the screen fully off and recovered the device cleanly.
- No Bluetooth test was attempted. V4 is rejected and will not be merged.

## Stock V5 design and candidate

Stock V5 returns to the exact Stock V3 base and replaces the rejected alarm
marker with MediaTek `SW_REBOOT` (`3`). MediaTek LK groups `SW_REBOOT` with
normal boot and loads the ordinary `boot.img`; unlike factory/meta modes it
emits no META/FACTORY tag, and unlike alarm mode it has no alarm startup path.

The exact unchanged kernel's `/proc/boot_mode` interface explicitly names
normal, meta, advanced meta, ATE factory, and alarm modes. Its default output is
`UNKNOWN BOOT`, so mode `3` provides a deterministic marker without changing
the kernel. The route script recognizes that marker only from the normal boot
image's Stock init route, reconstructs physical Volume Up, and applies the
existing saved/default `volume_up` mapping.

Artifact: `build-intermediates/beta2-07-bluetooth-stock-v5-test.zip`

SHA-256: `20FC528CAA59F809B09410B16C054E59D0CB59B71D4C2289F3B683A6B79994BA`

Offline result:

- Focused firmware validation passes 12/12 checks.
- Guarded-writer validation passes 9/9; complete offline preflight binds the
  exact candidate, plans 12 intended writes, finds zero protected overlaps,
  performs no whole-user erase, and reports no device access.
- Two clean package builds are byte-identical.
- Only `lk.bin`, `boot.img`, and `recovery.img` differ from Stock V3. Within
  boot and recovery only `sbin/y2v36route.sh` changes; both kernels are exact.
- System, both Bluetooth implementations, signed Stock launcher, userdata,
  cache, preloader, logo, partition tables, and scatter remain exact.

Physical acceptance remains Volume-Up Stock discovery/pairing/A2DP/controls
and disconnect/reconnect, followed by the no-button Rockbox regression pass.

## Stock V5 physical result

Physical result: **failed at the Stock foreground handoff**.

- The SD evidence proves the LK marker worked: `/proc/boot_mode` reported
  `UNKNOWN BOOT`, the route script reconstructed physical Volume Up, and the
  default `volume_up=stock` mapping selected Stock.
- At uptime 58.7 seconds the root dispatcher successfully brought
  `org.rockbox/.Y2FirmwareHomeActivity` forward with the authenticated Stock
  route. The app then recorded `FirmwareRoute:stock route, no activity
  launched`.
- Every following focus sample remained on that blank Rockbox HOME activity.
  This exactly accounts for the black screen and upper-right artifacts; native
  Stock `MainActivity` was never launched.
- The failure is therefore a one-activity handoff omission, not a regression in
  either Bluetooth implementation, the signed Stock launcher, or userdata.

## Stock V6 design and candidate

Stock V6 again starts from the exact Stock V3 base. That base combines the
physically accepted Rockbox Bluetooth V2 payload with the Stock runtime
isolation that passed native Stock Bluetooth when entered through normal boot.
It retains V5's bounded `SW_REBOOT=3` Volume-Up marker and adds one conditional
handoff:

- first dispatch the authenticated Stock route through
  `Y2FirmwareHomeActivity`, which records the route and blocks Rockbox launch;
- only on the reconstructed Volume-Up Stock path, explicitly start the signed
  `com.innioasis.y2/com.innioasis.y1.activity.MainActivity`;
- prove that Stock Main owns the foreground before completing the existing V3
  Rockbox receiver/process isolation;
- fail closed with copied diagnostics if Stock cannot take foreground after ten
  bounded attempts.

Normal no-button Rockbox, saved route mapping, Volume Down Boot Settings,
Bluetooth framework/APKs, Stock and Rockbox application payloads, userdata,
kernels, and all unrelated partitions remain unchanged.

Artifact: `build-intermediates/beta2-07-bluetooth-stock-v6-test.zip`

SHA-256: `D729B48953235E5BA1E248CDE8D32469059675418B575541AFCE7DDF232220A3`

Offline result:

- Focused firmware validation passes 12/12 checks.
- Guarded-writer validation passes 9/9; both complete offline preflights bind
  the exact candidate, plan 12 intended writes, find zero protected overlaps,
  perform no whole-user erase, and report no device access.
- A clean repeat build is byte-identical.
- Only `lk.bin`, `boot.img`, and `recovery.img` differ from Stock V3. Within
  boot and recovery only `sbin/y2v36route.sh` changes; both kernels remain
  exact. System, both Bluetooth implementations, signed Stock launcher,
  userdata, cache, preloader, logo, partition tables, and scatter remain exact.

The next physical gate is intentionally narrow: Volume Up must reach a usable
Stock root UI without the blank Rockbox HOME shield or persistent artifacts.
Only after that passes will native Stock Bluetooth and the no-button Rockbox
regression be retested.

## Stock V6 physical result

Physical result: **Bluetooth behavior passed; presentation gate failed**.

- Volume Up reached Stock and the native Stock Bluetooth page discovered,
  paired, and connected the JBL Flip 6. Stock playback routed over A2DP;
  play/pause, Next, disconnect pause, reconnect, and resumed JBL playback all
  passed.
- A following no-button boot reached Rockbox and resumed playback through the
  reconnected JBL, so the accepted Rockbox Bluetooth path remained intact.
- Stock released native animation at uptime 58.40 seconds, but explicit Stock
  Main did not own foreground until 67.79 seconds. That uncovered interval is
  the observed large black transition.
- On the Rockbox boot, `com.innioasis.y2` was still alive after Rockbox first
  owned foreground. The prior clean Rockbox boot had no such process. A paired
  A2DP reconnect can restart `Y1Application`, which unconditionally starts the
  vendor `StateBarService`; this matches the persistent upper-right artifacts.
- Rockbox still posted one complete 480x360 framebuffer, retained the V79
  single-framebuffer guard, promoted the top-row dirty update to a complete
  refresh, and held fullscreen flags at 5895. The old framebuffer and clipped
  update defects did not recur.

## Stock V7 design and candidate

V7 starts from the exact V6 candidate and changes only the route and route-guard
scripts inside boot and recovery:

- after Rockbox owns foreground, force-stop the hidden Stock process while
  native bootanimation still covers the display;
- fail closed if the process remains alive, then allow Rockbox to post its
  first complete framebuffer and root-ready release;
- on Volume-Up Stock, do not release animation at generic Android boot
  completion; wait until Stock Main is foreground and Stock runtime isolation
  has completed;
- defer the Volume-Up ready haptic to that same foreground/quiescence boundary
  so the cue no longer precedes the visible UI.

The signed Stock launcher, complete Android Bluetooth stack, accepted Rockbox
Bluetooth APK/system payload, LK Volume-Up marker, userdata, cache, kernels,
preloader, logo, and partition layout are byte-identical to V6.

Artifact: `build-intermediates/beta2-07-bluetooth-stock-v7-test.zip`

SHA-256: `1A66A8CD252F3D9997C411EA08991A19A74F8AB6C577530320492D88FA5BB0B8`

Offline result:

- Focused firmware validation passes 10/10 checks.
- Guarded-writer validation passes 9/9 with no device access.
- Two complete builds are byte-identical.
- Only `sbin/y2v36route.sh` and `sbin/y2v40routeguard.sh` change inside boot
  and recovery; both kernels and every other partition are exact.

Physical acceptance is now presentation-focused: Volume-Up Stock and no-button
Rockbox must transition directly from the animation to a usable foreground UI,
with no large black interval and no persistent upper-right artifacts. Bluetooth
functions already passed on the exact preserved system payload but remain part
of the final regression check before item 7 closes.

## Stock V7 physical test — partial result

- The guarded V7 flash completed and verified successfully.
- Volume-Up reached the Stock language-selection screen and then Stock root.
- Presentation still failed: after the second haptic the display dimmed, went
  black for about five seconds, and only then exposed Stock. The release gate
  must be revisited in the final boot-sequence branch; animation must remain
  bright and uninterrupted until the selected UI is genuinely drawable.
- Stock did not show its normal media-scan prompt, and Music remained empty
  despite the SD card being present. Requiring a USB-storage on/off cycle to
  trigger indexing is not acceptable. The current physical test must first
  distinguish an unmounted SD card from a mounted-but-unindexed media library.
- Bluetooth item 7 remains open. No pass or merge is permitted from this
  partial result.

Offline comparison after the missing-scan report established that this is not
a missing Stock or Rockbox Bluetooth payload:

- V7 `system.img` is byte-identical to the physically accepted Rockbox
  Bluetooth V2 and Stock V3 system image (`545EFFE2...A28ABA`).
- The Stock `MyLauncher.apk`, Android `Bluetooth.apk/.odex`,
  `MediaProvider.apk/.odex`, and `Settings.apk/.odex` extracted from V7 are
  byte-identical to official Stock 3.1.7.
- V7 `userdata.img` is also the exact official Stock sparse image. The SD card
  is mounted because Stock Files lists its music, so this is specifically a
  Stock database-scan launch failure rather than missing media or storage.
- The material handoff difference from the earlier scan-capable path is the
  reconstructed Volume-Up `SW_REBOOT` route: V6/V7 explicitly start Stock
  `MainActivity`, while the older path allowed Stock's normal HOME/Splash and
  boot receivers to establish its runtime. Stock source shows first-use scan
  initiation in `MainActivity` and boot/remount recovery in
  `BootCompletedReceiver`/`SDReceiver`. The V7 SD trace is required to identify
  which trigger was missed or interrupted before changing the handoff.

## Stock V7 SD root cause and V8 candidate

The V7 trace identifies a deterministic handoff bug, not a Bluetooth or storage
payload problem:

- Android completed at uptime 57.64 seconds and the first explicit Stock start
  succeeded.
- Stock correctly showed `SplashActivity`, then first-run
  `SetLanguageActivity`. V7 accepted only exact `MainActivity`, so it issued ten
  repeated Main starts over the legitimate language screen.
- The loop ended as `explicit-stock-handoff-failed` at uptime 88.13 seconds.
  No Stock-quiesced marker was created, so animation release came from the
  75-second fail-open at uptime 80.20 seconds. This explains the slow dim/black
  reveal.
- Stock source starts the first-use database scan from `MainActivity`. Repeated
  forced starts during the Splash/language transition explain why Files saw the
  mounted SD while Music remained unindexed.

V8 starts the signed Stock `SplashActivity` exactly once, then passively accepts
any foreground Activity owned by the signed Stock package. This covers the
legitimate Splash, first-run language, scan-dialog and root flows without
relaunching Main. It retains V7's Rockbox hidden-Stock cleanup and changes only
the route and guard scripts in boot/recovery.

Artifact: `build-intermediates/beta2-07-bluetooth-stock-v8-test.zip`

SHA-256: `98C09F61598C1E4D39009D28F0B3CFEE7FEC80CE6928A4A84AF1E59774A9504F`

Offline result:

- Focused validation passes 10/10.
- Guarded-writer validation passes 9/9.
- A repeat build is byte-identical.
- The offline writer plans 12 exact writes, finds zero protected overlaps,
  performs no whole-user erase, and reports no device access.
- System, official Stock launcher/Bluetooth/media files, accepted Rockbox
  Bluetooth V2, userdata, cache, LK, kernels and every other partition remain
  byte-identical to V7.

V8 remains a focused physical-test candidate, not an accepted Beta release.

## Stock V8 physical result

Physical result: **passed on the exact V8 candidate**.

- The guarded writer flashed the exact candidate twice, each time reaching
  `STEP:DONE` and `PROGRESS:100`. Before the reverse-order flash, the package
  was rehashed as
  `98C09F61598C1E4D39009D28F0B3CFEE7FEC80CE6928A4A84AF1E59774A9504F`.
- Stock-first testing reached the native language/Stock flow and automatically
  started its media scan without a USB-storage toggle. Stock Music populated
  and played normally.
- Stock freshly discovered, paired, and connected a JBL Flip 6. A2DP playback,
  Y2 play/pause and Next, disconnect pause, automatic reconnect, and resumed
  A2DP playback all passed.
- The following Rockbox boot reconnected the JBL, passed the same playback and
  control path, and showed no upper-right artifacts.
- After the identical candidate was reflashed to clear Y2 pairing data,
  Rockbox-first testing freshly discovered and paired the JBL and passed A2DP,
  controls, disconnect pause, reconnect, and resumed playback.
- The following Stock boot automatically scanned media, retained the shared
  Android bond created from Rockbox, automatically reconnected the JBL, and
  passed playback and controls in Stock.
- All four copied V8 sessions identify the exact V8 build. Both Stock sessions
  record a single successful native Splash handoff, Stock foreground ownership,
  completed isolation, and quiescence. Both Rockbox sessions record successful
  foreground ownership, hidden-Stock cleanup, and quiescence. No rejected V7
  relaunch loop or route failure appears.

Bluetooth item 7 is complete. Final boot timing/presentation stays in its
separate release gate. The fresh-Rockbox-first wheel `0 ms` regression observed
during the reverse-order run remains a wheel-intensity issue and will be fixed
from the integrated mainline rather than changing this accepted Bluetooth
branch.
