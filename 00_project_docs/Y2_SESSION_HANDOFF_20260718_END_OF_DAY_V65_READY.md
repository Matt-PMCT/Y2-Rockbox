# Y2 Session Handoff: End of 2026-07-18, V65 Ready

Date: 2026-07-18 Australia/Sydney

## Device State Tonight

- The last firmware physically flashed to the Y2 is V64.
- V64 is powered off.
- V65 has not been flashed or physically tested.
- The SD card was safely ejected from Windows before V65 work; `D:` was confirmed
  absent.
- Tomorrow must start by flashing official stock and passing the complete stock
  baseline. Only then flash V65.

## V64 Final Result

V64 passed stock boot, Volume Down Rockbox boot, playback, both volume directions,
normal sleep/wake, the three-second power menu, persistent USB storage, safe disable,
and Rockbox return.

V64 failed one gate: physical cable unplug still showed stock `MainActivity` for about
one second before Rockbox returned. The complete capture is preserved with 161/161
matching hash and byte-count comparisons:

```text
Progress logs/v64-physical-usb-disconnect-failure/
```

The V64 latch worked. Stock started `MainActivity` at `00:13:15.420` from its
`BATTERY_CHANGED` plug transition. The shell guard detected disconnect immediately
afterward but did not execute `am start` until `00:13:16.714`, after stock had rendered.

## V65 Ready Artifact

```text
12_build_outputs/y2-v65-android-unplug-reassert.zip
size: 363,893,689 bytes
SHA-256: BE5AE3678FDE195ED6BD7396DF68F85F6A586AC1A7928DAB266BE7FC8E54D42C
```

Two package builds were byte-identical. Structural validation passed 20/20.

V65 detects Rockbox-route physical unplug inside Rockbox's existing battery receiver
and requests the existing Rockbox task at 0, 50, 150, and 350 ms. Every attempt
rechecks launch authority and screen state. V64's bounded shell guard remains fallback.
Stock is not killed, disabled, force-stopped, modified, or cleared.

## Tomorrow Start Order

1. Flash official stock.
2. Pass the full stock baseline.
3. Flash the complete V65 ZIP with Download Only. Never use Format All.
4. Pass no-button stock boot.
5. Cold boot Volume Down to Rockbox.
6. Pass playback, both volume directions, short sleep/wake, and power menu.
7. Run the full USB enable/eject/disable/ten-second-wait/physical-unplug test.
8. Run unplug-before-enable once.
9. Power off and return the SD immediately after the first failure or full pass.

Full steps:

```text
00_project_docs/Y2_V65_ANDROID_UNPLUG_REASSERT_BUILD_AND_TEST.md
```

## After V65

If both unplug paths pass, V66 addresses route-aware stock launcher/database
quiescence and the media/storage popups after real Android boot completion. V67 then
handles device-wide centre-wake diagnosis/correction. V69 remains the critical
editable volume-only Boot Settings and LK integration gate.

Do not start V66 before V65 physical evidence is copied, hash-verified, and debriefed.
