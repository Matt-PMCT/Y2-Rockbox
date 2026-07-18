# Y2 V64 Boot Stock-UI Analysis

Date: 2026-07-18 Australia/Sydney

## Result

The user-visible stock UI during both Volume Down boots is the known Android
boot-completion bridge. It is not a V64 regression and is not a Rockbox crash.

The complete SD capture is preserved under `sd-capture-20260718` with 102/102 matching
source-to-copy SHA-256 comparisons and zero mismatches.

## First Boot

```text
00:02:40.664 Rockbox displayed
00:02:40.874 stock MainActivity start requested by the stock process
00:02:41.170 Android began broadcasting BOOT_COMPLETED
00:02:41.959 stock MainActivity displayed
00:02:42.933 guard requested the existing Rockbox activity
00:02:43.079 Rockbox resumed
```

Approximate visible stock interval after display: 0.974 seconds.

## Second Boot

```text
00:04:36.037 Rockbox displayed
00:04:36.596 stock MainActivity start requested by the stock process
00:04:36.830 Android began broadcasting BOOT_COMPLETED
00:04:37.618 stock MainActivity displayed
00:04:38.334 guard requested the existing Rockbox activity
00:04:38.486 Rockbox resumed
```

Approximate visible stock interval after display: 0.868 seconds.

## Interpretation

Both boots selected `route=rockbox`. The stock process started `MainActivity` as part
of its normal HOME lifecycle immediately before Android completed boot. V64 preserved
that behavior intentionally because previous attempts to stop the stock package before
real boot completion broke power and route stability.

No Rockbox fatal exception, native fatal signal, ANR, force-stop, low-memory kill,
process death, or rapid relaunch failure occurred.

The sighting does not invalidate V64's USB-session test. Initial boot stock suppression
and route-aware stock launcher/database quiescence remain assigned to V65.
