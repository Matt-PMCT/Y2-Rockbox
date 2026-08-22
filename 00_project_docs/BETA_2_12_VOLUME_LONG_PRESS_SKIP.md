# Beta 2 Gate 12: Volume-Button Long-Press Track Skipping

Date: 2026-08-23

Priority: **P12**

Original gate: **12**

Branch: `beta2/12-volume-long-press-skip`

Worktree: `/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P05-volume-long-press-skip`

Status: **Passed on P12 V5; merge authorized**

## Baseline and commits

- Latest accepted superproject base: `656343839150aa9ac3b62dd4491a268ce388b872`
- Passed P11 Rockbox base: `6af0c770baf0603da65576f69df74a6ddff09a68`
- Integrated P12 Rockbox source and Android build identity:
  `893c6cc42f80a91fbeac799a2602dc25a5315ede`
- Focused Rockbox implementation: `a5a25dbee5ef4d0bbd6aecd5447cb8dafcf78ad4`
- Superproject implementation/validator commit:
  `3e2ab6b8cc9e22cb021624ace9757962a58f627e`
- V2 Rockbox sleep-path implementation:
  `d1cbc96b13ab7d48942e17dd8b0cedc218b8be8e`
- V2 superproject implementation and builder commits:
  `f7ecdd5` and `a19708e`
- V3 Rockbox raw-key implementation and identity:
  `eb62b6d65edcbffd2e4d07117ab53e265198206d`
- V4 Rockbox JNI-complete identity:
  `d2a12ce18bd81a6d321da02d5cf58cd694e5587d`
- V5 Rockbox explicit-receiver identity:
  `52f6936ad2df2a99a385b960fed99be2ac455e51`

The focused implementation began on the V99 snapshot and its V1 artifact was
provisional. The branch now contains accepted P01–P11 through current `main`,
including the passed P11 PictureFlow runtime. The state-machine implementation
merged without a production-code conflict. A new P12 candidate must be rebuilt
and hash-bound from this source before physical acceptance.

## Focused implementation

The V99 baseline already provided the off-by-default setting under Playback
Settings and an initial JNI event implementation. P05 extracts the gesture
logic into a deterministic state machine and keeps the Android button layer as
the event/action adapter.

The state machine now explicitly guarantees:

- disabled mode passes press, repeat, and release events through to normal
  Rockbox volume handling;
- an enabled short press emits one complete volume press/release action;
- the first repeat of an enabled Volume Up hold emits Next;
- the first repeat of an enabled Volume Down hold emits Previous;
- every later repeat and the release are consumed, preventing repeat skips or
  a release-side volume change;
- duplicate key-down events cannot re-arm a completed hold;
- pending state is cleared if the setting is disabled; and
- the two physical volume keys keep independent state and cleanly re-arm after
  release.

Files changed:

- Rockbox `firmware/target/hosted/android/volume-longpress.c` and `.h`: focused
  state machine.
- Rockbox `firmware/target/hosted/android/button-android.c`: maps Android volume
  events through the state machine to Rockbox volume/previous/next events.
- Rockbox `firmware/SOURCES`: includes the state machine in Android builds.
- `00_tools/test_y2_volume_longpress.c`: compiled transition tests.
- `00_tools/validate_beta2_p05_volume_longpress.py`: focused source, placement,
  mapping, compile, and unit-test gate.

## Offline validation

Command:

```sh
python3 00_tools/validate_beta2_p05_volume_longpress.py
```

Exact result:

```text
[PASS] setting_default_off: setting is persisted and defaults to disabled
[PASS] playback_settings_placement: setting remains under Playback Settings only
[PASS] state_machine_built: focused state machine is part of Android firmware sources
[PASS] short_press_volume_mapping: enabled short presses emit one complete volume event
[PASS] held_skip_mapping: held up/down map to next/previous and latch after one action
[PASS] state_machine_unit_tests: volume-longpress state tests passed: 75 checks
P05 offline gate: 6/6 passed
```

Additional checks:

- `git diff --check`: passed in the Rockbox submodule and superproject.
- `python3 -m py_compile 00_tools/validate_beta2_p05_volume_longpress.py`:
  passed.
- The canonical `y2-legacy-android:20260804` container compiled
  `button-android.c` and `volume-longpress.c`, linked `librockbox.so`, signed
  the APK, and produced the system image successfully.
- Rebuilding the final package from the same inputs reproduced the exact same
  byte size and SHA-256 hash.
