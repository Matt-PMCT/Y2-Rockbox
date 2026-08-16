# Y2 V95 Physical SITREP and Restart Handoff

> **Superseded Gate 0 instruction:** The complete 2026-08-06 readback proved
> `PROTECT_F`, `PROTECT_S`, and `EXPDB` contain intact, coherently evolved live
> data rather than zeroed ranges. No recovery write was performed. Resume from
> `Y2_SESSION_HANDOFF_20260806_PROTECTED_READBACK.md`; retain this document for
> the V95 runtime and release status.

**Recorded:** 2026-08-05 16:25 AEST (Australia/Sydney)  
**Branch:** `development/mac-cross-platform`  
**Parent repository HEAD:** `934100da301c854979cd524f3f99d813ce4eaf44`  
**Rockbox submodule HEAD:** `c10ef527d64a1c60081d4c70471174607650505d`  
**Status:** V95 fixes the Mac-built Rockbox framebuffer and passes the tested
Rockbox runtime baseline, but it is **not release-ready**. The next session must
first verify and restore the Y2's protected ranges because the V94 and V95 flash
logs prove that both writes ran the updater's unsafe auxiliary cleanup path.

This document is the restart-safe source of truth for the end of the 2026-08-05
session. It supplements, and for current status supersedes, the older Mac Gate
A/B handoffs and the pre-V94 progress entries. Do not infer current physical
state from an older handoff without reconciling it against this file.

## 1. Immediate resume summary

### Physical state

- The Y2 is fully powered off.
- USB is unplugged.
- The microSD card was safely ejected from macOS and physically removed from
  the Mac. It was not confirmed reinserted into the Y2; treat it as loose.
- `/Volumes/SD_CARD` is not mounted.
- `/Applications/InnioasisUpdater.app` is still running on the Mac at the end
  of this session. Closing it is safe, but do not start another flash from its
  ordinary UI.
- The firmware currently installed on the Y2 is **V95 native geometry repair**.
- The saved no-button route is Rockbox.
- The last observed state before shutdown was a normal V95 Rockbox root UI.

### Mandatory first action next session

**Do not boot the Y2. Do not run another firmware flash.**

Both successful experimental flash logs contain:

```text
Cleaning rebuildable runtime partition(s) before full flash:
protect_f, protect_s, seccfg, expdb
```

This is the exact unsafe InnioasisUpdater path that previously zeroed
`PROTECT_F`, `PROTECT_S`, and `EXPDB` during Gate B. The V94 and V95 flashes were
performed through the ordinary updater path rather than the separately guarded
single-process Gate C writer. Therefore the current device must be treated as
having those three ranges zeroed until a readback proves otherwise. `SECCFG`
must also be verified, although the first incident left it byte-identical.

The first physical gate is:

1. Re-run the proven protected-range recovery offline preflight.
2. With explicit approval, connect the powered-off Y2 in the proven recovery
   mode and run only the three-range recovery.
3. Require complete readback hashes for all three ranges and unchanged
   sentinels.
4. Only then boot V95 again.

The existing recovery is still present and its hashes were reverified at this
handoff:

```text
../y2-rbox-toolchains/restore_y2_protected_ranges.py
SHA-256: F93FFD777561DF63483557F79E0315E2747AEF57AB25017B467D3E6277C44450

../y2-rbox-toolchains/Launch Y2 Protected Range Recovery.command
SHA-256: 7E790FD8B21D2B3302EBC10D3C33E474505B710EB9E0CBDE455018E783A915F4
```

The verified machine output was:

```text
7e790fd8b21d2b3302ebc10d3c33e474505b710eb9e0cbde455018e783a915f4
```

The recovery is fail-closed and writes only:

```text
PROTECT_F  start=0x01480000 length=0x00A00000
PROTECT_S  start=0x01E80000 length=0x00A00000
EXPDB      start=0x05300000 length=0x00A00000
```

It uses the pinned pre-flash capture, accepts only the all-zero or exact target
state, verifies the exact MT6582/eMMC/CID profile, checks surrounding sentinels,
and performs full-range readback after each write. It does not format or erase.

### Required interaction style

The operator wants the physical workflow performed strictly one step at a time:

- Do not reveal the following physical step until the current step has passed.
- Use exactly `[Y/N]` for approval prompts.
- A reply of `y` authorizes only the immediately described action.
- A reply of `n` stops.
- Explain what a phase is proving when asked, but return to one-step operation.
- Do not ask the operator to type `go`.
- Firmware writes, protected-range writes, erases, formats, and resets require
  explicit approval. Read-only inspection is allowed when relevant.

