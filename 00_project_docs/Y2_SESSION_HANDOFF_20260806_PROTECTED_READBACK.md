# Y2 Protected-Range Readback Resolution and Restart Handoff

**Recorded:** 2026-08-06 14:59 AEST (Australia/Sydney)  
**Branch:** `development/mac-cross-platform`  
**Status:** Gate 0 closed; V96 physically installed; V97 integrated candidate and guarded path pass offline gates

This is the current restart source of truth. It supersedes the Gate 0 damage
assumption and immediate recovery instruction in
`Y2_SESSION_HANDOFF_20260805_V95_PHYSICAL_SITREP.md`. All V95 runtime,
release, worktree-preservation, and one-step operator instructions in that
handoff still apply unless explicitly changed here.

## 1. Safe physical state

- The Y2 is powered off and unplugged.
- No InnioasisUpdater, MTKClient, recovery, or diagnostic process is running.
- V96 remains installed. Its guarded physical flash and targeted route,
  playback, USB, sleep/wake, and power testing are recorded in section 12.
- No device write, erase, format, flash, or reset occurred during the V97
  build and offline-validation work.
- The microSD was copied and safely ejected from macOS, then reinserted into
  the powered-off Y2.

## 2. Why the original recovery did not run

The proven Gate B recovery correctly failed closed twice:

1. The first attempt rejected the stock-era `ANDROID_HEAD` sentinel because
   the installed and previously booted V95 ext4 filesystem has different live
   metadata. It stopped before reading or writing a protected range.
2. A V95-aware sentinel repair passed 16 immutable ext4 identity checks and
   all structural sentinels, then rejected `PROTECT_F` because its live hash
   was neither the old backup hash nor the all-zero hash. It stopped before
   any write.

The V95-aware recovery retains the exact three-range allowlist and one
`writeflash` call. It adds no erase, format, updater-worker, or other write
path. Its current SHA-256 is:

```text
E34DA1B88D1EDA4979F7AC162023AA0EF910EC4C8E0DF9B1B8ADEA3F7E3D690A
```

Do not run it against the current device state. Its rejection was correct.

## 3. Complete read-only diagnostic

A separate tool with zero write/erase/format/reset calls captured all three
live ranges and the structural sentinels:

```text
../y2-rbox-toolchains/read_y2_current_protected_ranges.py
SHA-256: AF937ADEAA515A5360F44808628F899D06387AB3CB95A5B0AA4C62F9331C70A9
```

Private evidence:

```text
local-inputs/device-recovery/20260806-145410-protected-range-diagnostic/
diagnostic-report.json
SHA-256: 3FC28D9B177A9198B071F415BA80E0DFCAABA024868467F7333D61C10EA1F077
status: complete-read-only
```

Do not publish this directory. It contains device-unique protected data.

## 4. Readback findings

None of the three ranges is zero. The current data is the prior valid content
plus small, coherent runtime evolution:

```text
PROTECT_F
current SHA-256: B8AA1A5C00A7C2642644324EC41BAEB7AFE99C7781AF732D55C075FBA29745C0
different from pinned backup: 4,679 of 10,485,760 bytes
changed 4-KiB blocks: 17
ext4 files/blocks: 14/576 files, 1,077/2,304 blocks (same as backup)

PROTECT_S
current SHA-256: 0C108C5CCA4BA2458A1211733E121EF3CA2D200B25CB05035B24F3F96F938BB9
different from pinned backup: 352 of 10,485,760 bytes
changed 4-KiB blocks: 11
ext4 files/blocks: 13/576 files, 1,076/2,304 blocks (same as backup)

EXPDB
current SHA-256: C6E94F75924724F57F1A4CA0F38E249EAA7624DB2BC40612314837823FCC8610
different from pinned backup: 6,738 of 10,485,760 bytes
changed 4-KiB blocks: 2
```

Both protected ext4 filesystems retain their exact magic, feature flags,
filesystem UUID, volume identity, mount identity, file count, block count, and
the same pre-existing read-only check profile as the pinned backup. The small
`PROTECT_F`/`PROTECT_S` changes are confined to filesystem metadata and limited
live data. The `EXPDB` change is confined to two adjacent log blocks.

Exact unchanged sentinels:

