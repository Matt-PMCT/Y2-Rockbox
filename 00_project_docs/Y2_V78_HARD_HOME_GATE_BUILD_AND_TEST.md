# Y2 V78 Hard HOME Gate — Findings, Build, and Physical Test

Date: 2026-07-24

## Outcome

V78 is built and reproducible. It passes 22/22 focused offline checks plus the
generic Y2 package validator. A second independent APK, system image, and complete
firmware build reproduced byte-for-byte.

Artifact:
`12_build_outputs/y2-v78-hard-home-gate/y2-v78-hard-home-gate.zip`

Size: 365,496,008 bytes

SHA-256:
`55E87D33369FD19C8CDA356B2274D9354D1CA317035BC97F554445BADA81DD98`

Physical validation is still required. Offline tests prove the package structure,
compiled policy, route scripts, image integrity, and deterministic output; they
cannot substitute for the Y2's real Android task and power behavior.

## V77 evidence finding

The V77 SD set was copied before eject to:

`E:\Y2-RockBox-evidence\v77-physical-home-gate-failure-20260724`

The copy contains 258 debug files totalling 70,853,650 bytes plus eight root V77
files. Every copied file matched its source SHA-256 before the exact SD reader
accepted a no-veto eject.

V77's failure is explicit:

- The no-button route initially launched
  `org.rockbox/.Y2FirmwareHomeActivity`, then Rockbox.
- The later no-button attempt returned `Status: ok` from `am start`, but its actual
  returned Activity was `com.innioasis.y2/...MainActivity`.
- The Volume Down session resolved correctly to `settings`, but Stock MainActivity
  remained foreground for the complete three-minute outcome capture.
- V77's Rockbox manifest did not declare a HOME intent filter. Stock
  SplashActivity remained Android's actual HOME.
- V77 accepted `Starting:` or `Status: ok` as dispatch success without verifying
  the returned Activity. This allowed a false success while Stock owned the screen.

This is the same ownership pattern visible across the older V57–V69 evidence:
Rockbox could take foreground temporarily, but Stock remained Android's fallback HOME
and could reclaim on boot completion, sleep/wake, storage, or task loss.

## V78 architecture

V78 replaces the foreground handoff with four gates:

1. `Y2FirmwareHomeActivity` is a real `MAIN` + `HOME` + `DEFAULT` system HOME
   router. It pins itself as the preferred HOME without presenting a chooser.
2. On Rockbox and Boot Settings routes, root disables both Stock
   `SplashActivity` and `MainActivity`, disables Stock boot/storage receivers, and
   force-stops the Stock package before dispatch.
3. Root dispatch succeeds only if `am start -W` reports the router or the exact
   selected target. V77's `Status: ok` + Stock MainActivity result is rejected and
   repaired.
4. Every physical route registers an active root watchdog. If Stock ever becomes
   foreground on a non-Stock route, the watchdog disables it, force-stops it, and
   reasserts the authenticated HOME router.

The Stock-selected route restores all Stock components and launches Stock through
the same router. A later HOME recovery therefore returns to the current boot's
authenticated route instead of exposing the other UI.

Boot branding, LK, haptics, kernels, playback native libraries, OneBitMono, and the
root USB broker are unchanged from V77.

## Offline tests

The focused validator passed 22/22:

- ZIP CRC, member set, and SHA-256
- exact partition delta: boot, recovery, and system only
- V77-exact logo, LK, haptic/branding path, and kernels
- sparse system image integrity
- HOME router and preferred-app permission in the compiled binary manifest
- V78 DEX route-recovery markers
- Stock activity disable and force-stop policy in boot and recovery
- strict returned-Activity dispatch validation
- active watchdog registration in normal, factory/settings, and recovery routes
- shell syntax for every embedded route, guard, USB, and diagnostic script
- all nine prior-route → selected-route transitions
- replay and rejection of V77's false-success output
- unchanged playback native libraries and complete OneBitMono resources
- exact APK staged inside `system.img`
- byte-identical V77 boot animation
- generic Y2 firmware validator

Reproduced hashes:

- APK:
  `3972824F5D779BDDCAAED62AD0C35E2DD48908B45CDCD69DB669634D65CA5DD1`
- system image:
  `72F8F8799A270CD676E529A4ED967B3FA40C2AE73896BFB0DB9EF230B1533CD2`
- complete firmware:
  `55E87D33369FD19C8CDA356B2274D9354D1CA317035BC97F554445BADA81DD98`

## V78 physical gate

Flash the complete ZIP with SP Flash Tool **Download Only**. Never use Format All.

Test in this order:

1. No button: Rockbox, no chooser, no visible Stock.
2. Sleep for five minutes, then power wake and centre wake. Both must return to
   Rockbox; centre must not select the highlighted item.
3. Volume Up: Stock must launch cleanly and remain foreground.
4. Volume Down: Boot Settings must launch cleanly and remain foreground.
5. Repeat all three cold-boot routes once.
6. Only if all six boots pass, test Rockbox USB export:
   - both Windows drives appear;
   - safely eject both;
   - Turn off USB storage returns cleanly to Rockbox;
   - repeat and test cable unplug return.
7. Reconfirm OneBitMono and three-second power.
8. Power off before returning the SD card.

Reject the build for any HOME chooser, Stock frame on a non-Stock route, wrong
Volume Down target, or later Stock reclaim. If rejected, preserve the V78 SD logs;
the active guard records a `stock-foreground-violation` and repair count.