## 2. Project purpose and architecture

The project ports and integrates Rockbox on the Innioasis Y2 while preserving a
usable stock UI route and a recoverable firmware workflow on both Windows and
macOS.

The physical target is an MT6582-family Android 4.4.2 player with eMMC. The
current integration has three boot destinations:

- Rockbox;
- Innioasis/Y2 stock UI; and
- Boot Settings, which edits the mapping between physical boot inputs and those
  destinations.

The accepted mapping used in the current tests is:

```text
No button   -> Rockbox
Volume Up   -> Y2 Stock
Volume Down -> Boot Settings
```

The integration consists of:

- the legacy native Rockbox core and Android Java bridge;
- Android HOME/router, route-shield, save broker, boot-key and storage logic;
- stock boot/recovery/LK integration inherited from the accepted V88 package;
- a 12-entry MT6582 scatter package for InnioasisUpdater/SP Flash Tool; and
- diagnostic markers copied to removable microSD by the boot support scripts.

The complete firmware packages use the physically accepted V88 firmware as the
base. V90 through V95 intentionally change only `system.img`; all other package
members remain the accepted V88 payloads. The macOS updater converts sparse
Android inputs to raw regions as needed, writes the legacy MBR/EBR layout, and
places preloader last.

### Earlier project milestones in brief

The complete history is retained in `00_project_docs/PROGRESS.md` and
`00_project_docs/ROADMAP.md`. The milestones needed to understand the current
branch are:

- Early stock-image and boot-image work established a reproducible MT6582
  package shape and a reliable stock rollback reference.
- V31 made ADB enumerate as a normal shell by adding the missing daemon; V33
  proved root ADB by bypassing the daemon's unconditional privilege drop. That
  access enabled device-specific inspection rather than blind firmware edits.
- V36 and later route builds separated physical boot input from the selected
  effective destination and added Rockbox/Stock/Settings routing.
- The V40-V68 series repeatedly hardened stock isolation, HOME ownership,
  Rockbox launch, USB export/return, sleep/wake, theme persistence and display
  cleanup. Several candidates passed core Rockbox playback while exposing
  transient stock overlays or USB-return defects; those physical failures are
  preserved rather than erased from history.
- The V69-V81 series concentrated on the SPYCE handoff, continuous boot
  animation, earlier Boot Settings launch and a durable saved-route broker.
- V83-V88 simplified and repaired Boot Settings save IPC, vendor-shell command
  compatibility and route readback. V88 became the physically accepted
  integration base used by all current candidates.
- V89 repaired USB display return on top of V88. V90 then began the current
  feature tranche: time/date, seeking, PictureFlow, Bluetooth and richer input
  behavior.

Do not restart from the old Windows implementation or redo these milestones.
The active source lineage is V95, with V88 retained as the immutable integration
and recovery base.

## 3. Why the Mac work was necessary

This was not an attempt to reinvent the public Innioasis updater. The public
updater already transports a correctly shaped firmware package to the Y2. The
work in this session was needed to:

- establish a reproducible Mac-hosted build of the same Rockbox integration
  previously developed under Windows/WSL;
- prove a Mac stock readback and rollback path before flashing new candidates;
- package the existing firmware shape for InnioasisUpdater on macOS;
- diagnose Mac-bundle dependency omissions (`structlog`, then `mtk_api`);
- derive and verify the correct legacy USER address calibration; and
- prevent the updater's hidden auxiliary cleanup from destroying protected
  device data.

The important division of responsibility is:

```text
Rockbox/source work       -> behavior inside V90-V95 system.img
Firmware package builders -> exact accepted 12-partition package shape
InnioasisUpdater          -> transport/write engine
Mac safety wrappers       -> identity, address, partition and cleanup guards
```

The Windows/WSL work already established the correct Y2 Rockbox target geometry
and much of the route/runtime behavior. The Mac build accidentally diverged
from that known geometry; V95 fixes that build regression rather than designing
a new display target.

## 4. Recovery and Mac qualification history

### Gate A: calibrated readback — passed

The corrected Mac read-only run completed all configured captures and proved
the legacy USER mapping:

```text
physical USER bias: 0xB80000
equivalent policy: linear_start_addr - 0x880000
hardware:          MT6582 / LEGACY DA / eMMC
USER size:         0x1D2000000
BOOT1 size:        0x400000
BOOT2 size:        0x400000
eMMC CID:          4e58324d15010046e0f5444d42063522
```

