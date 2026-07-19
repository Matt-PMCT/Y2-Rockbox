# Y2 V66 Route Quiescence

Date: 2026-07-19 Australia/Sydney

## Artifact

```text
12_build_outputs/y2-v66-route-quiescence.zip
size: 363,894,565 bytes
SHA-256: 7569277666541C141C24515917FD7AD9FBBA86E9BBE3C5C1AD72F9810B51A7A7
```

Three complete package builds were byte-identical. Offline validation passed 20/20.

## V65 Result

V65 passed direct Rockbox boot, playback, both volume directions, sleep/wake, the
three-second power menu, full USB export/return, physical unplug after storage disable,
and unplug-before-enable. Neither unplug path visibly exposed stock root UI.

The remaining stock media-scan and storage dialogs are exact foreground windows from
the preserved Innioasis `DatabaseRefreshService`. They appeared after real Android
boot completion and again when storage remounted after USB export.

## Exact V66 Delta

V66 is exact V65 except `recovery.img`. Inside recovery, only these three diagnostic
scripts change:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

Only `y2v40routeguard.sh` gains behavior. LK, boot, system, userdata, the V65 Rockbox
APK and Android unplug response, all native libraries, the stock APK, recovery
kernel/init/environment, and USB launcher remain exact V65.

## Route Quiescence

After real `sys.boot_completed=1`, and only while the firmware route is Rockbox, the
guard uses:

- one bounded sixteen-second fast window after the boot-completion bridge;
- a bounded eight-second re-arm when a stock overlay is observed;
- an exact running-service check for
  `com.innioasis.y2/com.innioasis.y1.service.DatabaseRefreshService`;
- the service's own `com.innioasis.y1.CANCEL_SCAN` action; and
- `am stopservice` against that service only.

If a stock overlay takes focus while the display is awake, V66 also requests the
existing single-task Rockbox activity.

V66 does not force-stop or disable the package, signal the stock process, patch the
stock APK, stop Android's media provider, alter SystemUI, clear data, mutate HOME,
or forge boot completion.

## Physical Gate

1. Flash official stock and pass the complete stock baseline first.
2. Flash the complete V66 ZIP with **Download Only**. Never use Format All.
3. Boot with no button held and require normal stock UI.
4. Power off, then cold boot while holding Volume Down.
5. Require stable Rockbox root with no stock scan dialog or storage-change dialog.
6. Record any brief Toast separately; do not confuse it with stock root UI.
7. Play one track and verify both audible volume directions.
8. Verify one normal short-power sleep/wake cycle.
9. Verify the three-second power menu.
10. Connect USB and require the SystemUI storage page.
11. Enable storage, wait ten seconds, and confirm both Windows volumes.
12. Safely eject both volumes and disable storage.
13. Require direct Rockbox return without the Innioasis scan dialog.
14. Keep the cable attached for ten seconds, then physically unplug.
15. Require responsive Rockbox with no stock root UI or stock scan dialog.
16. Reconnect and unplug from the USB page before enabling storage.
17. Again require direct responsive Rockbox without stock root UI or scan dialog.
18. Run one final short-power sleep/wake cycle.
19. Power off after the first failure or the full pass.
20. Return the SD and preserve `Y2_V66_DEBUG` plus current V66 root markers.

The brief upper-menu/top-row artifact is recorded but remains a later
display/framebuffer-clear gate. Centre-button wake latency remains V67.
