# Y2 V65 Android Unplug Reassert

Date: 2026-07-18 Australia/Sydney

## Artifact

```text
12_build_outputs/y2-v65-android-unplug-reassert.zip
size: 363,893,689 bytes
SHA-256: BE5AE3678FDE195ED6BD7396DF68F85F6A586AC1A7928DAB266BE7FC8E54D42C
```

Two complete package builds were byte-identical. Offline validation passed 20/20.

## Purpose

V64 proved that its cable-session latch and disconnect re-arm work, but stock
`BaseReceiver.toHome()` starts stock `MainActivity` from `BATTERY_CHANGED` before the
shell guard can react to the later kernel USB disconnect.

V65 keeps the V64 shell guard as fallback and adds a bounded response inside the live
Rockbox process:

1. keep Rockbox `BatteryMonitor` registered during the native session;
2. detect a powered-to-unplugged transition (`plugged > 0` to `plugged == 0`);
3. verify the saved and firmware route still allow Rockbox;
4. refuse to reassert while the display is asleep;
5. request the existing single-task Rockbox activity at 0, 50, 150, and 350 ms.

There is no stock process kill, package force-stop, component disable, clear-data,
preferred-HOME mutation, forged boot completion, or stock APK modification.

## Exact Delta

Relative to V64, only these firmware members change:

```text
recovery.img
system.img
```

`system.img` changes only `/app/Rockbox.apk`. The APK payload change is
`classes.dex` plus its three signing metadata entries. All 42 native APK and system
libraries are exact V54/V64.

Within `recovery.img`, only these diagnostic script identities change:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

Recovery kernel, init, environment, USB launcher, LK, boot, userdata, stock package,
Rockbox native code, and V64 USB guard behavior remain unchanged.

## Tomorrow's Physical Gate

1. Flash official stock first using the established full stock procedure.
2. Pass the complete official-stock baseline, including boot, power, sleep/wake, and
   USB behavior.
3. Flash the complete V65 ZIP using Download Only. Never use Format All.
4. Boot with no button held and require normal stock UI.
5. Power off, then cold boot while holding Volume Down.
6. Record any stock UI during Rockbox loading separately from later USB behavior.
7. Require stable Rockbox root, then play one track.
8. Verify Volume Up and Volume Down both change audible volume.
9. Verify one normal short-power sleep/wake cycle.
10. Verify the three-second power menu.
11. Connect USB and require the SystemUI storage page to remain visible.
12. Enable storage, wait ten seconds, and confirm both Windows volumes.
13. Safely eject both volumes, disable storage, and require Rockbox return.
14. Keep the cable attached for ten seconds after Rockbox returns.
15. Physically unplug. Require no visible stock root UI and responsive Rockbox.
16. Reconnect, wait for the USB page, then unplug before enabling storage.
17. Again require direct, responsive Rockbox with no visible stock root UI.
18. Power off after the first failure or after the complete pass and return the SD for
    `Y2_V65_DEBUG` capture.

Do not continue into V66 work until the V65 SD evidence is preserved and verified.