Private evidence:

```text
local-inputs/device-recovery/20260805-085000-mac-calibrated-readback/
manifest SHA-256:
5099DACBF8F023DF1525308E3C89B3B3819D319F37551ACFBE3586A881159292
```

The capture includes the 97,517,568-byte USER head containing the protected
ranges and is the source used by the bounded recovery tool.

### Gate B: official stock restore — passed, with recovered incident

The first stock write completed, but the original qualified UI guard existed
only in the parent process. The updater spawned a fresh writer child, which ran
the unguarded cleanup and zeroed `PROTECT_F`, `PROTECT_S`, and `EXPDB`.
`SECCFG` remained identical.

The Y2 was held from booting, a post-write readback proved the exact damage, and
the dedicated recovery restored only the three affected 10 MiB ranges.

Recovery result:

```text
local-inputs/device-recovery/20260805-105011-protected-range-restore/
restore-report.json
status: complete-full-readback-passed
```

Restored hashes:

```text
PROTECT_F  260372A57BB001DBA9BEDECBDAA8E09E8B92FD2BA0F3367E5C8C4D46F6D748B3
PROTECT_S  5D1541B82E8E2EEE29F7B41F5D111D3A9249142656C958782C35C15306FD5DC4
EXPDB      EA947240E7F003A47B8B1E0439C06F1EB7EA3BAB8782FFB8C03119CA82B5FCC0
SECCFG     FA43239BCEE7B97CA62F007CC68487560A39E19F74F3DDE7486DB3F98DF8E471
```

Official stock then passed language/root UI, controls, microSD, playback, USB
read access, sleep/wake, power-off, and reboot.

Never reuse:

```text
Launch Qualified Y2 Stock Restore.command
```

Its in-process monkey patches do not constrain the spawned writer child.

### Gate C: V88 reinstall transport — write and route boot proved; formal gate incomplete

The separately guarded, direct single-process V88 Gate C writer successfully
flashed the accepted V88 Mac ROM. It verified the exact device and package,
rehash-checked extracted payloads, and suppressed the exact four auxiliary
cleanup targets before writing.

Preserved log:

```text
local-inputs/device-recovery/20260805-v95-physical-pass/flash-logs/
v88-gate-c-flash_jllrtz3v.log
SHA-256: A804CBFB197EA75711887A9C6799FF594802BD7329C8CE1B7C467A09F359FAC2
```

Key log facts:

```text
Gate C guard armed
direct single-process MTK core
exact CID/geometry and PRELOADER/LEGACY/eMMC strategy verified
verified then suppressed PROTECT_F, PROTECT_S, SECCFG and EXPDB resets
12 partition plan
Flash complete
```

The V88-based device reached the SPYCE animation and then remained at the Boot
Settings starting shield. That exposed the readiness defect later repaired in
V94.

The original Gate C definition also required another complete stock restore and
a second stock regression after the V88 reinstall. That repetition was not
performed. Instead the session moved into V94/V95 firmware diagnosis. Therefore:

- the guarded V88 write transport is physically proven;
- the first stock rollback and protected recovery are physically proven;
- **formal Mac recovery Gate C remains open** because the second stock restore
  and second stock regression were not completed.

Do not silently mark Gate C passed. Decide explicitly whether to close it after
protected-range recovery or defer the repetition until the next release
candidate is frozen. Any future stock/full-firmware writer must use a guarded
single-process path; the ordinary updater UI is not acceptable while
`safe_full_flash` schedules those cleanups.

## 5. Firmware lineage from the accepted baseline

### V88 — accepted integration baseline

V88 is the last broadly physically accepted firmware base. It supplies the
stable firmware layout, route system, stock fallback, playback foundation,
themes, USB behavior and recovery reference used by V90-V95. Later candidates
retain all V88 partition payloads except `system.img`.

### V90 — feature expansion, physically rejected for four runtime features

V90 added time/date saving, held seek, PictureFlow menu routing, a Bluetooth
Settings launcher, and an expanded theme test. The physical test found four
feature failures. Evidence was preserved under:

```text
Progress logs/v90-physical-four-feature-failures/
```

### V91 — source fixes but wrong native library packaged into the system

V91 changed native/Java behavior, but Android 4.4 loaded the separate
`/system/lib/librockbox.so`, which still contained the V88 core. The repaired
library was present only inside the APK. V91 was rejected as a packaging error.