```text
MBR              4BE9C92BE18BA4169D4B050E18811C6650EAB27A487F1C67F4A49EFA01CD32A1
EBR1             0ECA0F26847FFD17426FFD7C9E976A7E28017CF6BC454D6478C68D3B2C52A64E
BEFORE_PROTECT_F DE2F256064A0AF797747C2B97505DC0B9F3DF0DE4F489EAC731C23AE9CA9CC31
SECCFG           FA43239BCEE7B97CA62F007CC68487560A39E19F74F3DDE7486DB3F98DF8E471
EBR2             699E1E33054E944E7B1776A539CD41551F4A066ABC51535CCFC3D50B44C4FFC7
```

The Android head matches all pinned V95 immutable ext4 identity fields.

## 5. Decision

Gate 0 is closed by readback, with **no restore write**:

- the feared all-zero state is not present;
- both protected filesystems are structurally intact and have evolved
  coherently since the backup;
- `EXPDB` contains a narrow live-log update;
- every surrounding structural sentinel is exact; and
- overwriting these ranges with the older backup would discard newer valid
  device data.

The V94/V95 logs still prove the unsafe cleanup path was scheduled, so Gate 1
remains mandatory: no future full firmware or stock write may use the ordinary
updater path. The current readback changes the physical damage conclusion, not
the writer-safety conclusion.

## 6. Resume point

Continue strictly one physical step at a time and use `[Y/N]` approval prompts.
Gate 0, the controlled V95 baseline boot, Save & Restart diagnosis, and the
focused V96 source, binary, package, and offline writer-binding gates are
complete. The execution wrapper/launcher also passes its 10/10 offline gate.
Keep the Y2 off. The immediate separately approved action is to start that
launcher and stop at its waiting prompt with the Y2 still disconnected. Gate 1
writer safety still takes precedence over any future firmware flash. No
firmware flash or device connection is authorized.

## 7. Post-readback V95 baseline boot

The controlled no-button boot physically passed:

- saved no-button route reached Rockbox;
- the root UI was clean and stable;
- marker identity is `95-native-geometry-repair`;
- native core reports `build=95 versionCode=95`;
- display, native framebuffer, bitmap, and destination are all `480x360`;
- the healthy 20-second milestone was reached; and
- the device completed a normal power-off.

Private evidence:

```text
local-inputs/device-recovery/20260806-v95-post-protected-readback-baseline-boot/

y2_rockbox_v95_native_geometry_repair_marker.txt
SHA-256: 7F4AFD7E54E9AE417F6405A0E1AB9D4DEB4F110E9ECC50473358E368200DDDB8

y2_rockbox_v95_native_geometry_repair_snapshot.txt
SHA-256: 7C4E7BA22B93354E0E54D38C3BFD1B0682C0F46598552AAB4FCDF3BA40C08395
```

Both files were copied byte-for-byte from `/Volumes/SD_CARD` and hash-verified
before safe macOS ejection. The private evidence and the protected-range
diagnostic must not be published.

## 8. V95 Save & Restart diagnosis and V96 source repair

The preserved V95 evidence proves request `134508` entered the provider call
at approximately `134.5 s` uptime, but the call did not return until
`243.8 s`. Android rejected every root provider probe as occurring before the
system was ready during that interval. This explains the disabled button and
missing progress: the app was blocked for roughly 109 seconds before its
20-second response deadline even began.

After the provider became available, the root broker received the request,
exactly reread and verified the saved map, acknowledged `ok`, and issued
`reboot` at `249.56 s`. The next boot used the saved map. Persistence and the
root reboot path are therefore retained; readiness UX was the defect.

V96 source now keeps Save disabled as `Finishing startup...` until a real
provider health check publishes the exact current boot ID through
`y2.boot_save.ready`. Provider failure, stale boot ID, or property readback
failure cannot enable Save. V94's early Boot Settings launch remains intact.

Focused source and binary validation passes 10/10. Artifact identities are:

```text
broker:     AB757062D1C79F00A3E5B8ABA33CE09ED954971E508BDD9A24D62C46CA736A17
APK:        1864BC54F679E2E85381BF7D027D1BA22DF854690A6A4518ABEC310626DB9FFB
system.img: 64988D9A18713D06E639DF6A68674F0827CBD82E4B242E9455A6BD87C82D5FF4
```

The APK is exactly `org.rockbox` version code `96`, version name `1.0-v96`,
with compiled readiness tokens and native `480x360` geometry. The system image
contains the exact APK, `libmisc.so`, `librockbox.so`, and broker; all five
filesystem checks pass and its Android sparse form has no FILL chunks.

