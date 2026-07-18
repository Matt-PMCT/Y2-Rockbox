# Y2 V62 Physical Theme and USB Debrief

Date: 2026-07-18 Australia/Sydney

## Physical Result

V62 passed the release-critical user theme workflow:

- Volume Down reached stable Rockbox.
- Rockbox sleep/wake and the three-second power menu worked.
- USB storage remained visible and exported both Windows volumes.
- The complete OneBit_OLED `.rockbox` tree was copied to internal storage.
- The theme appeared, loaded, and remained selected after a cold Rockbox boot.
- Rockbox returned after USB, but stock UI was visible for about one second between
  two Rockbox foreground periods.
- Stock media-scan and storage-change dialogs still appeared.

No current Rockbox crash, ANR, fatal signal, or low-memory failure explains the
foreground transitions. The expected process stop while internal storage was
unmounted is present.

## Exact Post-USB Race

The guard preserved `UsbStorageActivity` through the export. After it closed:

```text
00:09:15.639 UsbStorageActivity surface disconnected
00:09:16.461 Rockbox focused after the existing guard request
00:09:19.496 stock MainActivity explicitly started
00:09:20.114 stock MainActivity focused
00:09:20.177 stock MainActivity displayed
00:09:20.874 Rockbox focused again
```

The second visible stock interval was about 0.760 seconds. V62's steady guard sleeps
for one second after every sample, so stock can finish drawing before the next
correction. This is the direct basis for V63's bounded post-USB rapid guard.

## Theme Photo

Preserved image:

```text
sd-capture-20260718/v62-onebit-oled-stock-status-overlay.jpeg
SHA-256 1066BE4BAA9D837CCB444F64A15BA4B50D7C79D39082D212F6720C5450CC0C18
```

The OneBit SBS intentionally defines a large `Home` title, graphical battery, and a
420x210 menu viewport on the native 480x360 display. Those parts are expected theme
content, not stock UI.

The tiny overlapping `Rockbox` label and numerical `97%` are not defined by the
OneBit SBS. Its numerical battery viewport is commented out. These marks are tracked
as stale Rockbox skin/framebuffer content and are separate from the Android stock
activity race.

OneBit has no volume overlay in its root menu. Its WPS/Now Playing skin displays the
volume viewports for three seconds after a volume change. V62 input evidence does not
contain volume-key events, so physical volume function remains to be proved while a
track is playing.

## Evidence Preservation

```text
capture root: Progress logs/v62-physical-theme-pass-stock-overlay/sd-capture-20260718
source evidence copied and compared: 108 files
source-to-copy SHA-256 matches: 108
mismatches: 0
capture files including manifest and supplied photo: 109
capture bytes including manifest and supplied photo: 56,952,095
```

The removable `D:` volume became inaccessible after the dismount sequence before V63
work began.
