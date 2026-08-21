# Beta 2 Item 07 — Bluetooth

Date: 2026-08-21

Rockbox-focused branch: `beta2/07-bluetooth`

Combined integration branch: `beta2/07-bluetooth-stock-ui`

Status: **Rockbox V2 focused pass retained; combined Rockbox/Stock gate open**

The original V2 physical test proved the Rockbox half only. Native Stock
Bluetooth was not exercised, and later failed on the integrated image despite
passing on untouched official Stock. Stock V6 subsequently proved that native
Stock Bluetooth and the following Rockbox Bluetooth regression can both
function on one preserved system payload, but its Stock handoff exposed a long
black interval and the following Rockbox boot retained upper-right Stock-process
artifacts. Stock V7 is built and offline-validated to correct that presentation
and process-cleanup boundary. It still needs the complete combined physical
regression before the gate closes.

See `BETA_2_GATE_EXECUTION_ORDER.md` for its P01 priority and current exit gate.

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
- Stock UI opens its native Bluetooth manager, discovers and connects the same
  test device, routes Stock playback over A2DP, handles controls and
  disconnect/reconnect, and returns cleanly to Stock.
- Both routes pass on the same exact integrated image with a clean animation-to-
  foreground handoff and no hidden Stock-process overlay artifacts.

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

The Rockbox half of the Bluetooth gate passed on this candidate. The combined
gate remains open until the Stock integration branch passes both routes and the
presentation/process-cleanup regression on one exact image.