### V92/V92R1 — correct system native library; partial physical success

V92 corrected the system library install/readback. V92R1 physically proved
track seeking and Bluetooth pairing/Settings entry, but time saving, actual
A2DP audio routing, and haptic setting propagation still failed.

### V93 — runtime fixes, offline-only before Mac migration

V93 repaired JNI lifetime/thread handling for time and haptics, added A2DP
state/route refresh, retained seek, Centre/Menu, PictureFlow and route behavior,
and passed 21/21 focused offline checks. The Mac recovery migration paused its
full physical feature gate.

V93 artifact reference:

```text
build-intermediates/y2-v93-runtime-fixes-innioasis-full.zip
SHA-256: 8AB054B19B9D2C3B9E4EE0E8A6C291EC7BA6DBF307C2E60B46B34EB2C3F810AF
```

### V94 — Boot Settings readiness repaired; framebuffer regression exposed

The accepted route-shield logic incorrectly held Boot Settings behind
`sys.boot_completed`. V94 changed the shield so only normal Rockbox boot mode
waits for that global completion property. Boot Settings can launch using its
own package/activity/router readiness.

The V94 physical test proved:

- Volume Down can reach the actual Boot Settings menu;
- selecting Stock and saving eventually reached the stock language/root UI;
- the route save request was submitted; and
- the Boot Settings starting-shield deadlock was fixed.

V94 then exposed a Mac build regression: native Rockbox had been configured as
`800x480` while the Android bridge and physical panel were `480x360`. The
resulting root UI was heavily corrupted. The photograph and sessions are
preserved at:

```text
local-inputs/device-recovery/20260805-v94-settings-save-success/
rockbox-framebuffer-corruption.jpg
```

V94 package reference:

```text
build-intermediates/y2-v94-boot-settings-readiness-innioasis-full.zip
SHA-256: 362861288FFD373A01D549C7409DFC86227552BD1CBBEE8275F68A1798874467
offline validation: 21/21 PASS
```

### V95 — native geometry repair; current installed candidate

The Mac container wrapper inherited an obsolete interactive configuration:

```text
target 201
LCD width 800
LCD height 480
```

V95 uses a fresh build directory and the known Y2 configuration:

```text
target 201
LCD width 480
LCD height 360
```

The fresh native build was then packaged with the V94 readiness fix and the
V90-V93 runtime/control changes. The compiled `autoconf.h` contains:

```c
#define LCD_WIDTH 480
#define LCD_HEIGHT 360
```

V95 changes only `system.img` relative to accepted V88 and passed 21/21 focused
offline checks.

## 6. V95 artifacts, hashes and build entry points

### Flash package

```text
build-intermediates/y2-v95-native-geometry-repair-innioasis-full.zip
size:    362,343,128 bytes
SHA-256: 625761FEC6EF59D783F2197C9356E10F5296A46341B11643C56EDDEF483540E8
```

### APK

```text
build-intermediates/rockbox-android-y2-v95-native-geometry-repair/
rockbox-y2-v95-native-geometry-repair.apk
size:    9,928,849 bytes
SHA-256: 0A20FF3AE01DEF7F2894D2889733F523793BA579119433B76AA52713D10C112A
```

### System image

```text
build-intermediates/y2-rockbox-system-prototype-v95-native-geometry-repair/
system.img
size:    522,156,388 bytes
SHA-256: DBAEB326F32F01364FF8B5BE78A7211AFB5130497FE66A1117E5622927BC12E9
```

### Native core inside APK and system

```text
SHA-256: DCC5E739E45FAE2DDAAA6AD10B108CBD67DB35EA91D1590F93D0D9AD7B0E2F75
```

### Validation

```text
Progress logs/v95-offline-validation/validation.json
Progress logs/v95-offline-validation/validation-summary.txt
Result: 21/21 PASS
```

The validator proves APK identity, retained runtime feature tokens, exact
system APK/native payloads, read-only filesystem checks, no sparse FILL chunks,
exact package members, and a system-only delta from V88.

### Build scripts

```text
00_tools/docker/y2-legacy-android/container-entrypoint.sh
00_tools/build_rockbox_y2_v95_native_geometry_repair_wsl.sh
00_tools/build_y2_rockbox_v95_system.sh
00_tools/build_y2_v95_innioasis_updater_full.py
00_tools/validate_y2_v95_native_geometry_repair.py
```

