# Y2 V97 Integrated Fixes: Build and Physical-Test Record

**Recorded:** 2026-08-07 AEST  
**Branch:** `development/mac-cross-platform`  
**Status:** offline gates passed; separate guarded-flash approval required

## Scope decision

Power-button hold/lock with full-wheel unlock (active-register item 12), Wi-Fi
(item 15), and the public update-safe installer (item 17) are deferred to
future development. Every non-deferred active item has started in V97 as a
candidate repair, retained-feature requalification, physical probe, or
release-safety task.

V97 does not claim physical acceptance. The Y2 was not accessed while this
candidate was built and validated.

## Candidate changes

- Boot presentation: the two normal static MTK logo slots are black, while
  charging/error logo slots remain unchanged. Android replays the existing
  39-frame SPYCE animation at 20 fps over Rockbox, Boot Settings, and Stock
  handoff until the destination window is ready.
- Stock USB first insertion: Stock directly requests Android's
  `UsbStorageActivity` and returns before any Rockbox USB state or route shield
  can claim the event.
- Now Playing: short Back or Menu goes directly to the Rockbox root; long Back
  deliberately returns to the previous browser context and long Menu retains
  the WPS context menu.
- Volume long-press: a new setting, off by default, preserves short-press
  volume and emits exactly one previous/next action for a held volume key.
- FM: the Rockbox root entry now probes known FM components/packages through
  Java/JNI instead of depending on one hard-coded component.
- Guarded launcher: post-success bookkeeping uses `flash_status`, fixing the
  V96 zsh read-only-variable failure.
- Retained for V97 qualification: time/date save and persistence, wheel-haptic
  intensity, Bluetooth Settings/A2DP, PictureFlow, themes, Rockbox-route Stock
  overlay suppression, centre wake behavior, complete USB lifecycle, and
  volume-only Boot Settings.
- Power lock/full-wheel unlock is deferred and is not part of V97 physical
  acceptance. Prior evidence shows the Android app does not receive the real
  power-key event.

The boot-logo change makes the normal logo slots visually black. It is not
evidence that the LCD backlight is electrically off before the Android
animation begins; that distinction must be checked physically.

## Locked artifacts

```text
APK
build-intermediates/rockbox-android-y2-v97-integrated-fixes/rockbox-y2-v97-integrated-fixes.apk
SHA-256: C3075ABC3DD1706CC507860E4DD8B75B0D47BC75A17108AA5ACB1452DCDC14A5

system.img
build-intermediates/y2-rockbox-system-prototype-v97-integrated-fixes/system.img
SHA-256: F9E374E029F9C226628152EC8F67AB1C25162D3FA2F328D72C7D32525BBF915E

logo.bin
build-intermediates/y2-v97-integrated-fixes-branding/logo.bin
SHA-256: 59F0B0B7C85EF2C1FC40AF58501CCD6195611F579EA1349A4E39316F29018E0E

full package
build-intermediates/y2-v97-integrated-fixes-innioasis-full.zip
size: 362,336,606 bytes
SHA-256: 76519EF0042369589481B8A031AD45A843A54F6C0CBF7BAEC0A54755EDD6E50B
changed from accepted V88: logo.bin, system.img
```

The full package contains all 12 scatter-selected partitions and therefore is
not a public update-safe package. Items 12, 15, and 17 are deferred. The ordinary
InnioasisUpdater remains forbidden.

## Offline validation

- V97 binary/source gate: `14/14` passed.
- Deterministic full-package gate: `13/13` passed.
- Exact package-to-writer binding: `9/9` passed.
- Execution wrapper and launcher: `10/10` passed.
- Exact retained writer source SHA-256:
  `7AB27A426F8755090CE5AC2A024ECB2CD0198F855A52B54F95646C2550CB2486`.
- Exact V97 package-member manifest SHA-256:
  `CF10791C3D1B4384C990B31DF894948EAAFAE4CFF60C329E4C84053486815816`.

Execution artifacts:

```text
../y2-rbox-toolchains/run_y2_v97_guarded_flash.py
SHA-256: C35A0E08F7936158F75BABC9C96A41DBEC854A063A3C224CB01E2C363C78B1B8

../y2-rbox-toolchains/Launch Y2 V97 Guarded Flash.command
SHA-256: C1F7E245A9C075691DC37589346AA380586DEA05C4D31CBE6CBAB905F96D8221
```

The guarded path still requires the exact Y2 CID and eMMC geometry, the exact
12-entry write order with PRELOADER last, complete extracted-image rehash, no
whole-USER erase, and zero auxiliary resets after proving the original list is
exactly `PROTECT_F`, `PROTECT_S`, `SECCFG`, and `EXPDB`.

## Physical-test sequence

Run this sequence one step at a time. Do not advance after a failure; capture
the symptom and evidence first.

1. With the Y2 disconnected and powered off, start the exact V97 launcher and
   confirm only that its offline preflight reaches the first arm prompt.
2. After separate approval, complete the guarded flash and require the exact
   12-partition completion result before disconnecting.
3. Cold-boot no-button Rockbox and inspect the complete boot presentation:
   animation first, normal brightness, smooth continuation, no static/dim
   logo, no black gap/menu artifact, then direct Rockbox UI.
4. Cold-boot Volume Up Stock and repeat the same presentation gate into Stock.
5. Cold-boot Volume Down Boot Settings; require `Save & Restart`, then prove
   mappings, non-lockout safety, automatic reboot, and saved-route behavior.
6. Qualify first-insertion USB and the complete enable/eject/disable/unplug
   lifecycle in Stock, then Rockbox, without unwanted Stock overlays.
7. Test time/date save, live advance, sleep, complete power-off, Rockbox boot,
   and Stock boot persistence.
8. Test wheel haptics at `0 ms` and separated non-zero values, immediate
   preview, and restart persistence.
9. Qualify playback/controls, centre wake latency and select-through, direct
   Now Playing root/context mappings, and optional held-volume skip with the
   option both off and on.
10. Qualify Bluetooth pairing/A2DP/reconnect/wired fallback, PictureFlow,
    current-build themes, and FM tuning/audio/return.
11. Complete guarded Stock rollback/recovery and cross-platform release
    evidence. Power lock/wheel unlock, Wi-Fi, and the public installer remain
    out of scope.

## Current boundary

V97 was installed on 2026-08-10 through the exact guarded launcher. The writer
reported `STEP:DONE`, `PROGRESS:100`, and successful completion. Partition-table
readback passed, protected auxiliary resets remained suppressed, and PRELOADER
was skipped because boot1 already matched.

The first no-button boot reached a stable Rockbox root UI, but physical-test
step 3 failed. The exact visible sequence was:

1. screen lit black for several seconds;
2. SPYCE began spinning immediately when it appeared;
3. the animation dimmed;
4. a brief black screen appeared;
5. a static SPYCE logo appeared;
6. the Rockbox title screen appeared; and
7. Rockbox reached the root UI.

This is not the accepted continuous animation-to-UI presentation. Physical
testing is paused at this failed gate pending a focused presentation repair or
an explicit decision to gather unrelated V97 evidence despite the failure.
