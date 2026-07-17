# Y2 V57 Physical Inline-Guard Miss and V58 Plan

Date: 2026-07-17

## Status

V57 is physically rejected for the Volume Down route and must not be reflashed. Its
complete no-key stock gate passed. During the first Volume Down test, Android did start
Rockbox, but stock reclaimed the foreground before V57's separate guard began its proof
probes.

The verified physical evidence is preserved under:

`Progress logs/v57-physical-volume-down-failure/`

The detailed evidence summary is:

`Progress logs/v57-physical-volume-down-failure/evidence-summary.md`

## Exact finding

V57 fixed the V56 guard's unavailable-tool and component-matching defects. The remaining
failure is now narrower:

- the validated broadcast created RockboxActivity at `00:02:14.310`;
- the route process proved Rockbox foreground immediately at uptime 19.43 seconds;
- stock SplashActivity requested MainActivity at `00:02:14.896`;
- RockboxActivity's measured resumed interval was only 91 ms;
- the separate guard noticed the signal roughly 620 ms after it was created and then saw
  only stock for all 60 probes;
- no Rockbox crash, ANR, native fatal signal, force-stop, low-memory kill, or process
  death occurred.

V57's fail-safe correctly performed no process action without its own proof. The evidence
also shows why another cadence adjustment would be fragile: the route process already
has the required proof at the only reliable point in the race.

## V58 implementation contract

V58 will be a recovery-only correction over exact V57.

It must:

1. preserve every complete firmware ZIP member except `recovery.img`;
2. preserve the recovery kernel and change only the route, guard, and early-diagnostic
   scripts required for the distinct V58 identity and evidence root;
3. keep the full boot ID and validated broadcast-output gate;
4. use the route process's immediate Activity/Window Manager proof;
5. require both selected target package and selected target class before any stock
   process action;
6. kill only exact `com.innioasis.y2` or `com.innioasis.y2:*` process names;
7. never use `am force-stop`, package disablement, or persistent package-state changes;
8. record pre-action proof, process rows, exact PID/name, kill result, post-action state,
   and reassert output in a dedicated inline-takeover file;
9. retain the separate guard for fallback/reassertion and retain full bounded route,
   Activity Manager events, logcat, early, storage, and completion evidence;
10. exit without stock cleanup if dispatch validation or target proof is absent.

The normal no-key path remains byte-for-byte outside recovery, but V58 still requires a
fresh complete stock gate before one disconnected Volume Down test.

## Next physical sequence after V58 is approved

1. Restore and confirm official stock as the external control.
2. Flash only the final complete V58 ZIP through the established full-package Download
   Only workflow.
3. Cold-boot V58 with no held key and complete the full stock gate.
4. Power off fully.
5. Cold-boot once while continuously holding Volume Down from power application.
6. Do not connect USB during the Rockbox test.
7. If Rockbox remains visible, check responsiveness and stability for at least 30
   seconds.
8. Power off and return the SD for `Y2_V58_DEBUG` collection before another V58 boot.
