# Y2 V75 Late Partial-Test Findings — 2026-07-24

## Evidence handling

The removable FAT32 card labelled `SD_CARD` was mounted at `D:` through the Apple SD
reader. The complete `Y2_V75_DEBUG` directory and all eight root V75 marker files were
copied to:

`E:\Y2-RockBox-evidence\v75-late-partial-test-20260724`

The capture contains 200 diagnostic files totalling 47,964,250 bytes. Source and copy
were checked file-by-file with SHA-256: zero files were missing and zero differed.

The exact USB reader accepted `CM_Request_Device_EjectW` with result zero and no veto.
`D:` was absent before source or build work began.

## Version identification

There are no V76 files on the card:

- no `Y2_V76_DEBUG` directory;
- no V76 app marker or snapshot;
- no V76 route, early, or USB-broker marker.

The partial test was V75. V76 was built and validated offline on 2026-07-22 but was not
flashed for this capture.

## What V75 physically demonstrated

The captured sessions confirm the intended default mapping:

- physical no-button path `stock` mapped to effective `rockbox`;
- physical Volume Up path `settings` mapped to effective `stock`;
- physical Volume Down path `rockbox` mapped to effective `settings`.

The effective Stock session is clean evidence that Volume Up routing was selected
correctly.

The effective Boot Settings session reached `Y2BootSettingsActivity` at uptime 19.14
seconds. At boot completion, uptime 22.79 seconds, the Innioasis `MainActivity`
reclaimed resumed activity and window focus. This is a 3.65-second late Stock takeover.

The later no-button Rockbox session dispatched its app broadcast successfully, but the
timeline still shows:

- elapsed 0: Innioasis `SplashActivity` resumed and focused;
- elapsed 1: Innioasis `MainActivity` resumed;
- elapsed 2: Android boot completed and Rockbox finally became the target foreground.

This proves the V75 app-broadcast route could work while still visibly exposing Stock.

## USB findings

At elapsed 186.039 and 186.173 seconds, V75 received duplicate `UMS_CONNECTED`
broadcasts. Both direct attempts to open
`com.android.systemui/.usb.UsbStorageActivity` failed with:

`SecurityException: ... not exported from uid 10007`

The calls came from the ordinary `org.rockbox:route` app UID 10043. V75 nevertheless
armed its USB window. On unplug, Rockbox paused/stopped, the battery fallback deferred
to the route coordinator, and `UMS_DISCONNECTED` was ignored because no media export
had armed a pending return.

Much later, a genuine `MEDIA_MOUNTED` event did produce a Rockbox recovery, but the
shield remained involved for roughly 6.65 seconds before hiding. This is recovery, not
the clean transition required for release.

No Rockbox crash, ANR, fatal exception, or low-memory kill is present. The failure is
route and USB ownership around a healthy Rockbox process.

## Consequence for the next test

No new behavioral change should be inferred from this card beyond V75 because V76 was
never run. V77 therefore freezes the already-built V76 root-owned behavior and changes
only:

- the build/debug identity to V77, preventing another version mix-up;
- SD diagnostic collection to include `usb-root-broker-<boot-id>.txt`.

V77 is the first required physical test of the root-owned boot Activity and root-owned
SystemUI USB broker.