Detailed record:
`Y2_V96_SAVE_READINESS_SOURCE_AND_TEST.md`.

The V96 APK, system image, and full package were built entirely offline. No
device operation occurred. Future physical writes remain blocked on the
guarded single-process writer.

## 9. V96 full-package offline gate

The deterministic full package reproduced identically across two consecutive
locked-container builds:

```text
build-intermediates/y2-v96-save-readiness-innioasis-full.zip
size: 362,343,223 bytes
SHA-256: 15F818151760486F0FD80D551806334063BEF733370B28A74C39E472897CAD6B
validation: 12/12 passed
```

It contains exactly 15 unique CRC-valid members. The stock scatter selects all
12 expected partitions. Relative to the physically accepted V88 base, only
`system.img` differs, and that member exactly matches the validated V96 system
image. All non-system firmware images remain V88-exact.

The embedded manifest and read-me label this archive offline-only and not
authorized for device use. They explicitly forbid the ordinary
InnioasisUpdater and require the guarded single-process writer plus separate
approval. No updater or writer was launched, the Y2 was not connected, and no
device action occurred.

## 10. V96 guarded-writer offline binding

The V96 package is bound to the exact proven Gate C writer source without an
execution branch or launcher:

```text
build-intermediates/y2-v96-guarded-writer/offline-preflight.json
validation: 10/10 passed
binding SHA-256: 35CD3B93E016EA57AD8D5668A7B7DCCFEC84238F237EEC90C4FC6F3417494176
manifest SHA-256: 94040AB34AD2ED189901A3C4E76ACC6624B95E493D654A0398D5ECA19D14713E
source writer SHA-256: 7AB27A426F8755090CE5AC2A024ECB2CD0198F855A52B54F95646C2550CB2486
execution enabled: false
device accessed: false
```

Two signed-app preflights were identical. The simulated positive path kept the
exact 12-entry Download Only order, PRELOADER last, no whole-USER erase, exact
Y2 CID/geometry, full extracted-payload rehash, direct in-process MTK core,
and zero guarded auxiliary resets after proving the original reset list was
exactly `PROTECT_F`, `PROTECT_S`, `SECCFG`, and `EXPDB`.

Wrong package hash/path, unarmed strategy, wrong order, wrong CID, changed
reset set, and extracted-payload tampering all failed closed. `--execute` is
rejected. No writer/updater process ran and no MediaTek USB device was present.

## 11. V96 execution wrapper and launcher

The execution-capable wrapper and launcher pass 10/10 offline checks:

```text
../y2-rbox-toolchains/run_y2_v96_guarded_flash.py
SHA-256: F79DF24647894627D17FB20432ACDE4EB7A4BB124CA1691F1734F0A48BD9D09F

../y2-rbox-toolchains/Launch Y2 V96 Guarded Flash.command
SHA-256: 06FDF62C5118443DA2FBBAC304B00DE2FC22BD19B3AE076388CE747468842677

build-intermediates/y2-v96-execution-wrapper/offline-preflight.json
validation: 10/10 passed
physical execution started: false
device accessed: false
```

The wrapper orders exact approval token, full plan validation, then the one
proven in-process writer call. Its missing-token, wrong-token, offline-token,
and drifted-plan paths all reject before delegation. The accepted-path test
used a counter-only mock in place of the real writer.

The launcher pins both the wrapper and V96 package, refuses an existing writer
or updater and any pre-attached MediaTek device, runs offline preflight first,
and requires two confirmations. A real launcher invocation was supplied `N`;
it stopped before its execution command. No physical writer started, no USB
device was present, and the Y2 was not accessed.

## 12. 2026-08-07 V96 guarded flash and physical result

The previously documented offline boundary has now been crossed with explicit
operator approval. The exact guarded launcher accepted its two confirmations,
the powered-off Y2 connected through the expected MediaTek path, and the writer
completed all 12 planned partitions in order:

```text
STEP:DONE
PROGRESS:100
Flash complete! Disconnect USB and reboot the device.
```

The partition table readback passed before the final PRELOADER position. The
preloader image already matched boot1, so that final write was safely skipped.
No whole-USER erase or auxiliary protected-range reset was performed. The
launcher itself then hit a zsh `read-only variable: status` bookkeeping error
after the writer had already reported success; this did not affect the device
write, but the launcher variable must be renamed before reuse.

