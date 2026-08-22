# Y2 Integrity Baseline V3 — Build and Focused Test

Date: 2026-08-21 (Australia/Sydney)

Status: **Physically passed; accepted development baseline on `main`**

## Purpose

Integrity V3 is a light repair candidate over the physically strong Integrity
V2 baseline. It does not reopen every merged P01–P09 branch. It addresses only
the two regressions exposed by the V2 combined test:

- saved-Stock plus physical Volume Up could submit Rockbox correctly but leave
  the Android wrapper black because it authenticated against a stale persisted
  `stock` property; and
- after a Rockbox USB-storage cycle, Android Stock key sounds could become
  audible even though Rockbox framebuffer sound remained disabled.

Fastboot and simultaneous-volume input are explicitly outside Beta V2 scope.
They are not features, safety claims, or physical test steps.

## V2 evidence and diagnosis

The failed route session recorded all of the following together:

- `physical_route=settings` and `route_map_key=volume_up`;
- effective target `rockbox` from the saved route map;
- stale persisted physical property `y2.firmware.route=stock`; and
- successful root submission without the real Rockbox activity becoming the
  foreground target.

The root route script had reconstructed the right mapped target, but the app
still required its early cached physical route to agree. Integrity V3 binds the
mapped launch to the current Linux boot ID and a root-published effective route,
then records route success only after the actual target is foreground.

USB diagnostics showed `implicitSound=false`, excluding Rockbox framebuffer
key sound. V3 extends the existing crash-safe Stock/Rockbox feedback journal to
save, suppress, and restore Android `SOUND_EFFECTS_ENABLED` alongside the
existing haptic setting.

## Firmware delta

The exact Integrity V2 package is the base:

```text
98c09f61598c1e4d39009d28f0b3cfee7fec80ce6928a4a84af1e59774a9504f
```

V3 changes only:

- `boot.img` and `recovery.img`: identical current-boot/effective-route proof,
  target-foreground success gate, and build identity;
- `system.img`: a Java/manifest-only Rockbox APK update.

Every other partition is byte-identical to Integrity V2. The accepted USB
guard, native libraries, Rockbox resources, clock writer, route broker, centre
wake keylayouts, LK, scatter, and preservation-safe writer contract remain
unchanged.

## Reproducible build result

Two isolated clean builds reproduced both APK and package byte-for-byte:

```text
APK:
build-intermediates/rockbox-android-y2-integrity-v3/rockbox-y2-integrity-v3.apk
SHA-256: 7d566e1a13f33f0586f6f621b0ae6df15ff35fdff6561e184cef7333bb684237

Package:
build-intermediates/beta2-integrity-v3-test.zip
Bytes: 362404707
SHA-256: 0e800fdbc28231dbf3dea3b64580cd3799b03ce290396eb7b8098d21f3e9f35c
```

The focused package validator passes `20/20`. Its report is stored at:

```text
Progress logs/integrity-v3-offline-validation/validation.json
```

## Focused physical gate

Status: **Passed on the exact package above.** The original execution order is
retained below as the test record.

After the guarded flash:

1. Cold boot without a volume button. Require Rockbox root. Because this
   development flash writes `USRDATA`, an immediate settings reset is expected;
   set the clock and wheel value in V3, then prove they persist on its later
   cold boot.
2. Cold boot with Volume Down, select `Y2 Stock`, then `Save & restart`.
   Require Stock with no upper-right artifact.
3. Power off. Hold Volume Up, press Power, and keep Volume Up held through the
   route cue. Require Rockbox root with no artifact, black stranding, or
   sleep-timeout failure.
4. In Rockbox, enable USB storage and require both Mac volumes. Safely eject
   both, disable USB storage, and require Rockbox to return cleanly.
5. Move the wheel and press navigation keys. Require only the configured
   Rockbox wheel feedback and no Stock key tones after USB.
6. Play a known track and power-cycle once into the saved normal route. Require
   playback and route smoke checks to pass. Power off, then return the microSD
   to the Mac for diagnostics.

Stop at the first failure and preserve the complete debug directory. Do not
test simultaneous-volume input or fastboot.

## Physical acceptance

The guarded flash completed all 12 intended targets against the exact package
SHA-256 above. The matching PRELOADER was skipped, MBR/EBR1/EBR2 verification
passed, protected auxiliary resets remained suppressed, and the flash log
SHA-256 is
`cde795162afa3a54008eda798cd66652c76f9093b4ae52f6126441f43bc5a07a`.

The focused route, clock, USB, feedback, playback and power sequence passed.
The project owner observed no saved-route upper-right artifact, black stranding
or post-USB Stock key tone. SD evidence proves the saved-Stock Volume-Up route
authenticated against the exact current boot and did not pass until the real
`org.rockbox/.RockboxActivity` was foreground. The newly set date/time survived
the next cold boot, both USB volumes completed their lifecycle, and no V3 rapid
Rockbox failure, blocked relaunch or feedback-isolation failure was found.

The full physical analysis, immutable session digests, superseded-artifact list
and historical P10 PictureFlow integration contract are in
`INTEGRITY_BASELINE_V3_PHYSICAL_PASS_AND_P10_HANDOFF.md`.

Integrity V3 is now the mandatory baseline for current P11 and every later
Beta V2 candidate. PictureFlow V3 has since been rebuilt from this exact
package and is ready for focused physical testing at SHA-256
`6BDEA5A57E7AD5A598ABFFFC562FE56EB6B5F30FC85CE406B64E5ED80940E9AA`.