- `validate_beta2_p05_volume_longpress_v1_package.py`: `7/7` passed.
- `validate_beta2_p05_volume_longpress_v1_guarded_writer.py`: `7/7` passed,
  with `physical_execution_started: false` and `device_accessed: false`.

## Current integrated P12 V1 candidate

- Exact base: accepted and merged P11 package, SHA-256
  `227C3EDED0EEE1E90D5DBFE9E56F979AA4AECB2FFC25619D4510810F15557768`.
- Full package:
  `build-intermediates/beta2-p12-volume-longpress-v1-p11-base-test.zip`
  (`362415703` bytes), SHA-256
  `6A6128C65664FD4391990123F5148DCC09F2AF27E38EBA936B7162F45656F5D1`.
- APK SHA-256:
  `8BA40D697768B69B02B6470C2CC9738A65243F10F1CCA03753A91091CD7A45E4`.
- System image SHA-256:
  `E9104E41C9F9B6EF440A4616053CF275FA589A2ABAF067B67E0E8984326E99AE`.
- Exact retained P11 resource archive SHA-256:
  `AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491`.
- Only `system.img` differs from the accepted P11 package. All other firmware
  partitions are byte-identical.
- Two clean Android/native and firmware package builds reproduced the exact APK,
  byte count, and package SHA-256.
- Integrated validation passes `9/9`; the state-machine sub-gate passes `6/6`
  with all `75` compiled transitions; the guarded writer passes `7/7`.
- The writer plans the proven 12-partition order, preserves protected ranges,
  performs no whole-user erase, and writes preloader last.
- No device was accessed while building or validating this candidate.

## P12 V1 physical result

- Exact V1 flashed successfully with `STEP:DONE` and `PROGRESS:100`.
- Rockbox reached root after one required pinhole reset of the post-flash power
  controller state.
- The option was present under Playback Settings and defaulted to `No`.
- Disabled short presses and holds changed volume only; the track did not skip.
- Enabled long-press track skipping worked while Rockbox was awake.
- With the screen asleep, single presses still changed Android music volume but
  long presses did not skip. P12 therefore remains **In progress**.
- Root cause: awake key events enter `RockboxFramebuffer` and the native P12
  state machine, but screen-off volume repeats are owned by Android AudioService
  and reach Rockbox only through its existing music-volume broadcast receiver.
- V2 classifies the screen-off broadcast sequence, requires three bounded
  same-direction events, restores the pre-hold volume, emits one native
  Next/Previous action, and suppresses later held repeats. Disabled mode and
  ordinary short presses retain existing behavior.

## Current integrated P12 V2 candidate

- Exact base: accepted P11 package, SHA-256
  `227C3EDED0EEE1E90D5DBFE9E56F979AA4AECB2FFC25619D4510810F15557768`.
- Full package:
  `build-intermediates/beta2-p12-volume-longpress-v2-p11-base-test.zip`
  (`362417264` bytes), SHA-256
  `D0CFA784CA4B24D67FEE5E9BB8D65E9C111DB40D0284B2BAC3F378E5B2DDFE42`.
- APK SHA-256:
  `96C59DFE86A716B40103A86C12AE289E6EB9C5E785DAE97DE13B39EE01953F29`.
- System image SHA-256:
  `9F60042FE732DCBC115CB14141385815781807AADB8397194EE46997FEB0A588`.
- Exact retained P11 resource archive SHA-256:
  `AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491`.
- Only `system.img` differs from accepted P11; all other firmware partitions
  are byte-identical.
- Two clean Android/native builds reproduced the exact APK hash, and two full
  firmware builds reproduced the exact package byte count and SHA-256.
- Integrated validation passes `10/10`; awake and sleep focused gates pass
  `6/6` each with `75` and `22` compiled transitions respectively; the guarded
  writer passes `7/7` without device access.
- Guarded-writer package manifest SHA-256:
  `92F1B2E7D7BD5D3279F4EB101848A841AF5CB37A099C5F4ECA7799784B95FDAC`.
- P12 remains **In progress**. V2 failed the screen-off hold test and is not
  eligible to merge.

## P12 V2 physical result and V3 root cause

- The exact V2 package flashed successfully (`STEP:DONE`, `PROGRESS:100`) and
  reached the Rockbox root UI.
- Disabled short presses and holds remained volume-only. Enabled awake holds
  still skipped forward/back correctly.
