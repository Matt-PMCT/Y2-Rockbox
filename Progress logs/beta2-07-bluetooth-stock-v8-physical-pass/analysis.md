# Bluetooth Stock V8 physical acceptance

Date: 2026-08-21

Branch: `beta2/07-bluetooth-stock-ui`

Artifact: `beta2-07-bluetooth-stock-v8-test.zip`

SHA-256: `98C09F61598C1E4D39009D28F0B3CFEE7FEC80CE6928A4A84AF1E59774A9504F`

## Physical result

Bluetooth passed in both cold-boot orders on two flashes of the exact same
artifact.

### Stock then Rockbox

- Volume-Up reached Stock and the automatic media scan ran without a USB
  storage toggle. Stock Music populated and played normally.
- Stock discovered and freshly paired a JBL Flip 6. A2DP playback, Y2
  play/pause, Next, disconnect pause, automatic reconnect, and resumed A2DP
  playback all passed.
- The following no-button boot reached Rockbox without upper-right artifacts.
  The JBL reconnected, and Rockbox playback, Y2 controls, disconnect pause,
  reconnect, and resumed A2DP playback all passed.

### Rockbox then Stock

- The identical artifact was flashed again after its package hash was
  reverified. This reset Y2 userdata and Bluetooth bonds.
- No-button Rockbox discovered and freshly paired the JBL. A2DP playback,
  play/pause, Next, disconnect pause, reconnect, and resumed playback passed.
- The following Volume-Up boot reached Stock and ran its automatic media scan.
  Stock retained the Android bond created from Rockbox, automatically
  reconnected the JBL, and passed playback, controls, disconnect pause,
  reconnect, and resumed A2DP playback.

## SD evidence

The four copied V8 sessions identify build
`y2-beta2-bluetooth-stock-v8-native-stock-startup`.

- Both Stock sessions report `dispatch=success`, one
  `stock_handoff=single-native-splash-start`, one
  `stock_handoff=submitted-once`, Stock foreground ownership, completed runtime
  isolation, and diagnostic quiescence.
- Both Rockbox sessions report `dispatch=success`, Rockbox first foreground,
  completed hidden-Stock cleanup, and diagnostic quiescence.
- None of the four sessions contains the rejected V7 repeated-Main handoff
  failure, a route-dispatch failure, incomplete isolation, panic, fatal error,
  or boot loop marker.

The Bluetooth gate is physically accepted. Final boot timing and presentation
remain owned by the separate pre-release boot gate. The independently observed
fresh-Rockbox-first `0 ms` wheel-vibration regression remains owned by the
wheel-intensity gate and is not folded into this Bluetooth branch.
