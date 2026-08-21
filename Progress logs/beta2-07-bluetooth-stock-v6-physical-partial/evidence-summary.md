# Stock Bluetooth V6 physical result

- Branch: `beta2/07-bluetooth-stock-ui`
- Build: `beta2-07-bluetooth-stock-v6`
- Rockbox boot ID: `4e79d7af-4ced-4b85-8f4b-c8ac21414154`
- Stock boot ID: `a340f8f1-5e55-4f69-ad35-07561498a0e5`
- Result: functional Bluetooth pass; presentation fail

## Passed

- Volume-Up Stock reached the native Stock UI.
- Stock discovered, paired, and connected the JBL Flip 6.
- Stock A2DP playback, Y2 play/pause and Next passed.
- JBL power-off paused playback; reconnect plus Y2 Play resumed through JBL.
- The following no-button Rockbox boot reconnected the JBL and resumed A2DP
  playback.
- Rockbox posted one complete 480x360 framebuffer, skipped its second attach,
  promoted the top-row dirty update to a full refresh, and retained fullscreen
  flags 5895.

## Failed

- Stock released native animation at uptime 58.40 seconds. Explicit Stock Main
  did not own foreground until 67.79 seconds, exposing the large black gap.
- The following Rockbox boot retained upper-right artifacts after root UI.

## Root cause

At the Rockbox target-foreground proof, process `com.innioasis.y2` was alive.
The earlier clean Rockbox boot recorded no exact Stock process. A paired A2DP
reconnect can start the vendor application after the route script's first
force-stop. `Y1Application` unconditionally starts `StateBarService`; earlier
overlay evidence already ties that service to the upper-right residue and shows
that root force-stop clears it.

The Rockbox framebuffer, full-surface refresh, and immersive-window repairs are
present, so this is not a regression of the V68/V79 drawing fixes.

## V7 correction

- Keep native animation over Stock until Stock Main is foreground and runtime
  isolation completes.
- Force-stop hidden Stock after Rockbox owns foreground but before Rockbox's
  first complete frame and root-ready release.
- Fail closed if the hidden process does not quiesce.