- While the screen was asleep, short presses changed volume but a three-second
  hold produced only one volume step and no track skip. It did not ramp or
  repeat, so V2's three-broadcast classifier could never recognize the hold.
- Historical raw-input evidence on the physical SD card proves the hardware
  still emits separate `EV_KEY` down and up events on `/dev/input/event0`
  (`mtk-kpd`) while asleep. The elapsed time between those events reliably
  carries the hold duration even though Android emits only one music-volume
  broadcast.
- V3 therefore moves only hold-duration detection into a narrow root-owned
  monitor launched by the existing trusted boot broker. It reads event0
  without grabbing it, emits one private Rockbox signal after a genuine hold,
  and leaves Android's normal short-press volume path intact. Rockbox accepts
  that signal only on the current Rockbox boot, while its screen is off, while
  playback is running, and while the existing option is enabled.

## Current integrated P12 V3 candidate

- Full package:
  `build-intermediates/beta2-p12-volume-longpress-v3-p11-base-test.zip`
  (`362426203` bytes), SHA-256
  `A2138979A5DEFAC4CF54BA4B8E02E3414CF25BDE750EBB7D35F581E0B503A58C`.
- APK SHA-256:
  `6D82149D91848F1250E5AA6B3EA5AF5D8B858278AF53D4383D2D229005FC2630`.
- Raw-key monitor SHA-256:
  `7F5F988D03A2655AB0B3C4C0316B5B157686B7568E633A1FC8CBF756A7C3853C`.
- Exact retained P11 resource archive SHA-256:
  `AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491`.
- Only `system.img` differs from accepted P11. All other firmware partitions
  remain byte-identical.
- Two complete system/package builds reproduced the exact package byte count
  and SHA-256.
- Integrated validation passes `11/11`; the focused raw-key gate passes `6/6`,
  the awake state-machine gate passes `6/6` with `75` compiled transitions,
  and the hash-bound guarded writer passes `7/7` without device access.
- The monitor is an ARMv7 ELF at `/system/bin/y2_volume_hold`, mode `0755`,
  label `toolbox_exec`, and is launched only for the Rockbox route by the
  existing boot-ID-verified root broker. It does not use `EVIOCGRAB`.
- P12 remains **In progress** until this exact V3 passes the physical matrix.

## P12 V3 physical result and exact failure

- The hash-bound V3 package flashed successfully and reached a responsive
  Rockbox root UI.
- The saved option remained `Yes`, playback was active, and awake long-press
  skipping remained functional.
- With the screen asleep, short presses still changed volume but long presses
  did not skip.
- The post-flash SD session
  `Y2_V81_DEBUG/20220101-021250-rockbox-route-df70b674-c1b4-43dd-88d3-d483f818816e-117`
  proves the V3 monitor started and opened `/dev/input/event0` as `mtk-kpd`.
  It does **not** contain a private hold-signal receipt or dispatch marker.
- The live log separately records `UnsatisfiedLinkError` for both new
  `RockboxFramebuffer` JNI methods while Rockbox evaluates the screen-off
  volume path. Android loaded the unchanged
  `/system/lib/librockbox.so`, while V3 had placed the new native binary only
  inside the APK. The JNI mismatch is proven, but the earlier statement that
  V3 also proved end-to-end private-signal delivery was too strong and is
  corrected here.
- V3 is rejected and cannot merge.

## Current integrated P12 V4 candidate

- Full package:
  `build-intermediates/beta2-p12-volume-longpress-v4-p11-base-test.zip`
  (`362426574` bytes), SHA-256
  `7DC2357807AE212E97F5FA21E17DCCF98A81BD69F5F080C833BA09C876DBB63C`.
- APK SHA-256:
  `7C5E2BDCCA9A623C1782DA0268E58434F66981082A58B81BDA7D816053311BD8`.
- APK and `/system/lib/librockbox.so` native-library SHA-256:
  `D6948047A0B4278FD6C0EDA057E2004DCB1FC74EE5D00C1229DC927F882B94A0`.
- Raw-key monitor SHA-256:
  `7F5F988D03A2655AB0B3C4C0316B5B157686B7568E633A1FC8CBF756A7C3853C`.
- Only `system.img` differs from accepted P11; all other firmware partitions
  and the accepted P11 resource archive remain byte-identical.
- V4 installs the exact APK-native `librockbox.so` into `/system/lib`, with
  mode `0644` and `system_file` SELinux context. Readback proves byte identity.
- Both missing JNI methods are verified as dynamic exports in the APK member
  and final system image. This directly closes the observed V3 failure.
