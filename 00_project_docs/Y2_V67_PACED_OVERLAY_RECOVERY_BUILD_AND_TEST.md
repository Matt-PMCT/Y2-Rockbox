# Y2 V67 Paced Overlay Recovery

Date: 2026-07-19 Australia/Sydney

## Artifact

```text
12_build_outputs/y2-v67-paced-overlay-recovery.zip
size: 363,894,624 bytes
SHA-256: 4D53BA76B2AB3A2FD4899BFA79A859624A766330A9C84575B58426C7456E6484
```

Three complete builds were byte-identical. Offline validation passed 21/21.

## Why V66 Failed

V66 introduced an unpaced sixteen-second `dumpsys`/service-probe loop, immediately
destroyed the scan service after requesting its cleanup, and did not cover the separate
storage prompt created by `BootCompletedReceiver`.

## Exact V67 Delta

V67 is exact V66 except `recovery.img`. Inside recovery only the three diagnostic
scripts change identity; only `y2v40routeguard.sh` changes behavior.

- The bounded quiescence loop now sleeps one second per cycle.
- Scan cancellation is cooldown-limited and no longer immediately stops the service,
  allowing its own dialog-cleanup path to run.
- A focused `com.innioasis.y2` window can receive one cooldown-limited Back event,
  followed by Rockbox task restoration.
- The action is Rockbox-route-only, after real boot completion, and only while awake.
- V66's LK, boot, system, userdata, Rockbox APK, theme/config behavior, USB launcher,
  power behavior, native libraries, and recovery kernel/init remain exact.

There is no package force-stop, process kill, component disable, clear-data, HOME
mutation, stock APK patch, platform media-service stop, or forged boot completion.

## Focused Physical Gate

Assume flashing and stock baseline pass.

1. Cold boot holding Volume Down.
2. Require Rockbox without stock root UI or media/storage dialogs.
3. Record any black transition or top-row artifact.
4. Play a track; test volume up/down, sleep/wake, and the three-second power menu.
5. Select SNAZZ3 and return to Rockbox root.
6. Connect USB, enable storage, confirm both drives, and wait ten seconds.
7. Safely eject both drives, disable storage, then unplug.
8. Require one direct responsive SNAZZ3 Rockbox return without stock UI or dialogs.
9. Power off fully and cold boot Volume Down again.
10. Require SNAZZ3 still selected; run one final sleep/wake.
11. Power off and return the SD for `Y2_V67_DEBUG` evidence.

Stop at the first stock root/dialog recurrence, sustained black screen, lost theme, or
unresponsive Rockbox.
