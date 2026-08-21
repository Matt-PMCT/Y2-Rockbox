# V88 physical USB-return display report

Collected from the removable card mounted as `D:` (`SD_CARD`) on 2026-07-29.
The Y2 system clock is incorrect, so the `20220101-*` directory names and
wall-clock timestamps must not be treated as real collection dates.

## Preserved material

- Five fresh diagnostic sessions:
  - `20220101-010831-rockbox-route-5a311348-7daa-44d2-a2ce-1edd6d80ff5e-116`
  - `20220101-152533-rockbox-route-dc653a22-1c8d-469b-b3bd-9ecbd79748c1-116`
  - `20220101-152533-stock-early-dc653a22-1c8d-469b-b3bd-9ecbd79748c1-118`
  - `20220101-152732-rockbox-early-59c06271-de23-47cd-871f-9e186a2751a4-110`
  - `20220101-152732-settings-route-59c06271-de23-47cd-871f-9e186a2751a4-108`
- Eight V88/V81 diagnostic files from the card root.
- 329 copied raw files, totalling 35,744,382 bytes.
- `sha256-manifest.csv` contains SHA-256 hashes for the copied raw evidence.

## Physical result

- USB storage could be enabled and used.
- Rockbox returned after USB storage was disabled and the cable was unplugged.
- The returned Rockbox display was initially reported as inset/scaled compared
  with its pre-USB presentation.

The file transfer and automatic Rockbox return are functional passes. Later
comparison photographs resolved the persistent inset appearance as SNAZZ3's
intentional theme layout, not a smaller Android framebuffer.

## Relevant event sequence

The long-running Rockbox session is
`20220101-010831-rockbox-route-5a311348-7daa-44d2-a2ce-1edd6d80ff5e-116`.
In `app-y2_rockbox_v81_continuous_handoff_marker.txt`:

1. Lines 1753-1754 record `RockboxActivity:onPause`.
2. Lines 1755-1756 record `UMS_DISCONNECTED`, but the storage receiver ignores
   it as an unarmed return.
3. Line 1757 records the existing Rockbox activity resuming.
4. Lines 1758-1759 record a dirty update promoted to a full-surface draw.
   The recorded geometry is correct:
   `native=480x360 surface=480x360 bitmap=480x360 dst=0,0-480,360`.
5. Lines 1763-1765 then record Android's delayed `surfaceChanged` callback.
   It clears and recreates the same 480x360 surface after the frame was drawn.
6. No later framebuffer update is present in the captured marker.

## Assessment

The evidence does not support an actual resolution or destination-rectangle
change. It supports a surface recreation/redraw ordering race during resume:
the existing framebuffer is drawn, then `surfaceChanged` recreates the bitmap
and clears the surface, and Rockbox does not issue another captured update.

The current implementation in
`11_rockbox_android/rockbox-y1/android/src/org/rockbox/RockboxFramebuffer.java`
also recreates `btm` and clears the surface inside `surfaceChanged()`. That is
consistent with the recorded ordering.

The boot-time config markers consistently identify `OneBitMono` for this
Rockbox process. There is no evidence in the captured return sequence that USB
changed the selected theme.

## Release interpretation

MacClassic uses an almost full-screen `468x354` UI viewport. SNAZZ3 uses
`%Vi(menuViewport,30,103,420,195,4)` and matching 30-pixel margins against a
black background. The photographs follow those definitions exactly.

The evidence still records a real frame-before-`surfaceChanged` ordering that
can be hardened defensively, but it does not show a reduced resolution or
destination rectangle and it does not establish a persistent USB scaling
fault. Count USB storage and automatic Rockbox return as passed for Beta
v0.1.0. V89 remains an unflashed hardening candidate rather than the beta
firmware.