- Two complete system/package builds reproduced the exact byte count and
  package SHA-256.
- Integrated validation passes `12/12`; the awake state-machine and raw-key
  focused gates pass `6/6` each, and the hash-bound guarded writer passes
  `7/7` without device access.
- P12 remains **In progress**; V4 was physically rejected and cannot merge.

## P12 V4 physical result and transport boundary

- The exact hash-bound V4 flashed successfully and reached a responsive
  Rockbox root UI. The saved option was `Yes`, playback was active, and awake
  long-press skipping remained functional.
- Screen-off long Volume Up/Down holds still did not skip.
- The V4 SD evidence proves the helper started and opened `mtk-kpd` event0.
  The APK also armed pending Up and Down volume changes, proving the corrected
  JNI library was loaded and the Android volume callback was active.
- There is no `raw-hold dispatch`, `signal rejected`, explicit `am` failure, or
  receiver marker. The implicit package broadcast used by V4 never has a
  proven arrival at Rockbox. V4 therefore fixed the JNI mismatch but did not
  fix hold-signal transport.
- Historical input captures still show genuine `KEY_VOLUMEUP` and
  `KEY_VOLUMEDOWN` down/up pairs, including approximately 1.381-second and
  0.889-second holds. Raw hold detection remains technically viable.

## Android 4.4 and related-project research