The generated/fresh native build directory is:

```text
.toolchains/container-home/work/y2-rockbox/
12_build_outputs/rockbox-android-y2-build-v95-480x360
```

The V94/V95 scripts under `00_tools/` are currently matched by the repository's
local-first ignore rule (`.gitignore` line 41). They exist on disk but will not
appear in an ordinary `git status`. Do not delete them or assume they are
committed. Before publication, explicitly decide which source/build files to
force-add or move into the tracked canonical pipeline.

## 7. V95 flash and physical results

### Flash result

The complete V95 flash finished successfully. It used the calibrated legacy
address mode, detected the exact Y2 in normal Preloader/LEGACY/eMMC mode, wrote
the 12-entry legacy package plan, verified samples and partition tables, and
skipped preloader because BOOT1 already matched.

Preserved log:

```text
local-inputs/device-recovery/20260805-v95-physical-pass/flash-logs/
v95-flash_tl9a8wu5.log
SHA-256: 71FDA1FECD6D958F8D23671F2A4C03D2968F8307A0554C2ACF4D659C2AEA2ACA
```

V94 flash log:

```text
local-inputs/device-recovery/20260805-v95-physical-pass/flash-logs/
v94-flash_ixn6557y.log
SHA-256: 86DC6375668F129F13A4B47DF2533187A1E0367B10B37DF0180EB9452A8C4748
```

Both logs also prove the unsafe auxiliary cleanup and are the reason protected
recovery is now the first gate.

### Physical test matrix

| Test | V95 result | Notes |
|---|---|---|
| Volume Down to Boot Settings | PASS | Clean transition directly into the menu; no permanent Starting shield. |
| Saved default route | PASS | Rockbox was preselected and persisted as the no-button route. |
| Save & Restart UX | FAIL/PARTIAL | Button disabled after press but the screen gave no timely restart or useful status. After waiting, the operator powered off; the unit then restarted and the saved route was effective. Exact automatic-reboot behavior is not accepted. |
| No-button route | PASS | Entered Rockbox root UI. |
| Framebuffer | PASS | Clean, stable Rockbox display. No V94 corruption. |
| Native geometry diagnostics | PASS | Panel, native framebuffer, bitmap and destination all `480x360`. |
| Root/menu navigation | PASS | Stable wheel and menu movement. |
| Files browser | PASS | Track selected and played. |
| Centre play/pause | PASS | Correctly toggled playback. |
| Dedicated play/pause | PASS | Worked. |
| Short previous/next | PASS | Track skip worked in both directions. |
| Seek backward/forward | PASS | Seeking worked and stopped correctly. |
| Wheel volume scrub | PASS | Worked. |
| Dedicated volume buttons | PASS | Worked. |
| Menu/back from playback | PASS | Returned to album/files view. |
| Screen sleep during playback | PASS | Screen slept; audio remained clean without stutter. |
| Wake | PASS | Clean return with playback uninterrupted. |
| Normal power-off | PASS | Three-second hold/power menu behaved normally. |
| Cold no-button boot | PASS | Returned cleanly to Rockbox root. |
| Repeated power-off | PASS | Device remained off at the end. |
| V95 Stock via Volume Up | NOT TESTED | V94/stock routing was exercised earlier, but V95 Volume-Up Stock still needs an explicit gate. |
| USB Storage round trip | NOT TESTED | Must be retested on V95. |
| Time/date persistence | NOT TESTED | V93 repair remains physically unqualified. |
| Bluetooth A2DP audio route | NOT TESTED | Pairing was previously seen on V92R1; V93/V95 actual audio routing remains unqualified. |
| Haptic setting propagation | NOT TESTED | V93/V95 repair remains unqualified. |
| PictureFlow menu behavior | NOT TESTED | Retained offline, not physically rechecked on V95. |

### Diagnostic proof of geometry

The V95 marker repeatedly reports:

```text
RockboxFramebuffer:constructed displayMetrics=480x360
NativeCore:ready build=95 versionCode=95
RockboxFramebuffer:surfaceChanged ... surface=480x360 native=480x360
RockboxFramebuffer:firstUpdate ... native=480x360 surface=480x360 bitmap=480x360
```

This closes the V94 framebuffer root cause.

### Save request evidence

The settings session contains:

```text
SystemControl:normal-boot request submitted id=134508 target=rockbox
```

