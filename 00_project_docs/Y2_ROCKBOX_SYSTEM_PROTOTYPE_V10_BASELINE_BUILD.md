# Y2 Rockbox System Prototype V10 Baseline Build

Date: 2026-07-13

## Result

V10 baseline Rockbox package is built and ready for the next physical flash test.

This is the first Rockbox-bearing Y2 firmware package. It preserves stock `MyLauncher.apk`, injects Rockbox as a system app at `/app/Rockbox.apk`, and uses a Rockbox-owned boot receiver/service to auto-launch Rockbox after boot using the V8/V9-proven delayed app-launch path.

## Package

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v10-baseline.zip
```

SHA-256:

```text
9DE1A35EBAF67673BC6FF34CA603B77936DF945D87B15262B9706DFF9F7C6B0B
```

## Rockbox Artifacts

```text
12_build_outputs/rockbox-android-y2-v10/rockbox-y2-v10-baseline.apk
12_build_outputs/rockbox-android-y2-v10/rockbox-y2-v10-baseline.zip
```

Hashes:

```text
0FD101D8C35C6F198E6039B13CB6AF95D8C6BEFB70F54B82BAE9991C1C6DB162  rockbox-y2-v10-baseline.apk
8A8EC4E8FA489CA4FE7099CB89C4F400A61C749C8BECDC0DFEA3B74017CEAC97  rockbox-y2-v10-baseline.zip
```

The APK dumped back out of `system.img` matched the built APK:

```text
0FD101D8C35C6F198E6039B13CB6AF95D8C6BEFB70F54B82BAE9991C1C6DB162
```

## Validation

Validation report:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V10_BASELINE_VALIDATION.md
```

Validation result:

```text
Valid Y2 package shape: true
Y2 SP Flash config matches expected full-restore plan: true
Changed files vs official: system.img
Changed critical files vs official: none
```

V10 `system.img`:

```text
AEFC80FAAF1AAA0B4DFF666BDC634892DDA53F34F21485BA6C7CB9A9BE6EAF25
```

Sparse compatibility:

```text
has_fill_chunks: false
```

Dumped stock launcher remained unchanged:

```text
AD39091E24CB0542FFEBF0D2E922860B3A51EA13B5A2F95233FED159F62CB1BD  MyLauncher.apk
```

## V10 Rockbox Changes

- Added `Y2BootReceiver` for `BOOT_COMPLETED`.
- Added `Y2BootLaunchService` to start `RockboxActivity` after a 60-second boot delay.
- Added `RECEIVE_BOOT_COMPLETED` permission.
- Built Android target 201 as `800x480`, producing Android landscape orientation.
- Manifest dump confirmed `screenOrientation=0`, which is Android landscape.
- Kept only normal `MAIN` plus `LAUNCHER`; no HOME category was found in the manifest dump.
- No `ACCESS_SUPERUSER` permission was found in the manifest dump.
- No Java `Shell.SU` command patterns were found in the Rockbox Java source after the safe-build edits.

## Confirmed Y2 Key Direction

V10 is built against the V9-confirmed key map:

```text
4  BACK
19 DPAD_UP/wheel-up
20 DPAD_DOWN/wheel-down
21 DPAD_LEFT/previous
22 DPAD_RIGHT/next
24 VOLUME_UP
25 VOLUME_DOWN
66 ENTER/center
85 MEDIA_PLAY_PAUSE
```

WPS playback was patched so Y2 `DPAD_LEFT` and `DPAD_RIGHT` map to previous/next track actions in the Rockbox playback screen.

## Physical Test Expectations

Expected boot behavior:

```text
Stock UI boots normally.
Rockbox auto-launches after roughly 60 seconds.
Rockbox appears in landscape orientation.
Rockbox extracts/uses its `.rockbox` resources on shared storage if needed.
```

Minimum pass criteria:

- Stock UI reaches its normal file scan/language flow before Rockbox launches.
- Rockbox UI appears and is not sideways.
- Wheel up/down navigates lists or changes WPS volume according to Rockbox context.
- Previous/next buttons skip tracks in WPS.
- Center selects/opens.
- Back exits/cancels/browses as expected.
- Volume up/down changes volume.
- Play/pause toggles playback.
- Internal storage and microSD music paths are visible enough to begin playback testing.

Do not proceed to future lock/wake/dual-launch feature behavior until this baseline flash proves Rockbox starts, renders, receives keys, browses storage, and plays audio on the Y2.