Targeted physical results:

- normal boot reached the root Rockbox UI;
- Volume Down reached Boot Settings;
- the button showed `Save & Restart`, proving current-boot broker readiness;
- marker evidence published readiness at `27301 ms` uptime;
- request `264656` was submitted at `264674 ms` and confirmed at `266393 ms`,
  approximately 1.7 seconds later instead of the V95 roughly 109-second block;
- Save rebooted automatically and the following no-button boot reached the
  saved Rockbox route;
- Volume Up reached the rooted Stock UI after the first-flash language setup;
- a later no-button cold boot again reached Rockbox.

USB regression result:

- the first powered-on Stock cable insertion produced root ADB and
  `sys.usb.state=mass_storage,adb`, but did not open the USB-storage screen and
  left the mass-storage LUN unshared;
- unplug/reconnect did open the screen;
- enabling storage mounted both `/Volumes/NO NAME` (5.9 GB internal FAT32) and
  `/Volumes/SD_CARD` (127.9 GB FAT32) read/write on macOS;
- both volumes were safely ejected; disabling storage triggered media scanning;
  unplugging returned cleanly to the Stock UI.

Boot presentation remains rejected. V96 visibly shows a static SPYCE logo
before animation and a dim logo after animation. The tested Volume-Up Stock
boot also briefly showed a black screen with upper-menu artifacts. The next
build must power the display directly into a smooth normal-brightness animation
and hand straight to the selected Stock or Rockbox UI with none of those
intermediate frames.

## 13. 2026-08-07 V97 integrated offline candidate

Power-button hold/lock with full-wheel unlock (active-register item 12), Wi-Fi
(item 15), and the public update-safe installer (item 17) are explicitly
deferred. All non-deferred active items have started as V97 candidate repairs,
retained-feature requalification, physical probes, or release-safety work.

V97 candidate repairs include:

- black normal MTK logo slots plus a 39-frame 20-fps Android animation
  continuation until Rockbox, Boot Settings, or Stock is visible;
- direct Stock first-connect `UsbStorageActivity` request before any Rockbox
  USB state;
- short Back/Menu from Now Playing to the root, with long-press access to the
  prior browser/context behavior;
- optional, off-by-default held-volume track skip with short volume retained;
- FM component/package probing through Java/JNI; and
- a V97 launcher using `flash_status` instead of zsh's read-only `status`.

The time/date, wheel-haptic, Bluetooth/A2DP, PictureFlow, theme, route-overlay,
USB lifecycle, centre-wake, and volume-only Boot Settings paths are retained
for V97 physical qualification. Power lock/full-wheel unlock is deferred and
is not part of V97 acceptance; the known Android app path does not receive the
power key.

Final offline artifact identities:

```text
APK:        C3075ABC3DD1706CC507860E4DD8B75B0D47BC75A17108AA5ACB1452DCDC14A5
system.img: F9E374E029F9C226628152EC8F67AB1C25162D3FA2F328D72C7D32525BBF915E
logo.bin:   59F0B0B7C85EF2C1FC40AF58501CCD6195611F579EA1349A4E39316F29018E0E
package:    76519EF0042369589481B8A031AD45A843A54F6C0CBF7BAEC0A54755EDD6E50B
size:       362,336,606 bytes
```

The deterministic package differs from accepted V88 only in `logo.bin` and
`system.img`. Validation passed `14/14` for source/binaries and `13/13` for the
full package.

The exact V97 guarded binding passed `9/9`; its execution wrapper and launcher
passed `10/10`:

```text
../y2-rbox-toolchains/run_y2_v97_guarded_flash.py
SHA-256: C35A0E08F7936158F75BABC9C96A41DBEC854A063A3C224CB01E2C363C78B1B8

../y2-rbox-toolchains/Launch Y2 V97 Guarded Flash.command
SHA-256: C1F7E245A9C075691DC37589346AA380586DEA05C4D31CBE6CBAB905F96D8221
```

No updater or launcher was opened, no writer ran, and no Y2 was accessed
during V97 work. The ordinary InnioasisUpdater remains forbidden. The next
physical action requires separate explicit approval and must begin with the
Y2 disconnected while the exact V97 launcher runs offline preflight to its
first arm prompt.

Detailed record:
`Y2_V97_INTEGRATED_FIXES_BUILD_AND_TEST.md`.

## 14. 2026-08-10 V97 physical flash and first boot