The next Rockbox session reports `route_map_source=saved-settings`, proving the
route write itself succeeded. What remains unresolved is the foreground UX and
orderly reboot path: the button grays out, provides no trustworthy completion
feedback, and did not visibly reboot within the operator's wait window.

Do not treat “the route persisted after a manual power action” as a pass for
Save & Restart.

## 8. V95 evidence preserved from the microSD

All copied directories and the two root V95 files were compared against the
mounted card before ejection. Directory `diff -qr` returned no differences and
the root marker/snapshot hashes matched source and destination.

Evidence root:

```text
local-inputs/device-recovery/20260805-v95-physical-pass/
size at copy: approximately 62 MiB
```

Sessions:

```text
20220101-022950-settings-route-6c62e34d-b6b9-4a9a-9a31-0b7d73625def-110
20220101-000255-rockbox-route-e5895750-2a63-459f-b8de-ea78b180eea5-121
20220101-001436-rockbox-route-2b358f13-30e2-4e21-86ae-9d9a8f5b0f42-116
20220101-002017-rockbox-route-051ceb3d-87b0-44cc-9063-b163dac5930e-116
```

Root diagnostics:

```text
y2_rockbox_v95_native_geometry_repair_marker.txt
SHA-256: 8C6AD3EE4CA26C354D5267B0A8BBE3FD884541D8F92567358F6183775B76E727

y2_rockbox_v95_native_geometry_repair_snapshot.txt
SHA-256: 082DB3769E6662D05651A5FE89233E340BFB27226745D402CBC4D3050FDEEC8F
```

The device clock is unreliable and several session directory names use dates
near 2022-01-01. Use boot UUIDs, marker build identity, route, and file mtime to
associate sessions; do not use the directory date as the real test date.

## 9. SNAZZ3 versus MacClassic finding

V95 booted into SNAZZ3 even though MacClassic is the generated default. This is
not a random V95 selection and is not evidence that the default changed.

The removable card mounted on the Mac contained no normal `.rockbox/config.cfg`.
The V95 marker instead inspected the Y2's primary Android shared-storage path:

```text
/storage/sdcard0/.rockbox/config.cfg
```

It recorded:

```text
activeWps=/.rockbox/wps/SNAZZ3.wps
activeSbs=/.rockbox/wps/SNAZZ3.sbs
activeFont=/.rockbox/fonts/35-KodeMono-SemiBold.fnt
activeBackdrop=-
```

That internal shared-storage area is preserved by Download Only flashes. The
project history also records earlier physical SNAZZ3 selection/persistence
testing. RockboxService intentionally writes MacClassic only when no config
exists or when an old Y2-generated config needs upgrading; it does not replace
a user-selected theme.

The current default generator remains:

```text
wps: /.rockbox/wps/MacClassic.wps
sbs: -
backdrop: /.rockbox/backdrops/MacClassic480.bmp
font: /.rockbox/fonts/24-Terminus-Bold.fnt
```

Conclusion:

- SNAZZ3 persistence is expected upgrade behavior.
- MacClassic remains the intended clean-install default.
- Do not forcibly overwrite the existing config merely to make this test unit
  look clean; that would break user theme persistence.
- A true clean-install default test requires a separately approved backup and
  controlled clean-storage scenario.

## 10. Installer state and known Mac behavior

Installed app:

```text
/Applications/InnioasisUpdater.app
version: 1.1.7
bundle id: com.innioasis.updater
Team ID: B3CB9YD44P
```

During this session the bundled executable initially failed with:

```text
ModuleNotFoundError: No module named 'structlog'
ModuleNotFoundError: No module named 'mtk_api'
```

The local app/resources were corrected enough for the updater to initialize
MTKClient and complete the V88, V94 and V95 writes. `fuse library not installed`
appears as a warning and did not prevent the successful legacy write path.

Connection observations:

- both-volume BROM entry was inconsistent;
- Volume Up with the Y2 fully off reliably reached normal Preloader in the
  successful attempts;
- normal Preloader is acceptable only after exact hardware, DA, storage,
  geometry and CID checks;
- handshake retries are common; do not infer a write started merely from
  connection output;
- all successful package writes reported `Flash complete` before disconnect.

Critical limitation:

The ordinary UI's `safe_full_flash=on` path schedules the four auxiliary
cleanups even though they are not visible package partitions. The successful
V94/V95 boot does not make those cleanups safe. No future full write should be
run through that unguarded path.

## 11. Open work and acceptance gates

### Gate 0 — restore current protected data (highest priority)

