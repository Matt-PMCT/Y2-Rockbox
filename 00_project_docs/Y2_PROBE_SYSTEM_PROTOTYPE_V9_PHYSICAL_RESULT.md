# Y2 V9 Input-Capture Physical Result

Date: 2026-07-13

## Result

V9 physically passed its main input-capture goal.

The Y2 booted into the stock UI, performed its normal file scan, showed the language selection flow, and then automatically opened the probe activity. Hardware controls were delivered to the focused probe UI as Android key events.

The only tested control that did not update the app key logger was the lock/power button, which appears to remain handled by the Android/system power path.

## Package Tested

```text
12_build_outputs/y2-probe-system-prototype-rom-v9-input.zip
```

## Observed Storage

Windows exposed:

```text
F:\  internal/shared storage
G:\  microSD card labeled SD_CARD
```

V9 marker files found:

```text
F:\y2_probe_v9_input_marker.txt
F:\Android\data\org.y2rockbox.probe\files\y2_probe_v9_input_marker.txt
```

The root marker was preserved in the repository:

```text
Progress logs/y2_probe_v9_input_marker_physical_pass.txt
```

## Confirmed Key Events

The root marker confirmed app-level `dispatchKeyEvent` delivery for these key codes:

```text
4  BACK
19 DPAD_UP/wheel-up
20 DPAD_DOWN/wheel-down
21 DPAD_LEFT/previous
22 DPAD_RIGHT/next
24 VOLUME_UP
25 VOLUME_DOWN
66 ENTER/center
85 MEDIA_PLAY_PAUSE
```

Representative details:

```text
keyCode=19 keyName=DPAD_UP/wheel-up scan=103 device=3 source=0x101
keyCode=20 keyName=DPAD_DOWN/wheel-down scan=108 device=3 source=0x101
keyCode=21 keyName=DPAD_LEFT/previous scan=105 device=3 source=0x101
keyCode=22 keyName=DPAD_RIGHT/next scan=106 device=3 source=0x101
keyCode=66 keyName=ENTER/center scan=28 device=3 source=0x101
keyCode=85 keyName=MEDIA_PLAY_PAUSE scan=164 device=3 source=0x101
keyCode=4 keyName=BACK scan=158 device=3 source=0x101
keyCode=24 keyName=VOLUME_UP scan=115 device=1 source=0x101
keyCode=25 keyName=VOLUME_DOWN scan=114 device=1 source=0x101
```

Long presses produced repeated `ACTION_DOWN` events with increasing `repeat=` values, confirming hold detection is available at the app layer.

## Interpretation

V9 proves the stock-preserving firmware path can install and auto-launch a system app, and that the Y2 hardware controls needed for a Rockbox-style UI can be captured by a foreground Android activity through normal key event dispatch.

Rockbox work is no longer blocked on basic hardware key visibility. Remaining implementation work should focus on mapping these Android key events into Rockbox actions, handling power/lock separately, and fixing the display orientation before a Rockbox-bearing package is flashed.