The exact guarded V97 launcher completed successfully with `STEP:DONE`,
`PROGRESS:100`, and `Flash complete!`. The exact Y2 CID/geometry passed, all 12
planned entries completed in order, partition-table readback passed, protected
auxiliary resets remained suppressed, and PRELOADER was skipped because boot1
already matched.

The no-button boot reached a stable Rockbox root UI, but the boot-presentation
gate failed. The operator observed: lit black screen for several seconds;
spinning SPYCE animation; animation dimming; brief black screen; static SPYCE
logo; Rockbox title screen; then Rockbox root UI.

Do not mark the V97 boot repair accepted. The physical sequence is paused at
this gate pending a focused presentation repair or explicit authorization to
continue unrelated V97 qualification despite the known visual failure.

## 15. 2026-08-10 V98 focused boot-presentation candidate

V97's first physical boot isolated the remaining visual sequence: an initial
lit-black interval, animation dimming, a black gap, a static SPYCE frame, and
an intermediate Rockbox title before the root menu. Offline tracing assigned
those frames to four exact owners:

- LK enabled the panel backlight while the two normal `logo.bin` slots were
  intentionally black;
- the Android route overlay was attached before its 39 frames had finished
  decoding;
- the boot overlay hid on the first native framebuffer update rather than a
  real root-menu readiness signal; and
- Android Rockbox still ran native `show_logo_boot()`.

V98 makes the smallest focused repair across those owners. It NOPs exactly two
four-byte LK backlight-enable calls, starts the Rockbox route before Android
boot completion while retaining the writable-storage guard, predecodes all 39
animation frames before attaching the overlay, holds the overlay until the
root menu's first completed draw, and suppresses native Android Rockbox boot
logos. Boot and recovery keep their exact accepted kernels and differ only in
the route script. The normal MTK logo slots remain the exact V97 black-slot
image; charging and error slots remain preserved.

Final artifact identities:

```text
APK:        ADCE6DC18BFF0B288BE76012D6E5823111971A0D8DE8458C7C68D175DEE761C7
system.img: 27248737C177634C132B02E8ED46045D9A3CABA9459687379C184316F6FF171E
lk.bin:     EEBBC71ABA977756F76A1954732054179C260C19E3B1EC7AB850FA05474DBD00
boot.img:   95EFEE243DAC999D2C223A82F497F039D26368728ECBF4636D53F0D5AE40F566
recovery:   93E33FC21C1C5BC3F306DF8A1247B0C7BAAA9C417F07C74AA99C79102550EB39
logo.bin:   59F0B0B7C85EF2C1FC40AF58501CCD6195611F579EA1349A4E39316F29018E0E
package:    32500A9CAA3F86FBB02B68388F8CD3A20186EF8CDD5D4A0B6ED4B50D5D1C7237
size:       362,338,595 bytes
```

The focused source/package validator passed `9/9`, the exact guarded-writer
binding passed `9/9`, and the execution wrapper/launcher passed `10/10`.
The package is bound to the proven V88 single-process writer and exact member
manifest. Its plan is 12 writes, PRELOADER last, complete payload rehash,
exact CID/geometry, no whole-user erase, and zero protected auxiliary resets.

Execution identities:

```text
config/y2-v98-guarded-writer-package-manifest.json
SHA-256: 01BC0B48C9DB4A2B6B1E288214DE00CFF31BA19B08FC1CCEA261EFCEE7B222A7

00_tools/run_y2_v98_guarded_writer_offline.py
SHA-256: E60725C3CBBAC1A6A2B50A095CB570343AFBE62CF20EC7FA2A12432B9E3F20AA

../y2-rbox-toolchains/run_y2_v98_guarded_flash.py
SHA-256: F2422BFCF8BC1D2D1515D565DAF890D6F442C89E17C3D70E6EF961F6F25F3444

../y2-rbox-toolchains/Launch Y2 V98 Guarded Flash.command
SHA-256: 9DF9A7E4A2BF74906C04DDC4741C33EB367A751D86D5643AD1587529BE5F34A7
```

No updater, real writer, or device access occurred during V98 construction or
validation. At this handoff the Y2 is fully off and disconnected. Continue
one physical step at a time: run the exact launcher through offline preflight
to its first arm prompt before asking the operator to connect the device.

## 16. 2026-08-11 to 2026-08-13 V98 physical flash and first results

