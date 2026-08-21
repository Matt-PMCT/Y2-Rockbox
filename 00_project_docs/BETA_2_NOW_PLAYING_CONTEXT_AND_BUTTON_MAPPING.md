# Beta V2 Now Playing Context and Button Mapping

Date: 2026-08-22

Status: **MERGED INTO LOCAL MAIN — PHYSICAL REGRESSION OPEN**

Integration commit: `369006dcd6d000d69dd09f3f7d46538486b551dd`

Rockbox submodule commit: `1dc8d4b0ac4e926d7e4536de723b435739b2bbbd`

## Purpose

Beta V2 now gives the Y2 a direct physical route to Rockbox's standard Now
Playing context menu. This makes the existing bookmark controls usable without
changing the established Back/Menu navigation or track-seeking gestures.

## Now Playing mapping

| Control | Gesture | Result |
|---|---|---|
| Centre | Short press | Play/pause |
| Centre | Hold for one second | Open the Now Playing context menu |
| Back/Menu | Short press | Return to the Rockbox root |
| Back/Menu | Hold | Return to the previous browser context |
| Previous | Short press | Previous track |
| Previous | Hold | Seek backward; release stops seeking |
| Next | Short press | Next track |
| Next | Hold | Seek forward; release stops seeking |
| Wheel anticlockwise / Volume Down | Turn or press | Volume down |
| Wheel clockwise / Volume Up | Turn or press | Volume up |

The Centre prerequisites are deliberately exact. Releasing Centre after a long
press does not also toggle play/pause, so one gesture produces one action. The
dedicated Play/Pause control remains the primary hardware playback control;
short Centre is retained as a compatible second control for Beta V2.

## Context menu and audiobooks

The long-Centre route opens Rockbox's existing WPS context menu. That menu
includes Bookmarks, with the existing create/list functions, as well as
playlist, sound, playback, track-information, plugin and other standard
Now Playing actions when supported by the build.

This change exposes the bookmark feature; it does not replace Rockbox's
bookmark or Automatic Resume implementation. Physical acceptance must confirm
bookmark creation and return behavior on the Y2 before the release gate closes.

## Future lyrics behavior

Lyrics should initially be reached through the Now Playing context/plugin path,
using Rockbox's existing Lrcplayer support. Short Centre should remain
play/pause for Beta V2. A dedicated lyrics shortcut can be reconsidered only
after the lyrics workflow is defined and physically tested; it should not
consume a primary playback gesture by default.

## Offline proof

Run:

```sh
python3 00_tools/validate_y2_beta2_now_playing_navigation.py
```

Result on 2026-08-22: **12/12 passed**. The checks cover the exclusive Centre
and Back/Menu mappings, modeled short/long event sequences, release-through
suppression, Android key translation and the WPS context/bookmark route. No
device was accessed and no firmware or flash artifact was created.

## Required physical regression

1. Play a known track and open Now Playing.
2. Short-press Centre and require one play/pause action.
3. Long-press Centre and require one context menu with no playback toggle when
   the key is released.
4. Open Bookmarks, create a bookmark, leave the track and verify the intended
   bookmark/resume flow.
5. Recheck short/long Back/Menu and short/long Previous/Next behavior.
6. Confirm the dedicated Play/Pause control still works.
7. With the screen off, confirm a Centre wake does not select an item or open
   the context menu.

## P11 integration note

This is a Rockbox runtime-source change. The previously recorded P11
PictureFlow candidate predates it and is superseded for the next test build.
P11 must incorporate the latest local `main`, rebuild and record the new parent
commit, Rockbox submodule commit and package hash before physical testing. This
work does not modify the active P11 branch or its worktree.