Current status: **required before another boot or firmware test**.

Pass conditions:

- protected recovery preflight passes against all pinned inputs;
- current range readback is either exact target or exact all-zero state;
- only missing/zero ranges are written;
- complete post-write hashes match the three target hashes;
- MBR, EBR1, EBR2, SECCFG, Android head and boundary sentinels remain unchanged;
- recovery report is copied into a new dated private evidence folder.

### Gate 1 — remove unsafe cleanup from every future writer

Current status: **open**.

Required outcome:

- V96 and any stock rollback use a single-process, fail-closed writer or an
  equivalent mechanism proven to apply in the actual hardware-writing process;
- the original reset set must be verified as exactly
  `PROTECT_F/PROTECT_S/SECCFG/EXPDB` and then suppressed;
- negative tests must reject wrong package, CID, geometry, target order,
  transport profile and cleanup-set drift;
- no ordinary UI flash is permitted until the signed application itself is
  fixed and independently requalified.

This safety gate takes precedence over the Save & Restart fix.

### Gate 2 — Save & Restart repair

Current status: **route save works; restart UX fails**.

Investigate the preserved V95 settings session and the Android/root broker path:

- button click and `y2-save-normal-boot-target` thread;
- provider write and exact route-map readback;
- acknowledgement visibility;
- the expected visible success interval;
- orderly reboot request/permission/result;
- whether boot initialization or the vendor environment blocks the request;
- why the button remains disabled without a deterministic terminal status.

The next firmware candidate should be a minimal V96 based on V95 unless the
analysis proves the repair belongs only in the root boot scripts. It must keep:

- native `480x360` geometry;
- V94 Boot Settings readiness;
- V93 runtime/control changes;
- V88 layout and all non-system partition payloads.

Physical pass conditions:

- choose a route and press Save & Restart;
- display `Saving...` then a truthful saved/restarting state;
- automatically reboot without a manual power action;
- arrive at the selected no-button route;
- repeat once with a different valid route, then restore the standard mapping.

### Gate 3 — complete V95/V96 feature regression

Current status: **partially passed**.

Still required after the first two gates:

- Volume Up direct Stock boot and stock controls;
- USB Storage enable/export, safe host eject, disable and clean Rockbox return;
- time/date save and persistence across full power-off;
- Bluetooth pairing, A2DP playback route, pause/track change, disconnect and
  reconnect;
- haptic `0 ms` versus a clearly non-zero setting, propagation and persistence;
- PictureFlow menu mapping;
- theme selection and persistence;
- repeated cold boot, sleep/wake, playback and power-off.

Return the microSD after the gate and preserve the build-specific marker before
acceptance.

### Gate 4 — formal Mac recovery repetition

Current status: **open**.

The original Mac recovery plan requires another guarded official-stock restore,
second stock regression, and retention of the complete log. Because this is a
destructive full write and V95 is currently installed, decide deliberately when
to run it. If run now, expect to reflash the active candidate afterward through
the new guarded writer.

Do not call Mac recovery fully qualified until this repetition is complete.

### Gate 5 — boot visual polish

Current status: **known issue, explicitly deferred by the operator**.

Observed behavior:

- a static SPYCE logo appears first;
- the animation is long and visibly glitchy;
- the desired next-release behavior is to enter the animated logo directly,
  without the initial static logo.

Do not combine this with the protected-data or Save & Restart repair unless the
operator explicitly expands the scope. It needs its own visual timing gate.

### Gate 6 — release freeze and publication

Current status: **not authorized**.

Before any push, public beta, or release asset:

- all required physical gates above must pass or be explicitly scoped out;
- source/build scripts must be tracked intentionally rather than left hidden by
  local-first ignore rules;
- V95/V96 must reproduce from a clean Mac-hosted build;
- Windows and Mac packages must derive from one canonical manifest;
- stock rollback must be proven through the guarded path;
- release hashes and operator instructions must be frozen;
- updater instructions must state exact supported connection behavior and
  forbid Format All.

## 12. Recommended next-session sequence

Do not skip ahead in the physical workflow. The overall sequence is:

1. Read this handoff and confirm the Y2 remains off and unplugged.
2. Close the ordinary updater UI so it cannot start an accidental write.
3. Reverify the protected recovery tool, pinned readbacks, package, signed app
   resources and offline three-range plan.
4. Ask `[Y/N]` before opening the protected recovery launcher.
5. Connect the powered-off Y2 using the proven procedure only when the recovery
   is waiting.