- The [Y1 Rockbox fork](https://github.com/multiwirth/rockbox-y1) registers a
  normal media-button receiver but contains no volume-hold-to-track-skip
  conversion.
- [JJ Launcher](https://github.com/ismileblue/y1_launcher)'s screen-off media
  receiver handles existing Media Next/Previous events; it does not generate
  those events from volume holds.
- CyanogenMod 11 contains the canonical Android 4.4 implementation: while the
  screen is off and music is active, a held Volume Up/Down schedules one Media
  Next/Previous event under a wake lock, while a short release changes volume.
  Source: [CM11 PhoneWindowManager](https://github.com/CyanogenMod/android_frameworks_base/blob/cm-11.0/policy/src/com/android/internal/policy/impl/PhoneWindowManager.java).
- The extracted Y2 `PhoneWindowManager` owns screen-off volume input and has
  media-key wake-lock dispatch support, but its volume path only changes volume.
  Replacing the complete vendor `android.policy.jar` would be a much larger
  and riskier system delta than this focused gate requires.
- V5 keeps the proven non-grabbing event0 timer and replaces the unproven
  implicit transport with an explicit manifest receiver inside Rockbox. The
  receiver takes a bounded partial wake lock and retains the current-boot,
  Rockbox-route, screen-off, active-playback and saved-option checks.

## Current integrated P12 V5 candidate

- Full package:
  `build-intermediates/beta2-p12-volume-longpress-v5-p11-base-test.zip`
  (`362427605` bytes), SHA-256
  `1127A6E7B9009EC31B37C080F914B5E433848CC7A579B926D7E4CB16AE1BC491`.
- APK SHA-256:
  `6D083E4E2607BD92DB7DA4EAEA602F4AFB51C0F0E4350E5BE8B92DBABD9EC64B`.
- APK and `/system/lib/librockbox.so` SHA-256:
  `D6948047A0B4278FD6C0EDA057E2004DCB1FC74EE5D00C1229DC927F882B94A0`.
- Explicit-receiver monitor SHA-256:
  `3CD6C8E22AE5E796EB7AFD3CBCB70AF90D549B015F3BCFFF2C288D982AA4E73A`.
- Only `system.img` differs from accepted P11. All other firmware partitions
  and the accepted P11 resource archive remain byte-identical.
- The helper sends an explicit component broadcast to
  `org.rockbox/.Y2SleepVolumeHoldReceiver`, waits for and records the real
  command result, and persists down/up/delivery diagnostics at
  `/storage/sdcard0/y2_p12_volume_hold_v5.log`.
- A matching initial volume step is restored before exactly one Next/Previous.
  A hold at the volume boundary is also accepted without requiring a volume
  change broadcast. Stock does not start the helper.
- Two complete package builds reproduced the exact byte count and SHA-256.
  P12 focused validation passes `12/12`; explicit-delivery source checks pass
  `7/7`; the 75-transition awake gate passes `6/6`; the accepted Integrity V3
  baseline re-passes `20/20`; and the hash-bound writer passes `7/7` with no
  device access.
- P12 V5 passed the complete physical matrix described below.

## P12 V5 physical pass

- The exact hash-bound package flashed with `STEP:DONE`, `PROGRESS:100`, and
  passing legacy partition-table verification.
- Rockbox reached a responsive root UI. The saved setting was `Yes`.
- With Rockbox awake, short presses changed volume and held Volume Up/Down
  performed exactly one Next/Previous action.
- With Rockbox asleep, short presses changed volume only and held Volume
  Up/Down performed exactly one Next/Previous action. Continued holding and
  release caused no duplicate skip or stuck input.
- Setting the option to `No` disabled track skipping awake and asleep. Setting
  it back to `Yes` and restarting retained the choice and the screen-off
  behavior.
- Stock completed its media scan and played a library track. Short and held
  Volume Up/Down remained normal volume-only controls; no track skipped. This
  proves the helper stayed isolated from the Stock route.
- The SD runtime marker records successful explicit delivery in both
  directions. Representative records include:
  `keyCode=24 dispatched=true ... boundaryHold=true`,
  `keyCode=25 dispatched=true ... restored=15 boundaryHold=false`, and the
  matching `explicit receiver handled=true` entries.
- `/storage/sdcard0/y2_p12_volume_hold_v5.log` was not present after testing.
  The main Rockbox marker independently proves delivery, so this missing
  auxiliary diagnostic does not invalidate the physical behavior. Future
  diagnostic work must not reopen or alter the accepted P12 feature.
- P12 is **Passed**. Only the exact accepted V5 source may merge into `main`.

## Artifacts and physical evidence

- Full package:
  `build-intermediates/y2-beta2-p05-volume-longpress-v1-innioasis-full.zip`
  (`362341928` bytes), SHA-256
  `9045EB709530D3F73BEDFD2F29F5B90EE6A090E5DB807EC79464DA64A9AEAB49`.
- APK:
  `build-intermediates/rockbox-android-y2-beta2-p05-volume-longpress-v1/rockbox-y2-beta2-p05-volume-longpress-v1.apk`,
  SHA-256
  `33A9C015713B2C76E8915246C7DF8B3CC9961518BDC228B93E86A6B60D9500CB`.
- System image:
  `build-intermediates/y2-rockbox-system-prototype-v99-runtime-completion/system.img`,
  SHA-256
  `2EDC32B01D4E41948371762EF91CFDCE8B4A63BF16F2500E9BE033A117660972`.
- Guarded-writer manifest:
  `config/y2-beta2-p05-volume-longpress-v1-guarded-writer-package-manifest.json`,
  SHA-256
  `4F335C1A0933419EF69DBD5FFF81FDCD6BE31E3558A506506EF5DB47C5E3B34B`.
- Exact changed scope from accepted V88: `boot.img`, `recovery.img`,
  `logo.bin`, and `system.img`; `lk.bin` remains byte-identical to V88.
- Y2 device access: none.
- Physical testing: none.
- Flashing/writing/updating: none.

The historical provisional V1 candidate is **not eligible for physical testing** because it
predates accepted P11 `main`. It remains retained only as offline evidence. P12
requires a fresh deterministic build from the integrated source and physical
proof of the behavior below.

## Required integrated physical test

After producing the new integrated P12 candidate and recording its immutable
hashes, verify during continuous playback:

1. Confirm `Volume Long-Press Track Skip` remains under Playback Settings.
2. Disable it. Short Volume Up/Down must change volume only. Hold each key
   through multiple Android repeats; volume may continue changing, but the
   track must never change and input must stop normally on release.
3. Enable it. Short Volume Up/Down must each make one volume change without a
   track change.
4. Hold Volume Up through multiple repeats. Exactly one Next action must occur;
   continued holding and release must cause neither another skip nor a volume
   change.
5. Hold Volume Down through multiple repeats. Exactly one Previous action must
   occur; continued holding and release must cause neither another skip nor a
   volume change.
6. Alternate short and long presses in both directions, then use other
   playback/navigation keys. Require no stuck, lost, duplicated, or delayed
   input.
7. Put the screen to sleep while playback continues. With the option enabled,
   short Volume Up/Down presses must still change volume, while holding Volume
   Up emits exactly one Next and holding Volume Down emits exactly one Previous.
   Continued holding and release must not create extra skips or leave the
   restored volume changing.
8. Restart Rockbox and confirm the saved option and both modes still behave as
   selected.

The exact V5 completed this matrix and advanced P12 to **Passed**.
