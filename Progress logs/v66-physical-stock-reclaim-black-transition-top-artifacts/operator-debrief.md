# Y2 V66 Physical Operator Debrief

Date: 2026-07-19 Australia/Sydney

## Result

V66 failed its clean-presentation gate but retained the functional V65 baseline.

- Stock baseline passed.
- Volume Down reached the Rockbox loading and title screens.
- Top-row artifacts appeared during startup.
- Stock root UI and media/storage dialogs then displaced Rockbox.
- Sleep/wake, the three-second power menu, playback volume, USB activity, and both
  Windows storage volumes worked.
- After safe eject and disabling USB storage, the display glitched through black,
  a brief Rockbox title, black again, and then required sleep/wake to expose Rockbox.
- Physical unplug produced black plus top-row artifacts before Rockbox returned.
- SNAZZ3 could be selected after the return.

The operator powered the device off and requested the SD card be safely ejected before
project work. The card was ejected through the Windows media-eject API. The empty D:
reader remained enumerated, but no D: volume, filesystem, capacity, or accessible path
remained. No V66 SD files were copied in this session.

## Why V66 Regressed

V66 added an unpaced `continue` path during its sixteen-second quiescence window. That
path repeatedly ran foreground and service `dumpsys` probes without sleeping. V65 did
not have this loop. The added load is the direct code-level difference consistent with
V66's black transitions, delayed surface recovery, and worse foreground behavior.

V66 also sent the stock service's `CANCEL_SCAN` action and immediately issued
`am stopservice`. The decompiled service dismisses its scan dialog from coroutine
completion/finalization, while `onDestroy()` cancels the whole service scope. Immediate
destruction can therefore prevent the intended dialog cleanup.

Finally, the stock storage-changed prompt is created by `BootCompletedReceiver`, not by
`DatabaseRefreshService`. Service-only cancellation could never cover that second
window.

## Theme Persistence

Theme persistence is already implemented:

- V41 corrected default-config ownership to `generated && !current`.
- V62 physically proved an externally installed OneBit theme remained selected after a
  complete power-off and cold Volume Down boot.
- V67 retains the exact V66 system/APK payload and adds SNAZZ3 persistence to the
  integrated boot/USB physical gate.

The separate public-update gate remains necessary because the development
stock-baseline/full-package process is not the intended user update workflow.