The exact guarded V98 launcher completed the full write with `STEP:DONE`,
`PROGRESS:100`, and `Flash complete!`. MBR, EBR1, and EBR2 readback passed;
protected auxiliary resets remained suppressed; and PRELOADER was safely
skipped because boot1 already matched. The launcher then completed cleanly,
physically accepting active-register item 18's zsh bookkeeping repair.

The first no-button boot reached a stable Rockbox root UI, but presentation
item 1 still failed. The operator observed a delayed initial appearance, an
immediately spinning SPYCE logo, a glitch to black, and the animation returning
before Rockbox reached its root. Park item 1 for a later repair while the
remaining higher-priority V98 functions are qualified.

Playback then started successfully from Files. From Now Playing, a single
short press of the Y2's physical Back/Menu button returned directly to the
Rockbox root UI. A long press of that same button returned to the prior Files
album list while playback continued. This physically accepts item 11: short
press reaches root and deliberate long press retains prior-browser access.
The Y2 has one physical Back/Menu button, not distinct Back and Menu buttons,
so a second long-Menu context-menu path is not a separate hardware gate.

A single short power-button press then put the display fully to sleep while
the track continued without interruption. This passes item 10's sleep and
playback-continuity portion. A short Centre press woke directly back to Now
Playing in just under one second, with no visible navigation or select-through.
Item 10 therefore passes functionally on V98; improving the already responsive
wake below this latency remains optional later polish rather than a blocker.

During playback, short Volume Up and Volume Down presses changed volume only
and did not skip tracks. This physically passes item 13's normal short-press
and option-off baseline. The setting-enabled long-hold previous/next behavior
remains to be qualified.

The optional `Volume Long-Press Track Skip` setting was not visible in the
installed Settings menu, so the enabled half of item 13 could not proceed.
Move this setting into Playback Settings in the next build.

FM Radio incorrectly opened Android Bluetooth Settings. The V98 SD marker has
no `FMRadio:` or `ExternalAppsManager:` line for that attempt, so the visible
selection did not reach the dedicated FM JNI/Java bridge. Offline source
tracing also exposed an unsafe fallback inside that bridge: after candidate FM
activities fail to resolve, `launchFMRadio()` treats the broad
`com.innioasis.y1` package launch intent as an FM result. The next build must
repair the visible menu dispatch/index path, remove the broad fallback, and
accept only a verified FM activity. Item 16 fails on V98.

Selecting Bluetooth Settings produced a screen glitch and no usable settings
page. The V98 SD marker proves `android.settings.BLUETOOTH_SETTINGS` resolved
to and started
`com.android.settings/com.android.settings.Settings$BluetoothSettingsActivity`.
Rockbox paused and stopped, but resumed about 3.3 seconds later. Item 7 fails at
external-activity ownership/handoff rather than intent resolution; the next
build must keep Rockbox suspended until the user deliberately returns.

Wheel vibration intensity failed the exact true-off gate. The operator opened
the duration list, selected `0 ms`, and was returned to Settings, but the next
wheel scrolling still produced haptic vibration. The SD marker records
`setting_index=0`, `base_ms=0`, and `total_ms=0`, with no later Rockbox haptic
request after the next scroll. This isolates the remaining buzz to a second or
system input-feedback source outside Rockbox's instrumented vibrator call. The
next build must suppress that source when off, cancel pending vibration, and
persist the choice before separated non-zero levels are requalified.

Menu cleanup requested for the next build: remove the duplicate visible
`Restart Rockbox` entry and retain restart only in the intended root System
page. Place `Volume Long-Press Track Skip` under Playback Settings.

The Time & Date page opened normally and exposed editable fields. Its baseline
was stale at `10:45:42` on `3 January 2022`. This proves only that the editor is
reachable; item 5 still requires a successful save, visible clock advance,
sleep persistence, complete-power-off persistence, and agreement across
Rockbox and Stock boots.

The operator then entered `13 August 2026` at approximately `11:57` and tried
to save. Rockbox displayed `Time/date not saved, check debug log`, returned to
the Time & Date editor, and restored the stale default value. The SD marker
shows the native bridge and Java service received `20260813.115736`, calculated
the requested epoch, and then reported `permission=denied` for
`android.permission.SET_TIME`. Item 5 therefore fails at Android
privilege/clock-write ownership; live advance and persistence tests remain
blocked until that is repaired.

