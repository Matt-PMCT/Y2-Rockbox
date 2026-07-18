# Y2 Session Handoff: V63 USB Return Hardening

Date: 2026-07-18 Australia/Sydney

## V62 Physical Result

V62 passed USB export, complete external theme transfer, theme selection, and cold
boot persistence. Rockbox sleep/wake and the three-second power menu also passed.

The user-provided photo confirms OneBit_OLED is installed and active. Its large
`Home`, graphical battery, and oversized menu are intentional 480x360 theme content.
The tiny overlapping `Rockbox` and `97%` text are not defined by OneBit and remain a
separate Rockbox skin/framebuffer-clear issue.

OneBit does not display volume feedback in the root menu. It defines a three-second
volume indicator on Now Playing. V62 did not capture volume-key events, so V63 must
prove audible volume changes during playback.

After USB closed, Rockbox returned, stock `MainActivity` then held visible focus for
about 0.760 seconds, and Rockbox returned again. The existing steady guard samples at
one-second intervals. Stock media-scan and storage-change dialogs also remain.

Evidence:

```text
Progress logs/v62-physical-theme-pass-stock-overlay/evidence-summary.md
source evidence files compared: 108
matching SHA-256 comparisons: 108
mismatches: 0
```

## V63 Firmware Artifact

```text
12_build_outputs/y2-v63-usb-return-hardening.zip
Size 363,892,565 bytes
SHA-256 58185E7D80330130E684713151DFC51AF6339F03ABA4E8E50EA7195D09F20359

recovery.img
Size 5,797,888 bytes
SHA-256 A968DD742C0EB79082EC2F9B350B6E55C718404C015159BEDCF4FE64E83A6811
```

Build assurance:

```text
base V62 ZIP SHA-256 B71FD137477BDA7384F68D19700FF027BF379B79FBB26D3ADE31EC397393EBAE
three identical complete V63 rebuilds
structural validation 21/21 PASS
generic Y2 package shape PASS
official comparison reference complete
SP Flash configuration PASS
all images fit their scatter partitions
```

## Exact V63 Delta

V63 is exact V62 except `recovery.img`. Inside recovery, only:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

The route and early-diagnostic scripts change identity/debug namespace only. The route
guard also:

1. Records when Rockbox-route `UsbStorageActivity` has been foreground.
2. Arms an eight-second rapid foreground window when that activity disappears.
3. Reasserts Rockbox immediately if another activity takes focus in that window.
4. Returns to V62's one-second cadence when the window expires.
5. Rearms on every later USB session.

Retained exactly:

- stock-process preservation, with no kill, force-stop, disable, or boot-property
  forgery;
- the real Android boot-completion bridge and bounded HOME fallback;
- sleep-aware foreground hold;
- preservation of the USB storage activity while the cable is active;
- LK, boot, system, APK/native Rockbox, recovery kernel/init/environment, and USB
  launcher.

## V63 Physical Test

Use only complete-package manual **Download Only**. Never use **Format All**, the
automatic updater, or individual partition selections.

Assume the official stock baseline has already passed:

1. Flash the complete V63 ZIP.
2. No-button boot once and require normal stock UI.
3. Fully power off and cold-boot while holding Volume Down.
4. Let Rockbox settle. Record whether stock root appears during startup; media dialogs
   are tracked separately.
5. Confirm OneBit_OLED is still selected after flashing.
6. Play a known track and open Now Playing.
7. Press Volume Down several times. Require clearly quieter audio and a volume display
   for about three seconds.
8. Press Volume Up several times. Require clearly louder audio and the same display.
9. Short-press Power to sleep, wake normally, and require responsive Rockbox.
10. Hold Power for three seconds and require the power menu.
11. Connect USB and require the USB-storage screen to remain visible.
12. Enable USB storage and require both expected Windows volumes.
13. Leave storage enabled for at least ten seconds, then safely eject both volumes and
    turn USB storage off.
14. Watch continuously for ten seconds. Require direct Rockbox return with no stock
    root screen before or after it. Record media dialogs separately.
15. Reconnect USB, reach the USB screen, then cancel or unplug before enabling storage.
16. Again watch for ten seconds. Require direct Rockbox return with no stock root
    screen.
17. Reconnect once more and confirm USB storage can still be enabled. This proves no
    stuck activity or volume state.
18. Power off immediately at the first failed gate. Do not repeat that failed path
    before preserving evidence.
19. Return the SD for `Y2_V63_DEBUG`, root `y2_v63_*_latest.txt`, and current Rockbox
    marker capture.

Do not fail V63 solely for the large OneBit layout, tiny duplicate theme text, initial
boot-completion stock exposure, or stock media dialogs. Record each separately.

## Next Development

If V63 passes both USB returns, V64 remains route quiescence and battery work: suppress
only unnecessary stock launcher/database activity after real boot completion while
retaining required Android services. Centre wake timing remains V65/V66. Editable,
volume-only Boot Settings remains the release-critical V67-V69 sequence.
