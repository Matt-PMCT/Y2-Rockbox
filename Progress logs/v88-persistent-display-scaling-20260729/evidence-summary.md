# V88 reported USB-return display evidence

Collected from the removable diagnostic card on 2026-07-29. The Y2 clock was
incorrect, so the `20220101-*` directory names and wall-clock timestamps are
not real collection dates.

## Preserved material

- Twenty diagnostic sessions from the first USB-affected Rockbox boot onward.
- Ten current V81/V88 marker, snapshot, and latest-pointer files from the card
  root.
- 1,531 raw files totalling 169,230,606 bytes.
- `sha256-manifest.csv` records the copied files and their hashes.
- Source-to-copy verification found zero missing files and zero SHA-256
  mismatches.

Raw evidence remains intentionally untracked.

## Physical result

- USB storage enabled and transferred files successfully.
- Rockbox returned after safe eject, disabling USB storage, and unplugging.
- Its display presentation was initially reported as incorrectly scaled/inset.
- A later theme comparison resolved the persistent inset appearance as SNAZZ3
  layout rather than framebuffer scaling.

## Display findings

The affected V88 process recorded:

```text
native=480x360
surface=480x360
bitmap=480x360
dst=0,0-480,360
displayMetrics=480x360
densityDpi=160
density=1.0
```

Window-manager captures likewise report a 480x360 physical display, 480x360
application area, and full `[0,0][480,360]` Rockbox window frames. Later cold
boots also record a full 480x360 first frame. The evidence therefore does not
show Android selecting a smaller resolution or destination rectangle.

The first affected USB return does expose a concrete lifecycle race in
`app-y2_rockbox_v81_continuous_handoff_marker.txt`:

1. Rockbox resumes.
2. A complete native frame is copied and drawn at full 480x360.
3. Android invokes `surfaceChanged` 58 ms later.
4. V88 replaces the framebuffer bitmap and clears the new surface.
5. No subsequent framebuffer update is captured in that session.

V88's `surfaceChanged()` implementation unconditionally creates a new blank
480x360 bitmap and clears the surface. That exactly matches the destructive
ordering in the physical marker.

The active theme is consistently reported as OneBitMono. Its packaged V88
resource is the already-patched 2,230-byte full-width version using:

```text
%Vi(menu,0,48,480,268,-)
```

The older 30-pixel horizontal inset resource is not present in the packaged
V88 payload. A before/after screen photograph remains useful during the V89
test because the logs can prove geometry and draw ordering, but cannot show
the final LCD pixels.

## Physical photograph resolution

Later side-by-side photographs showed:

- MacClassic filling almost the complete LCD; and
- SNAZZ3 drawing its header, list and footer with visible black margins.

The packaged theme definitions match the photographs:

```text
SNAZZ3:
%Vi(menuViewport,30,103,420,195,4)

MacClassic:
ui viewport: 6,3,468,354,1,000000,FFFFFF
```

SNAZZ3 also places its 420-pixel separator lines and other UI elements at
`x=30`. Its black background blends into the bezel and makes the layout look
like a smaller display. It is nevertheless a 480x360 port and its WPS defines
a full `%V(0,0,480,360,-)` drawing area.

The photographed persistent presentation is therefore not an Android
resolution change and not a USB scaling defect. V88's USB file transfer and
automatic Rockbox return count as a beta pass.

## Hardening direction

V89 retains the last complete 480x360 RGB565 bitmap across surface recreation.
When `surfaceChanged` follows a USB-return frame, it redraws that cached frame
into the current full-screen destination instead of replacing it with an empty
bitmap. A genuinely new first surface still clears to black until Rockbox
supplies its first native frame. This remains a physically untested defensive
hardening experiment and is not included in Beta v0.1.0.