The boot presentation remained visibly broken on the later restart used for
database initialization. This is a mandatory pre-build reminder for the next
physical candidate: do not reuse the V98 boot path unchanged. Repair the slow
or unreliable initial power-on response, delayed first visible frame,
black/glitched interruption, animation restart, and final direct handoff to
Rockbox or Stock before packaging the next test image.

The operator then specified the complete replacement sequence. Power-on must
immediately provide one haptic acknowledgement and begin the normal-brightness
animation, with no apparently-dead delay. For a normal no-button boot, the
animation continues during startup; a second haptic announces Rockbox readiness,
then the animation hands directly to the Rockbox title and root UI. For a
held-volume boot, the first haptic and immediate animation are identical; the
second haptic tells the operator to release Power and the volume button, then
the animation hands directly to Stock for Volume Up or Boot Settings for Volume
Down. Every route rejects static/dim logos, black gaps, animation restarts, and
intermediate artifacts.

A later cold Volume-Up physical test confirmed the initial-feedback defect on
the Stock route. The device appeared completely lifeless for about ten seconds
while Power and Volume Up were held: no backlight, animation, or haptic. It
eventually reached Stock's language-selection screen, and selecting a language
reached a stable Stock root UI, so Volume-Up routing passes but power/button
acknowledgement fails. The immediate first haptic and animation are mandatory
usability behavior, not optional presentation polish.

Cold Volume-Down testing completed the route evidence: the device showed no
visible or tactile sign of life for roughly sixteen seconds while Power and
Volume Down were held, then Boot Settings appeared cleanly. Fixed Volume-Down
routing therefore passes, while the operator confirms the apparently-dead
startup interval affects every power-on route.

The displayed V98 Boot Settings page is deliberately limited to Normal Boot.
It shows `Rockbox` selected, `Y2 Stock` unselected, and one `Save & restart`
button. Volume Up and Volume Down are not editable choices on this page and
remain fixed route/safety behavior.

The choice control moved cleanly to `Y2 Stock`. Pressing `Save & restart`
paused for about four seconds, blacked the display, and started the reboot. A
no-button restart then reached the Stock root UI, proving the Normal Boot save
was persisted and consumed. Storage-changed popups appeared over Stock after
the restart; capture their exact text and sequence under the outstanding media
overlay work.

The exact post-restart Stock popup stack was then identified. `Media Scan` is
foreground and says Menu can be pressed to let the scan continue in the
background. Behind it, `Storage has changed. Would you like to rescan?` offers
`Yes` and `No`. These are Stock media-management surfaces. Any item 4 repair
must suppress their unwanted appearance only over Rockbox while retaining
normal Stock scanning and required Android media services.

Theme testing then found all seven expected files: `iClassic`, `iClassic-MOD`,
`MacClassic`, `MacClassic-Dark`, `OneBitMono`, `PodOne`, and `SNAZZ3`.
`MacClassic-Dark` applied successfully, remained active after navigating back,
survived `System > Restart Rockbox`, and survived a full shutdown followed by
a cold no-button boot into the Rockbox root UI. Files still contained the
existing music folders and tracks after that boot. Theme installation,
restart/cold-boot persistence, and preservation of existing music and
configuration therefore pass V98.

Rockbox-route USB testing then passed first insertion and controlled disable.
Connecting the powered-on Y2 displayed the USB Storage screen immediately on
the first cable insertion. `Turn on USB storage` exposed internal `NO NAME`
(5.9 GB, File-CD Gadget) and external `SD_CARD` (127.9 GB) to macOS. Both were
safely unmounted while the cable stayed connected. Selecting `Turn off USB
storage` then showed the intended black `Rockbox, rebuilding storage...` screen
for several seconds and returned cleanly to the Rockbox root UI.

The subsequent cable-unplug gate failed. Although storage was already disabled
and Rockbox was back at its root, unplugging the USB cable displayed
`Unfortunately, Y1 has stopped`. Rockbox stayed rendered and usable behind the
dialog; dismissing it with `OK` returned to the unchanged Rockbox root. This is
a stock `com.innioasis.y1` process crash on USB disconnect, not a Rockbox UI
crash. Item 3 remains open until the stock crash is diagnosed and suppressed
without disabling required storage/media behavior.

The disconnect failure is not universal. Reconnecting immediately opened the
USB Storage screen on the first insertion again. Without enabling mass storage,
unplugging directly from that screen returned to the Rockbox root in about one
second and produced no crash dialog. The fault is therefore specific to the
completed enable -> host unmount -> device disable/rebuild -> unplug sequence.