6. Complete full readback verification and copy the new report.
7. Only after Gate 0 passes, boot V95 once and verify the existing baseline was
   preserved.
8. Analyze Save & Restart entirely offline from the preserved settings session
   and current source.
9. Build the smallest V96 repair and run focused offline validation.
10. Use a newly guarded full-writer path for any V96 flash; never the ordinary
    updater cleanup path.
11. Run Save & Restart first, then the remaining runtime feature regression.
12. Address boot animation polish separately.
13. Close formal Mac recovery repetition before release qualification.

The immediate next session should stop after each numbered physical step and
wait for the operator's result.

## 13. Important files and evidence map

### Current handoff and project status

```text
00_project_docs/Y2_SESSION_HANDOFF_20260805_V95_PHYSICAL_SITREP.md
00_project_docs/PROGRESS.md
00_project_docs/ROADMAP.md
00_project_docs/SAFETY.md
```

### Mac recovery

```text
00_project_docs/Y2_MAC_STOCK_RECOVERY_GATE_20260804.md
00_project_docs/Y2_MAC_READBACK_SUCCESS_20260804_2138.md
00_project_docs/Y2_MAC_GATE_A_HANDOFF_20260805_0857.md
00_project_docs/Y2_MAC_GATE_B_GUARD_BYPASS_RECOVERY_HANDOFF_20260805_1035.md
build-intermediates/y2-v88-gate-c/offline-preflight.json
```

### Private device backups and recovery records

```text
local-inputs/device-recovery/20260805-085000-mac-calibrated-readback/
local-inputs/device-recovery/20260805-102050-post-gate-b-readback/
local-inputs/device-recovery/20260805-105011-protected-range-restore/
```

Never publish the readback folders. They contain device-unique data.

### V94/V95 evidence

```text
local-inputs/device-recovery/20260805-v94-settings-save-success/
local-inputs/device-recovery/20260805-v95-physical-pass/
Progress logs/v94-offline-validation/
Progress logs/v95-offline-validation/
```

### Runtime lineage documents

```text
00_project_docs/Y2_V90_TIME_DATE_AND_SEEK_CONTROLS_TEST.md
00_project_docs/Y2_V91_RUNTIME_FIXES_BUILD_AND_TEST.md
00_project_docs/Y2_V92_RUNTIME_REPAIR_BUILD_AND_TEST.md
00_project_docs/Y2_V93_RUNTIME_FIXES_BUILD_AND_TEST.md
```

## 14. Worktree and preservation warning

The parent repository and Rockbox submodule are intentionally dirty. Existing
changes belong to the ongoing Mac migration and V93-V95 development. Do not run
`git reset --hard`, `git checkout --`, `git clean`, recursive deletion, or broad
formatting.

Parent status includes modified tracked project docs, build scripts, profiles,
pipeline files, and a modified submodule, plus many untracked Mac migration
files. The submodule currently has these modified files relative to its V93
HEAD:

```text
android/AndroidManifest.xml
android/src/org/rockbox/RockboxService.java
android/src/org/rockbox/Y2Marker.java
android/src/org/rockbox/Y2RouteShieldService.java
```

Their intentional current effect is:

- APK version/identity `95`;
- V95 marker/snapshot filenames;
- V95 native-core marker; and
- the V94 route-shield readiness change that applies the boot-completed wait to
  `MODE_BOOT` but not `MODE_SETTINGS`.

The V95 native geometry itself comes from the fresh configured native build,
not a large committed Java diff. Preserve the V95 build directory and wrapper
until the build is canonicalized.

## 15. Current decision record

- V95 **passes** the framebuffer/root/playback/control/sleep/wake/cold-boot
  baseline that was actually tested.
- V95 **does not pass** Save & Restart as a complete user-facing operation.
- V95 **does not yet qualify** the V93 time, A2DP and haptic repairs.
- SNAZZ3 is a preserved internal user configuration, not a changed default.
- MacClassic remains the intended clean-install default.
- The initial static logo and long/glitchy animation are real but deferred.
- Mac recovery Gate A and the first Gate B stock rollback passed.
- The guarded V88 Gate C write passed, but formal Gate C repetition remains
  incomplete.
- Most importantly, the unguarded V94 and V95 flash logs prove the protected
  cleanup ran again. Treat current protected ranges as damaged until the proven
  recovery closes Gate 0.
- No push, release upload, public package publication, or destructive cleanup of
  the worktree is authorized.
