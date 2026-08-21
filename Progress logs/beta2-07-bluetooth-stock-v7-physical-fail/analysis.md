# Bluetooth Stock V7 physical failure analysis

Source session:
`20220101-021948-stock-route-f8af7b82-d9e5-4df6-be62-cb06b691413d-117`

- V7 correctly resolved the Volume-Up `SW_REBOOT` marker to the Stock route.
- Android reported boot completion at uptime 57.64 seconds.
- The first explicit Stock start succeeded. Its result was the signed Stock
  `SplashActivity`, followed by the legitimate first-run
  `SetLanguageActivity`.
- V7 incorrectly required exact `MainActivity` foreground ownership. It treated
  the language screen as failure and issued ten repeated Main launches.
- Every retry returned a valid Stock-owned foreground screen, but the loop
  still ended as `explicit-stock-handoff-failed` at uptime 88.13 seconds.
- Because no `stock-quiesced` marker was created, the presentation guard used
  its 75-second fail-open at uptime 80.20 seconds. This explains the dim/black
  interval and delayed Stock reveal.
- Stock Files could see the SD music, but Stock Music was empty and no normal
  media-scan prompt appeared. The repeated activity launches interfered with
  the first-use path where signed Stock `MainActivity` starts
  `DatabaseRefreshService.scanAll()`.
- V8 must start native Stock Splash once, accept signed Stock Splash/language/
  Main foreground states, and never relaunch Main over a legitimate Stock page.

The SD FAT32 volume passed macOS read-only verification with exit code 0.