The Stock-route first-insertion check failed independently. From the stable
Stock root reached by cold Volume-Up boot, connecting USB powered/charged the
device but did not display the USB Storage screen or change the UI. Rockbox's
first-connect pass must not be generalized to Stock; Stock currently fails at
USB cable detection or storage-activity launch before storage can be enabled.
After unplugging, waiting five seconds, and reconnecting, Stock displayed USB
Storage on the second insertion. This isolates a first-connect initialization
or detection race rather than absence of USB mass-storage support.

The second-insertion Stock export then worked: macOS mounted internal `NO NAME`
(5.9 GB) and external `SD_CARD` (127.9 GB). After safe host unmount, one press
of `Turn off USB storage` changed the button back to `Turn on USB storage` and
left the Stock USB Storage page in the foreground, which is the expected Stock
disable state. Unexpected audible selection beeps also began during this Stock
session when scrolling or pressing UI buttons; retain this as a separate input
feedback/state observation. The annoying beeps continued during Stock
navigation through the later power-off operation rather than being a single
USB-page sound.
Unplugging then returned cleanly to the Stock root with no crash dialog. Stock's
complete lifecycle passes once its USB page has launched on the second
insertion; its remaining USB defect is the missed first insertion.

PictureFlow visual evidence was then captured in `/Users/bryce/Downloads/`:
`IMG_3056.JPG` (SHA-256
`4DDB75AD094B3B304AC6F4EFB4089EC4F76316B0199F31A6040985266874D66B`)
and `IMG_3057.MOV` (19.43 seconds, SHA-256
`4C1205417FF988A8EF695F017E731F8477EA3919DB9831E5C86DDCADEAB63423`).
Frame extraction at 0.25-second intervals shows a narrow random-color strip
persisting as a real carousel slide from the beginning to the end of the clip.
At approximately 4.21 seconds it is centered and labelled `AVICII (01)`; as
the operator scrolls, it moves to either side and retains PictureFlow's floor
reflection. It never turns into the next album's valid cover. This rules out a
brief loading transition or an ugly embedded cover.

The bad pixels are from either the album-specific PFRAW for `AVICII (01)` or
the shared missing/unreadable-art `emptyslide.pfraw`; only a device cache
readback can distinguish those two files. The source
`pictureflow_emptyslide.bmp` is a healthy square grey tile with a white question
mark and is present in V98's Rockbox resource archive. The implementation
explains how either persistent cache path can be admitted:

- `CACHE_VERSION` remains `4`, so a persistent placeholder from an earlier
  build/geometry is accepted without regeneration;
- `read_pfraw()` trusts header width/height, does not compare expected file
  size, and ignores header/pixel short reads; and
- `create_empty_slide()` ignores the return from decoding/scaling the source
  BMP, then can save whatever data remains in its work buffer.

Required next-build repair: invalidate/bump the Y2 PictureFlow cache; validate
PFRAW dimensions, overflow-safe payload size, exact file size and full reads;
check placeholder decoding; write regenerated cache files atomically; and use
a deterministic clean in-memory `?` fallback on any failure. Do not alter or
delete the user's music or original cover files.

The operator further clarified that otherwise-valid covers disappear during
carousel scrolling, the same glitched placeholder appears, and the real cover
returns after scrolling back and allowing that album to load. This is a second
defect, distinct from malformed PFRAW validation. PictureFlow's persistent
PFRAW cache does not mean every cover remains in RAM. Its runtime buflib cache
evicts slides, and `surface()` explicitly substitutes `empty_slide_hid` on any
RAM cache miss while a low-priority background thread reloads the PFRAW. Rapid
scrolling at native 480x360 can outrun that loader and expose the placeholder.

Required runtime-cache repair: pin the center plus all visible neighbors;
synchronously ensure the destination center is resident before committing a
scroll step; prefetch ahead in the current direction; discard/coalesce stale
load wakeups; keep the last valid texture during a transient miss; and show a
clean `?` only for artwork conclusively missing or invalid. This can be fixed
in the Y2 PictureFlow fork without retaining the whole library in RAM.

Items 12 (power hold/lock and full-wheel unlock), 15 (Wi-Fi), and 17 (public
update-safe installer) remain deferred and outside this physical test run.
