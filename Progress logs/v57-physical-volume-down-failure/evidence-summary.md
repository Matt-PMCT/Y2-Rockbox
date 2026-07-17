# V57 Physical Debrief: Route Succeeded, Inline Window Missed

Date: 2026-07-17 (Australia/Sydney)

## Physical result

- The complete V57 no-key stock gate passed.
- The operator noted a slight transient black screen during the otherwise normal stock
  boot. V57 changes only recovery-side alternate-route scripts, so this observation is
  recorded but is not evidence of a V57 normal-boot payload regression.
- The first disconnected Volume Down cold boot did not leave Rockbox visible.
- The device was powered off and the removable SD was returned to the PC.

The Android evidence is complete enough to choose the next correction. No additional
visual reconstruction is required for the V58 design.

## Evidence custody

The removable FAT32 volume was verified as `D:` / `SD_CARD`. The complete
`Y2_V57_DEBUG` tree and both V57 root markers were copied read-only to:

`Progress logs/v57-physical-volume-down-failure/sd-capture-20260717/`

The copy contains 48 files and 54,352,390 bytes. All 48 copied files matched their SD
sources by SHA-256. The SD was then safely ejected; `D:` was confirmed absent.

Root markers:

- `y2_v57_rockbox_latest.txt`: 423 bytes,
  SHA-256 `7B2914DA3335E83DCDBDCA2876958645C20F3233DB3552DAEBFA1BFAB83C1C6B`
- `y2_v57_rockbox_early_latest.txt`: 448 bytes,
  SHA-256 `5AE7F5A7B5E09BEB3A30228FEFCB02D728646F2ECB301E30955CBCADB76546D8`

Both bounded sessions reached their explicit completion records: the route collector
completed its 300-second window and the early collector completed its 600-second window.

## Decisive timeline

All timestamps below are from the same boot ID
`20f1997f-de4b-4a8e-b7b9-9e70f7dbd75c`.

| Time | Evidence |
|---|---|
| 00:02:14.214 | Rockbox receives `org.rockbox.y2.FIRMWARE_ROUTE`. |
| 00:02:14.305 | Activity Manager accepts the explicit RockboxActivity start. |
| 00:02:14.310 | Activity events create task 2 and RockboxActivity. |
| uptime 19.36 | V57 validates `Broadcasting:` plus `Broadcast completed:` and writes the current-boot dispatch signal. |
| uptime 19.43 | The route script immediately proves `mFocusedActivity` and `mFocusedApp` are RockboxActivity. |
| 00:02:14.896 | The still-running stock SplashActivity requests stock MainActivity, 586 ms after RockboxActivity was created. |
| 00:02:14.897 | Activity Manager pauses RockboxActivity and moves the stock task to the front. |
| 00:02:15.016 | RockboxActivity reports `onResume`. |
| 00:02:15.107 | RockboxActivity reports `onPause`, 91 ms after resume. |
| uptime 19.98 | The separate V57 guard notices the dispatch signal about 620 ms after it was written. |
| uptime 20.06–27.60 | All 60 guard probes see stock MainActivity; the guard exits without killing anything. |
| 00:02:15.540 | Stock MainActivity reports `onResume`. |
| 00:02:15.994 | Activity Manager reports stock MainActivity launch completion. |

The route-side `09-route-outcome-timeline.txt` captured Rockbox foreground at elapsed
zero. This proves the foreground matcher and route succeeded. The guard did not fail
because of unavailable tools or component-name matching; it simply began after the
sub-second proof window had closed.

## What did not fail

- The firmware route broadcast was delivered and validated.
- RockboxActivity was created and reached `onResume`.
- RockboxService was created and remained in PID 1441.
- The later app evidence records framebuffer construction and a healthy native-main
  checkpoint.
- No Rockbox Java crash, native fatal signal, ANR, force-stop, low-memory kill, or process
  death appears in either full logcat or the Activity Manager events buffer.
- V57's fail-safe worked: without its own positive foreground sample, the guard performed
  zero stock-process actions.

This was a foreground race, not a Rockbox crash.

## V58 correction boundary

V57 already obtains valid foreground proof in the route process before stock's delayed
MainActivity launch. V58 therefore moves the guarded, exact stock-process action into
that existing inline proof point:

1. keep the exact V57 firmware payload outside `recovery.img`;
2. keep validated broadcast delivery and current-boot identity;
3. sample Activity and Window Manager immediately after dispatch;
4. require the selected target package and class in the same proof snapshot;
5. only then kill exact `com.innioasis.y2` process names, never a package force-stop;
6. log the proof, exact PID/name, result, post-action process state, and any target
   reassertion in a dedicated inline-takeover record;
7. retain the separate guard as fallback/ongoing ownership coverage;
8. retain route, full logcat, Activity Manager events, early diagnostics, completion
   records, and removable-SD copies under a distinct `Y2_V58_DEBUG` root;
9. perform no stock action if delivery or inline foreground proof is absent.

This is the smallest correction that acts inside the measured 586 ms race rather than
trying to make a one-second observer catch a 91 ms resumed interval.
