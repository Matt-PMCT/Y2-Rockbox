# Development Roadmap

Newest updates go at the top of this file.

## 2026-09-01 - Beta V2 GitHub Publication Complete

The reviewed public source snapshot, `v0.2.0-beta` prerelease, both updater
formats, source archive, checksums, manifest, documentation and announcement
art are online at
<https://github.com/SPYCEMAGIC/Y2-Rockbox/releases/tag/v0.2.0-beta>.
Server-computed digests match the local release set.

Issue #9 is the current compatibility tracker. Discussion #8 announces the
release. Updater CE pull request
<https://github.com/y1-community/Innioasis-Updater/pull/42> is ready for
review with the corrected canonical `rom_y2.zip` hash.

Next public actions are limited to the prepared Reddit and Ko-fi posts once an
authenticated browser session is available, community retest intake, and
upstream catalogue review. Beta V3 implementation must not begin by changing
the accepted Beta V2 release assets or tag.

## 2026-09-01 - Beta V2 Final Runtime Accepted and Dual Updater Packaging

P16 passed official Stock rollback, exact accepted-runtime recovery, protected
range preservation and the complete Rockbox/Stock/USB/Boot Settings regression.
P17 corrected the final long-Centre transport, rebuilt the exact candidate
twice at SHA-256
`B9F0A4459B3C3DE0E9F5A6C99EC2F3246492EA065E43FF5996A5BEB0777D026E`,
and passed the guarded five-target flash, five complete readbacks, 28-second
clean boot and focused Now Playing regression.

The release now has two deterministic install formats: the previous-release
Innioasis sparse-image package and a canonical Updater CE `rom_y2.zip` with raw
Android images at SHA-256
`C75168837BC64BA13BCE18C5D985B94411966AE583E57D41CC02977783B3AA90`.
That pre-fix CE hash is superseded. The corrected `rom_y2.zip` reproduced
byte-identically twice at SHA-256
`22195AB5EF775585D73929C05B2FED28BB497C150705A91CC484A02308EB2A46`,
and its raw system image matches the physical ANDROID readback. The
release-directory validator, merge, source archive, public prerelease and
direct Updater CE catalogue pull request were subsequently completed.

## 2026-08-21 - Integrity V3 Accepted as the Forward Development Baseline

Integrity V3 passed the focused physical route, clock, USB-return, feedback,
playback and power regression. It is now the mandatory P11-onward development
baseline. Package SHA-256 is
`0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C`.

Next: physically qualify the current P11 PictureFlow V3 candidate at SHA-256
`6BDEA5A57E7AD5A598ABFFFC562FE56EB6B5F30FC85CE406B64E5ED80940E9AA`.
It has already reproduced twice from the exact V3 package and passed the V3
regression validator plus the legacy-named P10 PictureFlow validator. The old
PictureFlow V2 candidate is superseded. Historical integration details:
`INTEGRITY_BASELINE_V3_PHYSICAL_PASS_AND_P10_HANDOFF.md`.

## 2026-08-21 - Fastboot Removed from Beta V2 Scope

Fastboot and the simultaneous-volume chord are not Beta V2 features, release
gates, or physical test steps. Any older roadmap entry that describes fastboot
as a next, deferred, fixed, safety, or acceptance check is a superseded
historical record only. Reconsider an optional service entry after the boot and
recovery paths are substantially more stable. Until then, use the documented
guarded updater and powered-off pinhole recovery procedure.

> **Historical Windows development record.** The canonical forward roadmap is
> `mac_support/Y2_CROSS_PLATFORM_DEVELOPMENT_ROADMAP_20260804.md`. V88 remains
> the released, physically accepted Windows baseline; V93 remains an offline
> development candidate. Build platform artifacts from locked profiles with
> `python3 00_tools/y2_pipeline.py all --profile <profile-id>`.

# 2026-08-06 - Compile and Validate the V96 Save-Readiness Candidate

Status: V96 binary/package/writer gates pass; execution wrapper/launcher pass
10/10 offline checks; physical execution has never started

- Preserve the V95 diagnosis: Android blocked the provider insert for roughly
  109 seconds, then the existing broker successfully verified, acknowledged,
  and requested reboot for the saved map.
- Keep early Boot Settings launch while withholding Save until the system
  helper publishes the exact current boot ID after a successful provider
  health probe.
- Completed the V96 APK and system image from the retained 480x360 V95
  lineage.
- Verified exact V96 identity, embedded broker bytes, system libraries,
  filesystem health, sparse compatibility, and focused readiness behavior.
- Completed the full V96 package twice with exact SHA-256
  `15F818151760486F0FD80D551806334063BEF733370B28A74C39E472897CAD6B`.
- Completed the offline-only guarded-writer binding and all drift/tamper
  simulations with execution disabled.
- Completed the execution-capable V96 wrapper/launcher and repeated its
  disconnected offline preflight, including a real launcher `N` stop.
- Start the guarded launcher and stop at its waiting prompt only after separate
  approval; do not connect the Y2 or begin writing under this offline gate.
- Do not use the ordinary updater. Any later physical candidate remains
  blocked on the guarded single-process writer and explicit approval.

See: `00_project_docs/Y2_V96_SAVE_READINESS_SOURCE_AND_TEST.md`

# 2026-08-06 - Preserve Live Protected Data; Continue V95 Baseline Gate

Status: Gate 0 and one controlled V95 baseline boot passed; Y2 is off with the
microSD installed; offline Save & Restart analysis is next

- Do not restore the older `PROTECT_F`, `PROTECT_S`, or `EXPDB` backup over the
  current device. Readback proves intact ext4 identities, unchanged structural
  counts, narrow live-data evolution, and exact surrounding sentinels.
- Retain the private 2026-08-06 diagnostic as the current protected-range
  baseline and never publish its device-unique binary files.
- Continue to forbid the ordinary updater path. A fail-closed single-process
  writer that suppresses the exact four unsafe cleanup targets remains required
  before any future firmware or stock write.
- Preserve the passed post-readback V95 marker, then resume Save & Restart
  investigation entirely offline before proposing a minimal V96 repair.
- Keep formal Mac recovery repetition and the remaining V95 feature regression
  open; do not push or publish a release.

See: `00_project_docs/Y2_SESSION_HANDOFF_20260806_PROTECTED_READBACK.md`

# 2026-08-01 - Physically Gate V93 Runtime Fixes

Status: local-only V93 built; 21/21 focused offline checks pass; physical test
is next

- Flash `y2-v93-runtime-fixes-innioasis-full.zip` only after verifying SHA-256
  `8AB054B19B9D2C3B9E4EE0E8A6C291EC7BA6DBF307C2E60B46B34EB2C3F810AF`.
- Prove the repaired JNI time bridge reaches Java, saves the requested clock,
  and persists after full power-off.
- Prove paired A2DP headphones receive Rockbox playback after returning from
  Android Settings, including disconnect/reconnect.
- Prove `0 ms` and a non-zero wheel haptic setting differ and persist.
- Recheck Centre/Menu, short skip, held seek/release, normal and Stock boot,
  playback, sleep/wake, USB Storage return, themes, and power-off.
- Recover and inspect the complete V93 SD marker before accepting, pushing, or
  publishing the build.

See: `00_project_docs/Y2_V93_RUNTIME_FIXES_BUILD_AND_TEST.md`

## 2026-07-31 - Retry V92 as V92R1 After Pre-Write BROM Timeout

Status: V92 payload integrity confirmed; first attempt never detected BROM and
wrote nothing; V92R1 fresh-extraction retry is next

- Flash only
  `y2-v92r1-runtime-repair-innioasis-full.zip` after verifying SHA-256
  `D9012A58A2E687F33C62DE36110CDEDC116F1A350AB98E6B3A64A4A97653A1C8`.
- Require the wrapper to create the new
  `.y2-v92r1-runtime-repair-innioasis-full_extracted` directory instead of
  reusing the original V92 extraction.
- Fully power off and disconnect the Y2 before starting. Connect it when SP
  Flash Tool begins scanning for USB.
- If detection fails, retry the proven cable-connected pinhole-reset sequence.
  Do not rebuild or change firmware for another `S_TIMEOUT(1042)`.
- After a successful flash, continue with the complete V92 physical gate below.

Handoff:
`00_project_docs/Y2_V92_RUNTIME_REPAIR_BUILD_AND_TEST.md`

## 2026-07-31 - Physically Gate V92 with the Correct Native Core

Status: local-only V92 reproduced; 21/21 offline checks passed; physical gate
next; do not push or release

- Flash only
  `y2-v92-runtime-repair-innioasis-full.zip` after verifying SHA-256
  `D9012A58A2E687F33C62DE36110CDEDC116F1A350AB98E6B3A64A4A97653A1C8`.
- Require `NativeCore:ready build=92 versionCode=92` in returned microSD
  diagnostics before accepting any runtime result.
- Prove centre press pauses/resumes Now Playing without opening the root menu,
  and prove the dedicated Menu key still opens the WPS menu.
- Prove short Previous/Next changes one track and held Previous/Next seeks in
  both directions, stopping cleanly on release.
- Prove time/date leaves the editor, reports success or failure without
  freezing, advances, and persists through a full power cycle.
- Prove Android Bluetooth Settings opens, then test pairing, A2DP playback,
  reconnect, media controls, and wired fallback.
- Prove 0 ms and 90 ms wheel haptic settings are observably different and
  persist after restarting Rockbox.
- Re-run normal boot, Volume-Up Stock, playback, controls, sleep/wake, USB
  return, theme persistence, PictureFlow menu, and power-off regressions.
- Preserve and inspect the complete V92 SD diagnostics before deciding whether
  to push a new beta.

Handoff:
`00_project_docs/Y2_V92_RUNTIME_REPAIR_BUILD_AND_TEST.md`

## 2026-07-30 - Build and Physically Gate V91 Runtime Fixes

Status: local-only V91 built and reproduced; 17/17 offline checks passed;
physical gate next; do not push or release

- Preserve V90 as rejected evidence for time/date save, seeking, Bluetooth
  launch, and haptic-setting application.
- Require `NativeCore:ready build=91 versionCode=91` in the next returned SD
  log before judging the native repairs.
- Prove short Previous/Next changes one track and held Previous/Next seeks in
  both directions, stopping cleanly on release.
- Prove time/date exits the editor, writes once, advances, and persists after
  power-off/reboot without a forced shutdown.
- Prove Bluetooth Settings opens Android settings or preserve the complete
  resolved-route failure markers.
- Prove 0 ms and 50 ms haptic settings are observably different and persist
  after restart.
- Re-run the accepted boot, Stock fallback, playback, controls, sleep/wake,
  USB return, theme, PictureFlow menu, and power-off regressions.
- Keep V91 local until every physical gate passes. Only then consider another
  beta release.
- Flash only
  `y2-v91-runtime-fixes-innioasis-full.zip` after verifying SHA-256
  `9638B76FC8F6796E9856C76CD295D1FEF4B25424B1CBAE647C9E175ED591511B`.

Handoff:
`00_project_docs/Y2_V91_RUNTIME_FIXES_BUILD_AND_TEST.md`

## 2026-07-30 - Physically Gate the Local V90 Feature Candidate

Status: V90 reproduced and passed 20/20 offline checks; physical gate next;
keep local until accepted

- Flash only
  `y2-v90-time-seek-controls-innioasis-full.zip` after verifying SHA-256
  `E83FAA7A18FDBB94E35141F7C8EF46E05E43B63832773001C16CAE6E1A78BA28`.
- Prove time and date save successfully, advance normally, and persist through
  sleep/wake, full power-off, and a Stock boot.
- Prove short Previous/Next still changes tracks once and held
  Previous/Next seeks cleanly in both directions and stops on release.
- Prove PictureFlow centre short press still selects and a one-second centre
  hold opens `PictureFlow Main Menu`.
- Install one complete compatible `.rockbox` theme tree over USB Storage,
  load it, restart, and prove persistence without losing existing files.
- Open Android Bluetooth Settings from Rockbox, preserve the resolved-route
  markers, and test pairing, A2DP playback, reconnect, AVRCP, and wired
  fallback.
- Repeat playback, controls, sleep/wake, power, USB return, full-size display,
  theme, stock boot, and normal-boot regressions.
- Preserve the complete V90 microSD marker and snapshot files before another
  flash.
- If every gate passes, V90 may become the next beta candidate. Until then,
  do not push the branch or publish the package.
- Continue macOS updater/flasher compatibility as a separate workstream; it
  must prove device detection, flash success, and stock recovery before
  replacing the Windows test path.

Handoff:
`00_project_docs/Y2_V90_TIME_DATE_AND_SEEK_CONTROLS_TEST.md`

## 2026-07-29 - V88 Saved-Route Readback Passed; Finish Release Gates

Status: V88 reproduced and passed 24/24 offline checks; defect-specific
physical gate passed; release qualification remains

- Accept the V88 repair for saved-map readback. Both Stock and Rockbox saves
  were received, verified, acknowledged, and followed by a broker reboot.
- Two no-button Stock sessions and the returned no-button Rockbox session
  record `route_map_source=saved-settings` and successful dispatch.
- Saved Stock also proved Volume-Up Rockbox, and Boot Settings remained
  reachable after both configurations.
- The V88 marker contains no crash, rapid-failure, relaunch-block, or save
  timeout/failure evidence. Both Rockbox snapshots reached the healthy
  20-second milestone.
- Preserve V88 as the current qualified firmware base; do not reopen the
  V87/V88 `printf` readback defect without contradictory physical evidence.
- Complete the still-unrecorded unchanged-Rockbox save, Volume-Up Stock under
  the Rockbox map, and fixed both-volume fastboot checks.
- Repeat playback, controls, sleep/wake, power, USB, SD, and theme regressions.
- Perform one successful official-stock rollback.
- Only after those gates pass should the project prepare the public
  self-contained flasher, complete firmware ZIP, checksums, release notes, and
  licensing/redistribution decision.

Evidence and handoff:

- `Progress logs/v88-physical-route-readback-pass/evidence-summary.md`
- `00_project_docs/Y2_V88_ROUTE_READBACK_REPAIR_BUILD_AND_TEST.md`

## 2026-07-29 - Physically Gate V85 Simple Boot Choice

Status: V85 reproduced and offline validated; physical gate next

- Use only the complete
  `y2-v85-simple-boot-choice-innioasis-full.zip` with InnioasisUpdater.
- Require the updater to show all 12 selected restore images and the official
  preloader before connecting the powered-off device.
- Require one successful flash and normal boot before judging Boot Settings.
- Prove both configurations: normal Rockbox/Volume-Up Stock and normal
  Stock/Volume-Up Rockbox.
- Save one unchanged choice and require the same root acknowledgement and
  reboot; it must not refuse because no UI value changed.
- Require Volume Down to remain Boot Settings and both volume buttons to
  remain fixed fastboot.
- Preserve V85 diagnostics and bind received, verified, acknowledged, and
  reboot events to one request ID and current boot ID.
- Repeat playback, control, sleep/wake, power, USB, SD, and theme regressions.
- Perform one successful official-stock rollback.
- Only then finish the public fork/history, reproducible build instructions,
  CI, release notes, checksums, and downloadable release.

Handoff:
`00_project_docs/Y2_V85_SIMPLE_BOOT_CHOICE_BUILD_AND_TEST.md`

## 2026-07-28 - Recover Full-Format Failure; Retire Selective Updater Package

Status: device in raw BROM after the Innioasis updater formatted the full eMMC;
V84R1 full package offline validated; physical recovery awaits approval

- Never use `y2-v84-required-three-partition-update.zip` with
  InnioasisUpdater 1.1.2; that frontend hardcodes `format-download`.
- Recover with the hash-verified official Y2 3.1.7 full package first. Require
  a normal stock boot before any further Rockbox test.
- Preserve the failed-session evidence and treat internal eMMC data as erased.
- If stock recovery passes, choose one verified physical lane:
  a genuinely controlled SP Flash Tool Download Only path for selective
  updates, or the full V84R1 package whose preloader and restore support files
  are exact official-stock bytes.
- Do not publish V84R1 until recovery, Boot Settings, route, regression, and
  rollback gates all pass.

Handoff:
`00_project_docs/Y2_V84R1_FLASH_FAILURE_RECOVERY_AND_BUILD.md`

## 2026-07-28 - V84 Partition-Coherent Boot Settings Gate

Status: historical firmware result; selective physical package superseded by
the V84R1 recovery plan above

- Use the V84 required three-partition update, whose scatter selects only
  `BOOTIMG`, `RECOVERY`, and `ANDROID` with unique required filenames.
- Install the stable boot/recovery helper launcher and keep future changing
  broker logic in `system.img` beside the Rockbox app.
- Require the protocol/build/current-boot-ID handshake before enabling Save.
- Stop immediately on `Firmware update incomplete`; never fall through to a
  blind 15-second save timeout.
- Physically prove changed-map save, idempotent unchanged-map save, exact
  reread, acknowledgement, restart, all three cold-boot routes, duplicate
  rejection, default-map restore, fixed fastboot, and full regressions.
- Preserve V84 diagnostics and require one current boot ID and request ID
  across broker ready, received, verified, acknowledged, and reboot events.
- Keep V82 and V83 rejected. After a V84 pass, perform one official-stock
  rollback and finish the public fork/history/patcher/CI gates.

Handoff:
`00_project_docs/Y2_V84_COHERENT_BOOT_SETTINGS_BUILD_AND_TEST.md`

## 2026-07-28 - V83 Boot Settings IPC Candidate

Status: built and reproduced; 18/18 dedicated offline checks passed; physical
gate next

- Keep Boot Settings and the root-owned `0600` persisted route map.
- Replace V82's disproven `run-as` private-file bridge with the narrow
  caller-UID-gated Rockbox ContentProvider.
- Reproduce the exact V83 ZIP:
  `C704816312BDC4D156B493D3ED4E319DC225D7CED2934408D28880EF8CEEB63F`.
- Run the V83 save/restart gate, all three remapped cold boots, idempotent
  save, duplicate rejection, default-map restore, and fixed fastboot route.
- Repeat playback, controls, sleep/wake, power, USB, and theme persistence.
- Preserve and hash V83 diagnostics; require one non-empty ID across received,
  verified, acknowledged, and reboot events.
- Stop on any failed hard gate. After a pass, perform one official-stock
  rollback, then complete the reachable fork, clean public history, patcher,
  CI, and release-metadata gates.

Handoff:
`00_project_docs/Y2_V83_BOOT_SETTINGS_IPC_BUILD_AND_TEST.md`

## 2026-07-26 - V82 Failed; V83 Transport Investigation

Status: V82 rejected at the physical settings-save gate; no V83 artifact yet

- Keep Boot Settings and the editable three-way route permutation.
- Abandon the device-incompatible `run-as` private app-data bridge.
- First verify a narrow Android SettingsProvider request/response path; if its
  Android 4.4 permissions are unsuitable, use a root/shell-restricted,
  single-purpose Android IPC component.
- Retain root-owned atomic persistence and exact reread of
  `/data/system/y2_boot_routes.conf`.
- Reject empty or incomplete staging, expose decisive transport diagnostics,
  and prevent malformed requests from looping indefinitely.
- Reproduce and offline-validate the eventual V83 artifact before requesting
  any physical flash.
- Require changed-map save/restart, the complete route matrix, idempotence,
  invalid-map protection, fixed fastboot, full regressions, hashed evidence,
  and official-stock rollback before release.

Handoff:
`00_project_docs/Y2_V82_PHYSICAL_FAILURE_AND_V83_PLAN.md`

## 2026-07-26 - Public Release Preparation

Status: local repository hygiene complete; hardware and publication gates remain

- Keep the current parent and submodule worktrees clean.
- Preserve verified out-of-tree Git bundles until the public remotes exist.
- Use GPL-2.0-or-later for original parent-project code and documentation;
  preserve the Rockbox and third-party license files.
- Run the complete V82 operator checklist and stop on any failed hard gate.
- Reconfirm a complete official-stock rollback after the V82 pass.
- Publish the 17-commit Rockbox fork before creating the public parent
  repository.
- Create the public parent from a curated clean history, not the private
  development history.
- Ship an open-source user-side patcher that verifies user-supplied
  official Y2 3.1.7 firmware; do not ship the vendor-derived full firmware ZIP.

Checklists:
`00_project_docs/V82_PHYSICAL_RELEASE_GATE_CHECKLIST.md`
`00_project_docs/PUBLIC_RELEASE_CHECKLIST.md`

## 2026-07-26 - V82 Final Settings Commit Gate

Status: built, reproduced and 13/13 offline validated; one physical save/reboot and
regression run remains

Artifact:
`build-intermediates/y2-v82-settings-commit.zip`

SHA-256:
`BDA35D7C730F6228717626848ACA79E01CA5DDAB8F03F22F29544B77756C0073`

- V81 passed the near-release UI and route behaviour but timed out on changed-map
  save request `37548`.
- Its session-long root broker was alive. Direct access to the app-private
  request left every parsed field blank and prevented a matching response.
- V82 performs the private mailbox read and atomic response through Android
  `run-as org.rockbox`; validation and the `/data/system` atomic map commit remain
  root-owned.
- Only the route guard in boot and recovery changes. System/APK, LK, logo,
  animation, haptic, USB, themes, playback and all other partitions remain exact
  V81 bytes.
- Physically save No button=Stock, Volume Up=Rockbox and Volume Down=Settings.
  Require a visible acknowledgement, automatic restart and correct cold boot for
  every input.
- Repeat the same save for idempotence, reject duplicate selections, prove the
  fixed both-volume fastboot route, then run power, playback, USB and theme
  regressions.
- After a pass, restore official stock once, reconfirm rollback, publish the
  Rockbox fork, and prepare the clean GitHub release.

Handoff:
`00_project_docs/Y2_V82_SETTINGS_COMMIT_BUILD_AND_TEST.md`

## 2026-07-25 - V81 Continuous Branding and Settings Commit Gate

Status: built, reproduced and 24/24 offline validated; physical gate is next

Artifact:
`12_build_outputs/y2-v81-continuous-handoff/y2-v81-continuous-handoff.zip`

SHA-256:
`3569C71678F772272FFB7E6036F298C80C53DAA447673A7A300322C292473C8E`

- V81 starts from the exact physically tested V80 ZIP.
- It replaces the one-loop-plus-static animation with continuous full-GIF looping.
- Require at least three visible loops under normal boot timing, no dimming, and
  no pause; use GIF frame 1 only if the platform forces a static hold.
- Launch Boot Settings as soon as Package/Activity Manager and the RBOX package
  are ready, then hand off directly from the animation without a black interval.
- Keep Rockbox behind the V80 true-boot-complete and writable-storage gate.
- Move route-map saving into a route-independent, session-long root broker.
- Require request receipt, unique-map validation, atomic write, exact reread,
  app acknowledgement, visible `Saved - restarting...`, and orderly reboot.
- Preserve LK, button latch, haptic timing, Stock behavior, USB behavior,
  OneBitMono, playback libraries, partition layout and flash safety.
- Reproduce the complete package, validate it offline, then physically test the
  no-button path, Boot Settings handoff, unchanged-map save, changed-map save,
  automatic reboot and all three remapped inputs.

Evidence:
`00_project_docs/Y2_V80_PHYSICAL_FINDINGS_AND_V81_PLAN_20260725.md`

## 2026-07-25 - V80 Final Physical Release Gate

Status: reproducible 20/20 offline candidate; one disciplined hardware run is
the release blocker

- Flash the complete package with Download Only; never use Format All.
- Treat the first post-flash no-button boot as a separate hard gate: SPYCE
  appears, the normal haptic remains the held-button release cue, and Rockbox
  opens once without a Starting loop or Stock UI.
- Repeat no-button Rockbox twice and reject any top-row artifact.
- Confirm Volume Up opens Stock and Volume Down opens Boot Settings.
- Save the unchanged map, then a different valid permutation. Require visible
  Saving and Saved/restarting states, automatic reboot, and correct behavior
  for all three inputs.
- Restore No button=Rockbox, Volume Up=Y2 Stock and Volume Down=Boot Settings.
- Confirm OneBitMono fills the available menu width.
- Recheck five sleep/centre-wake cycles, three-second power, theme persistence,
  USB on/off, and cable-unplug return.
- Recover the SD only after power-off and inspect V80 route, guard, save-verify
  and USB-broker logs before release.

Artifact: `12_build_outputs/y2-v80-release-gate/y2-v80-release-gate.zip`

SHA-256: `C16F8D89FFDB915E5DEAE1B00CC66F653B3E81029EE3303AEDAF2F67378D1C72`

## 2026-07-24 - V79 Release Polish Physical Gate

Status: reproducible 22/22 offline candidate; final configurable-route test is next

- Confirm each of the three dropdowns visibly contains Rockbox, Y2 Stock and Boot
  Settings.
- Confirm duplicate choices cannot save and one choice must remain Boot Settings.
- Save the unchanged default map; it must persist and reboot without an error.
- Save a different valid permutation and cold-boot all three inputs to prove it.
- Restore No button=Rockbox, Volume Up=Y2 Stock, Volume Down=Boot Settings.
- Cold-boot Rockbox three times and reject any upper-row artifact.
- Recheck sleep/centre wake, theme persistence and one USB on/off/unplug cycle.
- Inspect V79 guard logs for a non-empty route, active settings broker and active USB
  broker. Reject any hidden Stock `PlayControllerReceiver` process on non-Stock routes.

Artifact: `12_build_outputs/y2-v79-release-polish/y2-v79-release-polish.zip`

SHA-256: `B49EB6181183241162E973BC2EDC36B3D21AE78529D87D8A5DB4B6BE2147406C`

## 2026-07-24 - V78 Exclusive HOME Physical Gate

Status: reproducible 22/22 offline candidate; physical route test is the blocker

- Flash with Download Only; never Format All.
- Test no-button Rockbox, five-minute sleep/wake, Volume Up Stock, and Volume Down
  Boot Settings. Repeat all three cold routes once.
- Reject any chooser, Stock frame on a non-Stock route, wrong Volume Down target, or
  later Stock reclaim.
- Test USB only after all six boot-route runs pass.
- Reconfirm OneBitMono, centre wake without Select, and three-second power.
- Power off before SD recovery and inspect V78 active-guard repair counters.
- Defer custom boot-logo/GIF work until V78 boot and USB gates pass physically.

Artifact: `12_build_outputs/y2-v78-hard-home-gate/y2-v78-hard-home-gate.zip`

SHA-256: `55E87D33369FD19C8CDA356B2274D9354D1CA317035BC97F554445BADA81DD98`

## 2026-07-24 - V77 Release-Day Physical Gate

Status: reproducible offline candidate; first hardware run of root-owned V76/V77 logic

- Flash only with Download Only; never Format All.
- Prove no-button Rockbox, Volume Up Stock and Volume Down Boot Settings across cold
  boots with no chooser, visible Stock, or late Stock reclaim.
- Prove one-plug USB prompt, export, safe eject and clean Rockbox return for both
  `Turn off USB storage` and cable unplug.
- Reconfirm OneBitMono, five sleep/centre-wake cycles, no wake Select, three-second
  power and a 20-minute sleep/wake.
- Recover the SD only after power-off and require V77 app markers plus the root
  USB-broker support log.
- Release only if the complete ten-step V77 gate passes. Defer boot-logo replacement
  until after routing/USB is frozen.

Artifact: `12_build_outputs/y2-v77-release-day-gate/y2-v77-release-day-gate.zip`

SHA-256: `891985DFBF52F9018B14FB98C1DBD7EF6BD3C298FC6892336713850F014067F2`

## 2026-07-22 - V76 Root-Owned Boot/USB Gate Ready

Status: reproducible offline candidate; physical boot and USB test is the blocker

- Test no-button Rockbox, Volume Up Stock and Volume Down Boot Settings on cold boots.
- Reject any HOME chooser, visible Stock foreground or late Stock reclaim on Rockbox
  and Boot Settings routes.
- Test USB prompt, export, safe eject and `Turn off USB storage`, then repeat with cable
  unplug. Reject missing prompt, repeated relaunch, Stock foreground and long black
  pauses.
- Reconfirm OneBitMono, five sleep/centre-wake cycles, no wake Select, and three-second
  power.
- If V76 passes, freeze boot/USB routing before changing static logo or boot animation
  assets. Preserve the existing haptic release cue.

Artifact: `12_build_outputs/y2-v76-root-route/y2-v76-root-route.zip`

SHA-256: `0709F663BB6911D88D894EEA9B432B393DEAB1791CE559EDE39B1C4222C08AD1`

## 2026-07-22 - V75 Route/USB Stability Gate Ready

Status: reproducible offline candidate; physical test is the release blocker

- Test no-button=Rockbox, Volume Up=Y2 Stock and Volume Down=Boot Settings on cold
  boots, with no chooser or Stock UI on alternate routes.
- Test USB-off and cable-unplug separately. A brief branded storage restore is
  acceptable; repeated launches, Stock foreground or blank black timeouts are not.
- Reconfirm OneBitMono, five sleep/centre-wake cycles, no wake Select, and three-second
  power.
- If V75 passes, freeze route/USB behavior and create a branding-only candidate from
  the custom GIF: replace the 480x360 bootanimation frames and the static Innioasis
  logo slots in `logo.bin`, while preserving charging assets and the existing haptic.
- Then complete repeated boot/USB cycles, battery/long-sleep, rollback/recovery,
  public installer and release documentation gates.

Artifact: `12_build_outputs/y2-v75-route-handoff/y2-v75-route-handoff.zip`

SHA-256: `C5386532B8E7A0FC20E5CB1EC347985D5FF5193643511E3A27C262D46FEA26BD`

## 2026-07-19 - V66 Failed Presentation; V67 Integrated Recovery Ready

Status: V66 core function passed but clean boot/USB presentation failed; V67 reproduced
and passed 21/21

- Identified V66's unpaced sixteen-second guard loop as a new regression absent in V65.
- Removed immediate scan-service destruction so the stock cancel action can complete
  its own dialog cleanup.
- Added cooldown-limited Back only for an exact focused stock window, followed by
  Rockbox restoration.
- Preserved the stock process, Android platform services, LK, boot, system, userdata,
  Rockbox APK/native payload, power, USB, and theme/config behavior.
- Combined clean boot, clean USB return, SNAZZ3 selection, and cold-boot theme
  persistence into one V67 physical gate.
- Kept update-safe public installation, editable boot mappings, centre wake, recovery,
  battery, and long regression as explicit release work.

Artifact: `12_build_outputs/y2-v67-paced-overlay-recovery.zip`

SHA-256: `4D53BA76B2AB3A2FD4899BFA79A859624A766330A9C84575B58426C7456E6484`

Accelerated release sequence:

1. **V67 integrated route/USB/theme gate:** clean Rockbox boot and USB return, no stock
   dialogs, SNAZZ3 survives USB and a full cold boot.
2. **Release-candidate integration:** resolve any remaining top-row/black transition,
   define the non-destructive update profile, and freeze fixed safe boot mappings.
3. **Release qualification:** recovery/rollback, battery/long sleep, repeated USB and
   boot cycles, checksums, installer, documentation, and known limitations.

Build and test:
`00_project_docs/Y2_V67_PACED_OVERLAY_RECOVERY_BUILD_AND_TEST.md`.

## 2026-07-19 - V65 Passed; V66 Route Quiescence Ready

Status: V65 passed the full physical unplug gate; V66 reproduced and passed 20/20

- Accepted normal stock boot, direct Rockbox boot, playback, both volume directions,
  sleep/wake, power menu, USB export/return, normal physical unplug, and
  unplug-before-enable.
- Accepted both unplug paths with no visible stock root UI and responsive Rockbox.
- Preserved and verified 49/49 V65 evidence files before safely ejecting the SD.
- Attributed the remaining media/storage dialog to the exact stock
  `DatabaseRefreshService` after real boot completion and during USB remount.
- Recorded a separate stock Toast during remount.
- Added a bounded Rockbox-route-only sixteen-second post-boot quiescence window and
  eight-second re-arm on observed stock overlay.
- Cancelled and stopped only the exact stock database service, while preserving the
  stock process, HOME task, SystemUI, platform media provider, USB, power, audio,
  Bluetooth, FM, and storage services.
- Retained V65's Android unplug reassert and shell fallback exactly.
- Rejected package force-stop/disable, process kill, stock APK modification, platform
  service suppression, persistent package mutation, and forged boot completion.
- Recorded the brief upper-menu artifact for later display polish rather than mixing
  it into the route-quiescence safety gate.
- Reproduced three identical V66 packages and passed 20/20 validation.

Artifact: `12_build_outputs/y2-v66-route-quiescence.zip`

SHA-256: `7569277666541C141C24515917FD7AD9FBBA86E9BBE3C5C1AD72F9810B51A7A7`

Next nine builds:

1. **V66 route quiescence physical gate:** eliminate the stock scan dialog during
   Rockbox boot and USB remount while preserving stock boot, power, USB, and both
   clean-unplug paths.
2. **V67 centre-wake diagnosis and correction gate:** require device-wide, sub-second
   visible wake in stock and Rockbox with no select-through.
3. **V68 boot-mapping persistence bridge:** make No Button, Volume Down, and Volume Up
   mappings durable, update-safe, and non-locking.
4. **V69 editable boot mapping gate, critical:** prove the user can swap the no-button
   Stock/Rockbox default and assign alternate UI plus Boot Settings to volume keys.
5. **V70 update-safe install and navigation:** preserve themes/settings and map Y2
   Back/Menu from Now Playing directly to Rockbox root.
6. **V71 battery and long-sleep gate:** compare stock/Rockbox idle behavior after
   quiescence and require reliable overnight wake.
7. **V72 Rockbox compatibility polish:** resolve top-row residue and verify expected
   Y1/iPod-class theme, volume, database, shortcut, and playback behavior.
8. **V73 integrated regression and recovery:** repeat boot, USB, themes, controls,
   power, settings, update, rollback, and recovery matrices.
9. **V74 public release candidate:** freeze binaries, installer, checksums, security
   posture, recovery package, documentation, and known limitations.

Build and test:
`00_project_docs/Y2_V66_ROUTE_QUIESCENCE_BUILD_AND_TEST.md`.

## 2026-07-18 - V64 Unplug Root Cause; V65 Ready

Status: V64 USB session latch passed but shell recovery remained too late; V65
reproduced and passed 20/20

- Accepted V64 stock, Rockbox, playback, volume, power, sleep/wake, USB activity,
  export, safe disable, and Rockbox-return behavior.
- Rejected physical unplug because stock `MainActivity` remained visible for about one
  second.
- Proved the V64 latch and disconnect re-arm worked.
- Attributed the remaining flash to stock `BaseReceiver.toHome()` handling
  `BATTERY_CHANGED` before the kernel-state shell guard can execute.
- Rejected stock APK replacement because its private platform signing key is
  unavailable.
- Retained the earlier prohibition on package force-stop/disable and whole stock
  process termination.
- Added four bounded Android-side Rockbox task reasserts over 350 ms, with route,
  launch-authority, and screen-on checks.
- Kept the V64 shell guard as fallback.
- Preserved 161/161 V64 evidence files and safely ejected the SD before V65 work.
- Reproduced the complete V65 package and passed 20/20 validation.

Artifact: `12_build_outputs/y2-v65-android-unplug-reassert.zip`

SHA-256: `BE5AE3678FDE195ED6BD7396DF68F85F6A586AC1A7928DAB266BE7FC8E54D42C`

Next ten builds:

1. **V65 Android unplug reassert:** eliminate visible stock after normal physical
   disconnect and unplug-before-enable while preserving USB, sleep, and stock boot.
2. **V66 route quiescence and popup gate:** after real boot completion, suppress only
   unnecessary stock launcher/database foreground work and media/storage dialogs.
3. **V67 centre-wake diagnosis and correction gate:** require device-wide, sub-second
   visible wake in stock and Rockbox with no select-through.
4. **V68 boot-mapping persistence bridge:** make No Button, Volume Down, and Volume Up
   mappings durable, update-safe, and non-locking.
5. **V69 editable boot mapping gate, critical:** prove the user can swap the no-button
   Stock/Rockbox default and assign alternate UI plus Boot Settings to volume keys.
6. **V70 update-safe install and navigation:** preserve themes/settings and map Y2
   Back/Menu from Now Playing directly to Rockbox root.
7. **V71 battery and long-sleep gate:** compare stock/Rockbox idle behavior after
   quiescence and require reliable overnight wake.
8. **V72 Rockbox compatibility polish:** resolve top-row residue and verify expected
   Y1/iPod-class theme, volume, database, shortcut, and playback behavior.
9. **V73 integrated regression and recovery:** repeat boot, USB, themes, controls,
   power, settings, update, rollback, and recovery matrices.
10. **V74 public release candidate:** freeze binaries, installer, checksums, security
    posture, recovery package, documentation, and known limitations.

Tomorrow handoff:
`00_project_docs/Y2_SESSION_HANDOFF_20260718_END_OF_DAY_V65_READY.md`.

## 2026-07-18 - V63 Debrief; V64 USB Session Latch Ready

Status: V63 core playback/volume/USB passed; clean disconnect return failed; 56/56
evidence files verified; V64 reproduced and passed 20/20

- Accepted no-button stock boot, Volume Down Rockbox routing, playback, both volume
  directions, normal sleep/wake, the three-second power menu, and usable USB storage.
- Rejected V63's clean-return gate because stock HOME was briefly visible after both
  normal physical disconnect and unplug-before-enable.
- Confirmed MacClassic was expected because the controlled baseline/full-package
  sequence left no `config.cfg` or OneBit resources for first Rockbox startup.
- Recorded that the scatter does not download FAT directly; public updates must avoid
  the destructive baseline process and preserve both user storage and Android app state.
- Kept the media-scan and storage-change dialogs as known current stock activity, not
  accepted release behavior.
- Added a V64 USB-session latch that survives activity close and starts a fresh bounded
  guard at physical cable disconnect.
- Extended early diagnostics from ten to twenty minutes.
- Preserved V63 LK, boot, system, userdata, Rockbox payload, recovery kernel/init,
  USB launcher, boot-completion bridge, and sleep policy.
- Reproduced three identical V64 packages and passed 20/20 validation.

Artifact: `12_build_outputs/y2-v64-usb-session-latch.zip`

SHA-256: `9AFB5AED2C61DA2871B8C5622BC6CA00509326189844D2BAB241195CD12F0443`

Revised next ten builds:

1. **V64 USB session disconnect gate:** cover delayed physical disconnect and
   unplug-before-enable without visible stock HOME.
2. **V65 route quiescence and popup gate:** after real boot completion, suppress only
   unnecessary stock launcher/database foreground work and its media/storage dialogs.
3. **V66 device-wide centre-wake diagnostics:** isolate Android input/power-policy
   latency in both stock and Rockbox routes and identify select-through.
4. **V67 centre-wake correction:** target one deliberate press, sub-second visible
   wake, both routes, and no accidental selection.
5. **V68 boot-settings persistence contract:** define durable, update-safe No Button,
   Volume Down, and Volume Up mappings with a non-lockout invariant.
6. **V69 editable boot mapping gate:** critical end-to-end UI and LK proof that users
   can choose the default UI and assign the alternate UI plus Boot Settings.
7. **V70 update-safe install and Rockbox navigation:** preserve themes/settings in the
   public update profile and map the Y2 Back/Menu control from Now Playing to root.
8. **V71 battery and long-sleep gate:** compare stock and Rockbox idle/sleep behavior
   after quiescence and require reliable overnight wake.
9. **V72 integrated regression and recovery gate:** repeat boot, playback, controls,
   USB, themes, settings, power, update, rollback, and recovery tests.
10. **V73 public release candidate:** freeze binaries, security posture, installer,
    checksums, recovery package, documentation, and known limitations.

Restart handoff:
`00_project_docs/Y2_SESSION_HANDOFF_20260718_V64_USB_SESSION_LATCH.md`.

## 2026-07-18 - V62 Theme Gate Passed; V63 USB Return Hardening Ready

Status: V62 theme workflow passed; 108/108 evidence files verified; V63 reproduced and
passed 21/21

- Accepted USB export, complete OneBit_OLED transfer, theme selection, and cold-boot
  persistence.
- Accepted Rockbox sleep/wake and the three-second power menu.
- Confirmed OneBit's large Home, graphical battery, and menu are intentional 480x360
  theme content.
- Classified the tiny duplicate Rockbox/percentage text as separate skin/framebuffer
  residue because OneBit does not define it.
- Recorded that OneBit volume feedback exists on Now Playing, not the root menu;
  audible volume remains a V63 physical gate.
- Measured the delayed post-USB stock `MainActivity` interval at about 0.760 seconds.
- Preserved 108 evidence files with 108/108 matching source/copy hashes.
- Added an eight-second rapid foreground window after each USB activity closes, then
  returns to the existing one-second idle cadence.
- Kept all stock processes and V62 boot, sleep, USB activity, LK, boot, system, and
  native Rockbox behavior.
- Reproduced three identical complete V63 packages and passed 21/21 validation.

Artifact: `12_build_outputs/y2-v63-usb-return-hardening.zip`

SHA-256: `58185E7D80330130E684713151DFC51AF6339F03ABA4E8E50EA7195D09F20359`

Next: flash V63, prove volume during playback, then prove normal and cancel/unplug USB
returns without any visible stock root interval.

Restart handoff:
`00_project_docs/Y2_SESSION_HANDOFF_20260718_V63_USB_RETURN_HARDENING.md`.

## 2026-07-18 - V61 USB Gate Passed; V62 Theme Round Trip Ready

Status: V61 USB export/return passed; 53/53 evidence files preserved; V62 reproduced
and passed 18/18

- Accepted V61 stock, Rockbox boot/return, sleep/wake, power menu, persistent USB
  storage activity, both Windows volumes, remount, and Rockbox return.
- Measured Centre wake at 2.199 seconds from raw key down to screen-on; visible result
  remained about three seconds.
- Confirmed upper-right startup marks are not Rockbox status information because both
  status-bar modes are disabled.
- Measured post-disconnect stock `MainActivity` exposure at about 1.2 seconds and kept
  its correction in V63.
- Preserved 53 evidence files and 44,326,437 bytes with 53/53 matching hashes.
- Built V62 as exact V61 behavior with only recovery diagnostic identity changed.
- Selected the external, non-bundled OneBit_OLED theme as the controlled USB payload.
- Reproduced three identical complete V62 packages and passed 18/18 validation.

Artifact: `12_build_outputs/y2-v62-usb-theme-roundtrip.zip`

SHA-256: `B71FD137477BDA7384F68D19700FF027BF379B79FBB26D3ADE31EC397393EBAE`

Next: flash V62, copy the complete OneBit_OLED `.rockbox` tree to exported internal
storage, safely return, load it, and prove theme persistence across a cold Volume Down
boot.

Restart handoff:
`00_project_docs/Y2_SESSION_HANDOFF_20260718_V62_USB_THEME_ROUNDTRIP.md`.

## 2026-07-18 - V60 Debrief; V61 USB Activity Handoff Ready

Status: V60 USB failure attributed to foreground-guard policy; V61 reproduced and
passed 20/20

- Accepted V60 stock, Rockbox boot/return, sleep/wake, power menu, and centre wake.
- Recorded centre wake as functional but too slow: roughly four seconds visible.
- Rejected a Rockbox-crash interpretation of the startup stock flash.
- Proved the deliberate HOME-idle bridge completed Android boot and resumed the same
  Rockbox process.
- Proved both USB attempts successfully launched SystemUI `UsbStorageActivity`.
- Proved the V60 steady guard displaced that activity one cycle later.
- Preserved 55 evidence files and 51,942,147 bytes with 55/55 matching hashes.
- Added a V61 guard exemption for focused USB storage only while USB is connected.
- Kept LK, boot, system, APK/native payload, recovery kernel, init/environment, and
  USB-launcher exact V60.
- Reproduced V61 across three complete builds and passed 20/20 validation.

Artifact: `12_build_outputs/y2-v61-usb-activity-handoff.zip`

SHA-256: `226F8CBAA1D0999502E4EA78B096350F34F50F343AB8A6A5A5B66DE57848C9BA`

Revised development sequence:

1. **V61 USB activity handoff:** keep the USB screen foreground and prove one export
   and automatic Rockbox return.
2. **V62 USB theme installation:** copy one complete `.rockbox` theme tree, safely
   return, load it, and prove reboot persistence.
3. **V63 USB return hardening:** cover cancel, unplug-before-enable, safe eject,
   repeated connection, and no-stuck-volume cases.
4. **V64 route quiescence/battery gate:** after real boot completion, suppress only
   unnecessary stock launcher/database work and measure idle/sleep behaviour; retain
   Android platform services and avoid package force-stop/disable.
5. **V65 centre-wake latency diagnostics:** isolate the 2.2-2.6 second raw-event to
   Android-wake delay and check select-through.
6. **V66 centre-wake latency correction:** target a single deliberate press with
   sub-second visible wake and no accidental Rockbox activation.
7. **V67 Boot Settings persistence contract:** reduce settings to No Button, Volume
   Down, and Volume Up; make No Button choose Rockbox or Stock.
8. **V68 volume-route mapping bridge:** make the two proven LK volume routes consume
   durable saved actions; no front-button detection work.
9. **V69 editable boot mapping gate:** critical physical proof that Boot Settings can
   swap the no-button default and assign the other UI plus Boot Settings to the volume
   keys without creating a lockout.
10. **V70 integrated release candidate:** combine USB/themes, route quiescence, centre
    wake, and editable volume-only boot settings before Bluetooth/Wi-Fi/FM expansion.

Removed from scope:

- MENU, Centre, Left, Right, and Play/Pause boot-time detection;
- Rockbox-facing `Switch to Stock` and `Boot Settings` actions;
- the former V64 in-session escape hatch;
- the former V68 front-button probe.

Final boot interaction is power-cycle based. No button launches the user's preferred
UI. One volume key launches the alternate UI, and the other launches Boot Settings.

## 2026-07-18 - V59 Power Gate Passed; V60 USB Gate Ready

Status: V59 passed stock, Rockbox route, boot completion, sleep/wake, and power-menu
checks; 53/53 evidence files preserved; V60 reproduced and passed 18/18

- Accepted V59 as the first clean Rockbox sleep/wake pass.
- Preserved 53 SD evidence files and 18,797,301 bytes with 53/53 matching hashes.
- Proved the bridge completed with real `sys.boot_completed=1`.
- Proved no explicit stock-HOME fallback was needed.
- Proved Rockbox was already foreground after boot completion.
- Proved real Android sleep with `mWakefulness=Asleep` and `mScreenOn=false`.
- Classified media-scan and storage-changed popups as normal preserved stock activity.
- Kept V60 behavior identical to the passing V59 behavior.
- Changed only V60 recovery script identity/debug namespace for isolated USB-gate logs.
- Kept LK, boot, system, APK/native payload, recovery kernel, recovery init,
  environment, and USB guard exact V59.
- Reproduced the complete V60 ZIP across three builds.
- Passed 18/18 focused checks plus generic Y2/official/SP Flash validation.

Artifact: `12_build_outputs/y2-v60-rockbox-usb-gate.zip`

SHA-256: `004EFAEF8A2774422A30751E193776A09AAD45E89EBF5AC51B06AA2618E208B2`

Next:

1. Restore and pass official stock.
2. Reinstall the SD.
3. Flash only the complete V60 ZIP through manual Download Only.
4. Pass the full no-button V60 stock gate.
5. Cold-boot Volume Down once without USB.
6. Require automatic Rockbox return after the stock bridge.
7. Confirm one short sleep/wake cycle still works.
8. Run exactly one Rockbox USB export/return cycle.
9. Power off and preserve `Y2_V60_DEBUG`; do not retry a failure.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260718_V60_USB_GATE.md`.

## 2026-07-17 - V58 Power Gate Proven; V59 Ready

Status: V58 stock and interactive Rockbox passed; Android boot completion was blocked;
48/48 evidence files preserved; V59 reproduced and passed 41/41

- Accepted V58's early foreground correction: Rockbox remained usable and the operator
  selected SNAZZ3.
- Proved Rockbox framebuffer/native main health and rejected crash, ANR, low-memory,
  and persistent-wake-lock theories.
- Counted six short-power requests reaching `goToSleepNoUpdateLocked()`.
- Proved every request was rejected while `mBootCompleted=false`.
- Proved Activity Manager stayed `mBooting=true`, user 0 stayed `BOOTING`, and
  `sys.boot_completed` stayed empty.
- Identified the exact cause: V58 killed stock HOME before its HOME activity could
  report idle; Rockbox was in a separate application task.
- Preserved 48 SD files and 11,948,973 bytes with 48/48 matching hashes.
- Safely ejected the expected FAT32 removable SD and confirmed `D:` absent.
- Kept every V58 firmware member except recovery exact.
- Changed only the route, guard, and early-diagnostic recovery scripts.
- Replaced all stock-process kills with exact observation and preservation.
- Added one bounded natural HOME-idle bridge and one exact, single-use bounded fallback.
- Returns Rockbox when real `sys.boot_completed=1` appears; never forges the property.
- Added a sleep-aware steady guard that holds all target starts unless power is awake
  and the screen is on.
- Added dedicated boot bridge, Activity Manager boot, PowerManager gate, focus,
  process, command-result, and sleep-hold diagnostics.
- Reproduced the complete ZIP across three builds.
- Passed 41/41 dedicated checks plus generic Y2/official/SP Flash validation.

Artifact: `12_build_outputs/y2-v59-boot-completion-bridge.zip`

SHA-256: `CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB`

Next:

1. Restore and pass official stock.
2. Reinstall the safely ejected SD.
3. Flash only the complete V59 ZIP through manual Download Only.
4. Pass the full no-button V59 stock gate.
5. Only if stock passes, cold-boot Volume Down once without USB.
6. Do not press keys during the expected bounded HOME-idle bridge.
7. Require automatic return to Rockbox and 30 seconds of responsiveness.
8. Test three controlled sleep/wake cycles before USB.
9. Power off and preserve `Y2_V59_DEBUG`; do not retry a failure.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260717_V59.md`.

## 2026-07-17 - V57 Inline Window Miss; V58 Ready

Status: V57 stock passed and route-side Rockbox focus was proved; stock won the
sub-second handoff; 48/48 evidence files preserved; V58 reproduced and passed 38/38

- Proved the output-validated V57 route created RockboxActivity.
- Proved the route process saw Rockbox focused at uptime 19.43 seconds.
- Measured stock MainActivity request 586 ms after RockboxActivity creation.
- Measured RockboxActivity resumed for 91 ms before pause.
- Proved the separate guard noticed its signal roughly 620 ms too late.
- Rejected a crash theory; RockboxService, framebuffer, and native main remained healthy.
- Preserved 48 SD files and 54,352,390 bytes with 48/48 matching hashes.
- Safely ejected the expected removable SD and confirmed `D:` absent.
- Kept every V57 firmware member except recovery exact.
- Changed only the route, foreground-guard, and early-diagnostic recovery scripts.
- Moved exact process-only action into the route's existing same-snapshot target proof.
- Requires both selected target package and activity class before any stock action.
- Logs proof, exact PID/name, kill result, reassert output, and post-action state.
- Retains the independent guard plus all bounded deep diagnostics.
- Performs no cleanup without validated delivery and positive target proof.
- Reproduced the complete ZIP across three builds.
- Passed 38/38 dedicated checks plus generic Y2/official/SP Flash validation.

Artifact: `12_build_outputs/y2-v58-inline-focus-takeover.zip`

SHA-256: `E9EAB2FDD8945E7D5CCF4A9C63DCB51976291EB95E3CBEEC03C72A5EA67BC662`

Next:

1. Restore and pass official stock.
2. Reinstall the safely ejected SD.
3. Flash only the complete V58 ZIP through manual Download Only.
4. Pass the full no-button V58 stock gate.
5. Only if stock passes, cold-boot Volume Down once without USB.
6. If Rockbox remains visible, check responsiveness/stability for 30 seconds only.
7. Power off and preserve `Y2_V58_DEBUG`; do not retry a failure.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260717_V58.md`.

## 2026-07-17 - V56 Foreground Reclaim; V57 Ready

Status: V56 stock passed and made Rockbox visible; stock reclaimed focus; 36/36 evidence
files preserved; V57 reproduced and passed 35/35

- Proved V56 fixed the V55 route-client failure.
- Proved RockboxActivity started, resumed, gained focus, and was displayed.
- Rejected a crash theory: Rockbox remained alive and entered native-main/framebuffer
  setup after stock reclaimed the screen.
- Identified stock SplashActivity starting MainActivity 499 ms after Rockbox display.
- Identified the V56 guard's unavailable `head`, shorthand-only component match, and
  too-coarse one-second-only proof cadence.
- Preserved 36 SD files and 4,663,114 bytes with 36/36 matching hashes.
- Safely ejected the removable SD and confirmed `D:\` inaccessible.
- Kept every V56 firmware member except recovery exact.
- Changed only the route, foreground-guard, and early-diagnostic recovery scripts.
- Added a current-boot, output-validated dispatch signal.
- Added a bounded rapid proof sweep across Activity Manager and Window Manager.
- Requires both package and activity class proof before exact process-only stock
  cleanup.
- Removed every `head`, `cut`, and `expr` invocation.
- Added Activity Manager events-buffer and recovery-command availability evidence.
- Retained all bounded V56 evidence and fail-safe behavior.
- Reproduced the complete ZIP across three builds and explicitly matched all 15 members.
- Passed 35/35 dedicated checks plus the generic complete-package shape validation.

Artifact: `12_build_outputs/y2-v57-focus-proof-guard.zip`

SHA-256: `BFCB33BB733A618278F8CC9CC16FEEB72EADE9A74E608E2EE7DBEAB6C694593A`

Next:

1. Restore and pass official stock.
2. Reinstall the safely ejected SD.
3. Flash only the complete V57 ZIP through manual Download Only.
4. Pass the full no-button V57 stock gate.
5. Only if stock passes, cold-boot Volume Down once without USB.
6. If Rockbox remains visible, check responsiveness/stability for 20 seconds only.
7. Power off and preserve `Y2_V57_DEBUG`; do not retry a failure.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260717_V57.md`.

## 2026-07-17 - V55 BOOTCLASSPATH Failure; V56 Ready

Status: V55 stock passed; Volume Down route failed before Activity Manager; 132/132 SD
files preserved; V56 reproduced and passed 30/30

- Proved V55 reached native package/activity services, registered route receiver, and
  primary-storage mount.
- Counted 72 `JNI_CreateJavaVM failed` events and zero Activity Manager route
  broadcasts.
- Identified the exact early-service environment failure: Dalvik saw only `am.jar`
  because Android `BOOTCLASSPATH` was absent.
- Identified the independent `expr` counter failure that made five intended attempts
  unbounded.
- Preserved 132 SD files, 38,904,040 bytes, with 132/132 matching SHA-256 comparisons.
- Safely ejected the removable SD and confirmed `D:\` inaccessible.
- Kept every V55 firmware member except recovery exact.
- Changed only the recovery route, foreground-guard, and early-diagnostic scripts.
- Restored the exact recovery `init.environ.rc` BOOTCLASSPATH before Java clients.
- Dispatches on registered-receiver readiness, with two bounded early attempts and one
  bounded boot-complete fallback.
- Validates `Broadcasting:` plus `Broadcast completed:` instead of trusting wrapper
  exit code 0.
- Replaced all affected `expr` counters with shell built-in arithmetic.
- Added bounded/staged environment, focus, route, marker, process, storage, memory,
  dmesg, input, and logcat evidence.
- Reproduced the complete ZIP and all 15 member hashes exactly.
- Passed 30/30 dedicated checks plus the generic complete-package shape dry run.

Artifact: `12_build_outputs/y2-v56-bootclasspath-bounded-route.zip`

SHA-256: `4A2AFE83305C48666061B57DF2FF739BFEC705293C56360CB99E0C040D4089B7`

Next:

1. Finish restoring official stock and confirm its controlled baseline.
2. Reinstall the safely ejected SD.
3. Flash only the validated complete V56 ZIP through manual Download Only.
4. Repeat the complete no-button stock gate.
5. Only if stock passes, cold-boot Volume Down once without USB.
6. Stop at the first stock UI, popup, loop, or instability and preserve
   `Y2_V56_DEBUG` plus inherited V55/V54 evidence.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260717_V56.md`.

## 2026-07-17 - V54 Native-Readiness Failure; V55 Recovery Fix

Status: V54 stock passed; Volume Down selected Rockbox ramdisk but never dispatched;
evidence preserved; V55 reproduced and passed 20/20

- Accepted the complete V54 no-button stock gate.
- Preserved 94 V54 SD files with 94/94 matching SHA-256 comparisons.
- Proved LK/recovery selection and `post-fs-data` service startup were correct.
- Rejected V54's early Java `pm path` readiness loop after repeated
  `JNI_CreateJavaVM failed` events and no `FIRMWARE_ROUTE` delivery.
- Confirmed the foreground guard failed safe: Rockbox never became foreground and stock
  was never killed.
- Constrained V55 to one failed component: the route script inside `recovery.img`.
- Keep exact V54 LK, boot, system/APK, normal stock path, kernels, guard, diagnostics,
  and every non-recovery member.
- Replace `pm` readiness with native package/activity/storage checks and immediate
  pre/post-broadcast SD evidence under `Y2_V55_DEBUG`.
- Measured only about 450 ms from V54's primary-storage mount to stock HOME start and
  added tight shell-built-in `/proc/mounts` polling after native receiver readiness.
- Reproduced the final V55 ZIP and all 15 output members byte-for-byte.
- Passed 20/20 dedicated checks and the generic complete-Y2-package validation.

Artifact: `12_build_outputs/y2-v55-native-readiness-route.zip`

SHA-256: `8B9F6CCA32820A4C402FEC990BC69E0CCA81EC4B43F9CB6F0DB5A54A916A555A`

Next:

1. Restore official stock and pass its complete baseline.
2. Flash only the validated complete V55 ZIP through manual Download Only.
3. Repeat the full no-button stock gate.
4. Only if stock passes, cold-boot Volume Down once without USB.
5. Stop at the first visible stock UI, popup, loop, or instability and preserve both
   `Y2_V55_DEBUG` and inherited V54 guard/early evidence.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260717_V55.md`.

## 2026-07-17 - V53 Guard Pass; V54 Pre-HOME Route Ready

Status: V53 loop fixed but visible stock handoff rejected; V54 reproducible and 25/25
validated

- Accepted V53's foreground-only guard correction: one safe stock cleanup after Rockbox
  foreground and no relaunch loop.
- Confirmed Rockbox reached the healthy-20-second marker without rapid failures.
- Preserved complete V53 early and bounded sessions directly from removable SD.
- Measured stock splash focus about five seconds before V53's boot-complete route.
- Moved only alternate Settings/Rockbox dispatch and guard triggers to `post-fs-data`.
- Kept the normal no-key stock trigger and zero-HOME behavior unchanged.
- Reproduced the V54 APK, system image, and complete ZIP byte-for-byte.
- Passed 25/25 structural/safety checks and generic complete-package validation.

Artifact: `12_build_outputs/y2-v54-prehome-route.zip`

SHA-256: `3315591077496075BE65C60428953D2235A978C8CA0787EA93D7853FE27A26FF`

Next:

1. Reinstall the preserved SD and flash the complete V54 ZIP through Download Only.
2. Boot with no key and repeat the complete stock gate.
3. Only if stock passes, power off and cold-boot Volume Down without USB.
4. If any stock UI appears, Rockbox is unstable, or a loop occurs, power off immediately.
5. Preserve `Y2_V54_DEBUG` from the removable SD. Defer sleep/wake expansion, Rockbox
   USB, Settings, and FASTBOOT.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260717_V54.md`.

## 2026-07-17 - V52 Cause Physically Confirmed; Full-Archive Recovery Gate

Status: evidence secured; exact official-stock full ZIP reproduced; ready for the stock
recovery gate

- Used the proven root ADB route to preserve 38 V52 files before any new flash.
- Confirmed 256 successful kills of newly relaunched `com.innioasis.y2` processes over
  the failed Volume Down attempt.
- Accepted the ADB capture in place of unfamiliar partition-level readback.
- Built the complete 13-member official stock ZIP from two matching local extracts.
- Reproduced its complete ZIP SHA-256 and passed ZIP CRC/member-hash verification.
- Re-ran V53 validation: 25/25 passed with its original complete-ZIP hash unchanged.

Official stock artifact:
`12_build_outputs/y2-official-stock-v3.1.7-20260601-full.zip`

SHA-256: `AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306`

Next:

1. Flash the complete official-stock ZIP through the same proven Download Only workflow.
2. Boot with no key and pass stock UI, idle timeout, three sleep/wake cycles, long-power
   menu, USB storage, and post-unplug power behavior.
3. Power off and flash the complete V53 ZIP through the same workflow.
4. Repeat the complete no-key stock gate.
5. Only if it passes, power off and cold-boot Volume Down without USB.
6. Confirm Rockbox is stable, power off immediately, and preserve `Y2_V53_DEBUG` from
   the removable SD. Defer sleep/wake expansion, Rockbox USB, Settings, and FASTBOOT.

## 2026-07-16 - V52 Alternate Route Rejected; V53 SD-First Guard Ready

Status: V52 stock passed but Volume Down looped at the Innioasis startup/logo; V53 is
reproducible and passes 25/25 structural checks; preserve powered-off V52 state first

- Stopped V52 at the first alternate-route failure without testing another route or USB.
- Confirmed the removable SD has no V52 capture; its old V35/V36 evidence is untouched.
- Staged a powered-off, read-only USRDATA capture and extraction workflow for possible
  `/data/local/tmp/Y2_V52_DEBUG` evidence.
- Corrected the zero-HOME/early-kill conflict by starting the selected route first and
  making the guard wait for verified target foreground before stock cleanup.
- Added `post-fs-data` diagnostics to stock, Settings, and Rockbox init paths.
- Added immediate first-mount copies and direct app-marker writes to removable
  `/storage/sdcard1`.
- Reproduced the V53 APK, system, boot, recovery, and complete ZIP byte-for-byte.
- Passed 25/25 dedicated checks and the generic complete Y2 package validator.

Artifact: `12_build_outputs/y2-v53-sd-first-route-guard.zip`

SHA-256: `4C09329273F2F74666275F8396CD5C475B3BE70B2A524071FC38F1A848F05F87`

Next:

1. Finish or explicitly waive the powered-off V52 USRDATA readback. Do not boot Android,
   mount normal USB storage, use ADB, or flash before that decision.
2. Restore official stock with the removable SD installed and pass UI, idle timeout,
   three sleep/wake cycles, power menu, USB, and post-unplug power tests.
3. Flash V53 only through manual full-ZIP Download Only and repeat the complete no-key
   stock gate.
4. Only if stock passes, cold-boot Volume Down without USB and confirm stable Rockbox.
5. Stop immediately and preserve `Y2_V53_DEBUG`; defer sleep/wake expansion, Rockbox USB,
   Boot Settings, and FASTBOOT until the route-launch correction is proven.

## 2026-07-16 - V52 Observable Rockbox Route Ready after V51 Stock Pass

Status: V51 cleared normal stock UI/power/USB; V52 is reproducible and fully validated;
the current untouched-stock baseline remains the physical prerequisite

- Accepted V51's no-HOME behavior for the normal stock route: UI, idle timeout,
  sleep/wake, long-power menu, USB on the second connection, and post-USB/unplugged power
  all passed.
- Preserved that no-HOME behavior in V52.
- Restored the exact verified V42/V44 LK, boot-route, recovery-route, process-only guard,
  and Rockbox USB-observer components.
- Added 20 minutes of internal logging, continuous Android/input capture, regular power,
  foreground-app, USB, process and mount samples, deeper timed snapshots, and repeated
  SD/internal-storage copies.
- Rebuilt APK, system, boot, recovery, and full ZIP with identical hashes.
- Passed 34/34 V52 checks and the generic Y2 package validator.

Artifact: `12_build_outputs/y2-v52-observable-routes.zip`

SHA-256: `FB678C063B942F8F6EAC3A3F92D30A2A715E42E8B0DA87D87709BC17F18A1716`

Next:

1. Finish the current official-stock baseline with the SD installed.
2. Flash V52 only through manual full-ZIP Download Only and run its no-button stock gate.
3. If and only if stock fully passes, cold-boot Volume Down into Rockbox and test three
   short-power sleep/wake cycles without connecting USB.
4. Power off, return to stock with no held key, and recheck stock UI/power.
5. Stop and preserve `Y2_V52_DEBUG`; defer Boot Settings, Rockbox USB, and FASTBOOT.

## 2026-07-16 - V51 Stock-HOME Control Ready

Status: V50 resident-HOME correction failed; V51 reproducible and fully validated;
restore/re-prove official stock before the normal-route control

- V50 reached stock only after a black/top-right intermediate surface, then failed
  short-power sleep/wake.
- Restored the exact compiled V42 firmware HOME activity in V51.
- Removed only its manifest HOME filter, so it remains installed but cannot be Android's
  HOME target.
- Kept exact V42 boot, all other compiled V42 classes, and all 42 V42 native libraries.
- Kept official LK, recovery, scatter, and all other non-boot/system firmware files.
- Rebuilt the APK, system image, and complete ZIP twice with identical hashes.
- Passed 25/25 dedicated checks and the generic Y2 package validator.

Artifact: `12_build_outputs/y2-v51-full-stock-v42-boot-no-firmware-home.zip`

SHA-256: `C9B217C45A078E0C78F5EFCCE2F6C221C4B510108AB2210684FAE89B17AD7055`

Next:

1. Keep the removable SD installed.
2. Restore official stock and pass UI readiness, timeout, repeated sleep/wake, long-power,
   USB, and post-USB/unplugged sleep/wake.
3. Flash V51 only through the proven manual full-ZIP Download Only workflow.
4. Run normal no-button stock only; explicitly note whether the black/top-right handoff
   artifact is gone.
5. Stop at the first failure. Do not test Rockbox, Boot Settings, FASTBOOT, or another
   boot route.

## 2026-07-16 - V50 Resident-HOME Correction Rejected

Status: stock UI eventually loaded, but the critical sleep/wake fault remained

- A black screen with upper-right artifacts appeared before media scan and language
  selection handed off to the stock root UI.
- Short-power sleep/wake still failed.
- No USB or alternate route was tested.
- Keeping the priority-1000 HOME activity resident did not fix the pairwise fault.

Next: test normal stock with the Rockbox firmware HOME intent filter absent while
preserving exact V42 boot, compiled HOME code, and native libraries.

## 2026-07-16 - V50 Resident-HOME Corrective Gate Ready

Status: reproducible build and offline validation complete; official-stock baseline is
the next physical prerequisite

- Built the complete V50 ZIP with exact V42 boot, corrected V42-derived system, and
  exact official LK/recovery/all other files.
- Removed only the compiled stock-path HOME `finish()` behavior; marker names are unique.
- Proved all other compiled classes and all 42 native libraries are exact V42.
- Rebuilt APK, sparse system, and complete ZIP twice with identical hashes.
- Passed 26/26 dedicated checks and the generic firmware-shape validator.

Next:

1. Reinstall the SD in the powered-off Y2.
2. Restore official stock and pass the complete factory UI/power/USB baseline.
3. Flash the complete V50 ZIP with the proven manual Download Only workflow.
4. Run normal no-button stock only and stop at the first failure.
5. If the complete stock gate passes, preserve evidence before deciding whether to test
   any held-button or Rockbox route.

## 2026-07-16 - V49 SD Evidence Audit Complete; Prepare Resident-HOME Correction

Status: no fresh V49 marker; controlled physical boundary remains confirmed; corrective
build is now the next step

- Inspected the powered-off SD without changing it.
- Matched every stock session under `D:\Y2_V36_DEBUG` byte-for-byte to archived V36-V38
  evidence; there is no fresh V49 session to preserve.
- Completed the boot/system interaction audit. The leading mechanism is the V42 boot
  `stock` property activating the V42 system's high-priority HOME activity, which starts
  stock and then finishes, permitting repeated HOME resolution and stock-task relaunch.

Next:

1. Keep the stock-route HOME shield resident behind the stock task instead of finishing
   it after a successful stock launch.
2. Preserve exact V42 boot, official LK/recovery, and the proven native Rockbox payload.
3. Validate the complete corrective ZIP offline and reproducibly.
4. Restore and re-prove official stock before its normal no-button stock-only test.

## 2026-07-16 - V49 Boot+System Boundary Confirmed with SD

Status: controlled reproduction complete; SD inspection found no fresh session; correct
the boot-published stock route/high-priority HOME interaction

Completed:

- Installed the removable SD before the controlled repeat.
- Restored official stock and passed the complete factory baseline.
- Reflashed the identical verified V49 ZIP.
- Reproduced the stock UI problem and broken short-power sleep/wake.
- Stopped before USB or an alternate route.

Conclusion: exact V42 boot+system is sufficient with official LK/recovery and all other
files official. The first no-SD result was not caused solely by the missing card.

Next:

1. Correct the stock HOME lifecycle at the smallest boundary; do not change LK,
   recovery, native Rockbox payloads, or alternate-route selection.
2. Restore/re-prove official stock before the corrective package is physically tested.

## 2026-07-16 - Repeat V49 with SD Installed

Status: the first V49 failure used a different storage condition; restore stock and
repeat the identical image with the removable SD installed throughout

Resolved: the controlled SD-installed repeat reproduced the same failure after a fully
passing official-stock baseline.

Correction:

- The failed V49 run did not have the removable SD installed.
- SD absence changes mount/broadcast/USB timing observed by V42 system components.
- The failure remains suspicious and consistent with the boot+system hypothesis, but is
  not a controlled comparison to the prior passing tests.
- The HOME-shield relaunch loop remains an offline hypothesis rather than confirmed root
  cause.

Next:

1. Power off V49.
2. Install the removable SD before flashing or booting.
3. Restore official stock and re-prove UI readiness, timeout, sleep/wake, long-power,
   USB, and post-USB/unplugged sleep/wake with the SD present.
4. Reflash the identical verified V49 ZIP; do not build a new package.
5. Repeat only the normal no-button stock gate and stop at the first failure.

## 2026-07-16 - V49 Proves V42 Boot+System Interaction Failure

Status: provisional observation; the removable SD was absent and a controlled repeat is
required before accepting the boot+system interaction as physically proven

Observed:

- V49 took longer than normal to reach stock UI.
- Short-power sleep/wake was broken once stock appeared.
- Testing stopped before USB or any alternate boot route.

Provisional conclusion: the exact V42 boot+system pair is the leading explanation, but
the absent removable SD makes this run non-equivalent to the intended control condition.
Do not treat LK/recovery as physically excluded until the identical V49 image fails again
after a passing stock baseline with SD installed.

Next:

1. Restore/re-prove official stock with SD installed.
2. Reflash and repeat the identical V49 stock-only gate with SD installed.
3. Only if the failure reproduces, accept the pairwise boundary and continue the
   boot-init/system interaction correction.

## 2026-07-16 - V49 Boot+System Pair Ready after Stock Baseline

Status: exact V42 boot+system are the only official deltas; 16/16 dedicated checks,
generic validation, and reproducibility pass

The required post-V48 official-stock recovery baseline has now passed. V49 is cleared
for the normal no-button stock-only gate.

Completed:

- Built V49 with exact verified V42 `boot.img` and `system.img`.
- Kept LK, recovery, and all other package files exact official stock.
- Verified boot and expanded sparse system fit their official partitions.
- Passed 16/16 dedicated checks and the generic full-package validator.
- Produced two byte-identical builds with SHA-256
  `0E6A6E1EF26F113BB87DE033572566604DBC30DFC662AAB59BDD1254CE818953`.

Next:

1. Restore official stock after V48 and re-prove the complete factory baseline.
2. Only then flash V49 through the proven full-ZIP manual `Download Only` workflow.
3. Run only normal no-button stock UI readiness, timeout, three sleep/wake cycles,
   long-power menu, USB on/off, and post-USB/unplugged sleep/wake.
4. Stop at the first failure; do not run Rockbox or another boot route.

## 2026-07-16 - V48 Passed; V42 Boot+System Pair Next

Status: V42 LK only passed every normal-stock gate; build the pairwise V42 boot+system
package with official LK/recovery

Completed:

- Passed normal stock UI readiness on V48.
- Passed idle timeout, three sleep/wake cycles, and the long-power menu.
- Passed stock USB on/off and sleep/wake after USB and after unplugging.
- Did not run any alternate route.
- Cleared exact V42 LK as a sufficient cause against all other official images.

Next:

1. Build V49 with exact V42 `boot.img` and `system.img`; keep LK, recovery, and every
   other required file exact official stock.
2. Restore/re-prove the complete official-stock factory baseline before V49.
3. Run only the same normal no-button UI, timeout, power, USB, and post-USB gate.
4. Stop at the first failure and do not test alternate boot routes.

## 2026-07-16 - V48 Full-Package LK Isolation Ready after Stock Baseline

Status: exact V42 LK is the only official-stock delta; 13/13 dedicated checks, generic
validation, and reproducibility pass; official recovery baseline required first

The required post-V47 official-stock recovery baseline has now passed. V48 is cleared
for the normal no-button stock-only gate.

Completed:

- Built a complete standard ZIP with exact V42 `lk.bin` and every other required file
  exact official stock.
- Verified the original V42 source ZIP and LK hashes.
- Verified exact official scatter and that V42 LK fits the UBOOT partition.
- Passed 13/13 dedicated checks and the generic full-package validator.
- Produced two byte-identical builds with SHA-256
  `9DB7AA190C5D433D9AB6690184DEF5C7520F469E8DBB0F360281AF30FCA1FCBD`.

Next:

1. Restore official stock and re-prove UI readiness, timeout, sleep/wake, long-power,
   USB, post-USB sleep/wake, and unplugged sleep/wake.
2. Only after every stock baseline item passes, flash V48 with the proven full-ZIP
   manual `Download Only` workflow; never use automatic Format All.
3. Run the same normal no-button stock gate and stop at the first failure.
4. Do not test Rockbox, Boot Settings, Volume-key routes, or FASTBOOT.

## 2026-07-16 - V47 Rejected at Stock-UI Readiness

Status: V42 system alone causes a black stock surface until a USB-off transition exposes
language selection; power controls subsequently work; preserve evidence before reboot

Observed:

- Logo appeared, followed by a black screen with only the top-right menu affordance.
- Idle timeout and short-power sleep/wake worked but returned to the black surface.
- USB storage required a second cable insertion.
- Turning USB storage off exposed language selection and then the stock root UI.
- After unplugging, stock UI, sleep/wake, timeout, and the long-power menu worked.
- No alternate boot route was tested.

Conclusion: exact V42 `system.img` is sufficient for a clean stock UI/readiness failure
against otherwise official images, but did not independently reproduce the complete V42
power failure. Stop V47 and preserve SD evidence before another boot. A casual second
boot after completing language selection is not equivalent to the original first boot.

SD inspection found no fresh V47 directory; only the preserved pre-V45 archive and old
root markers exist. The collector missed the mount again and no prior session is
relabeled as V47 evidence.

Next after evidence recovery: restore/re-prove official stock before deciding between
isolating V42 LK and a deliberate interaction test. Recovery remains irrelevant to the
normal no-button path.

## 2026-07-16 - V47 Full-Package System Isolation Ready

Status: exact V42 system is the only official-stock delta; 14/14 dedicated checks,
generic validation, and reproducibility all pass

Completed:

- Built a complete standard firmware ZIP with exact V42 `system.img` and every other
  required file exact official stock.
- Verified the original V42 source ZIP and system hashes.
- Verified the sparse image contains only valid RAW/DONT_CARE chunks and its expanded
  size fits the official ANDROID partition.
- Passed exact-member ZIP integrity and complete official-reference comparison.
- Passed 14/14 dedicated checks and the generic Y2 package validator.
- Produced two byte-identical builds with SHA-256
  `B1711DB75DC6CC94C6EBB22E52C9FCCCAAC891C0936289B4743B5568B0C0F3AF`.

Next:

1. Flash V47 only through the proven full-ZIP manual `Download Only` workflow; never use
   the automatic updater/Format All.
2. Run only the normal no-button stock timeout, power, USB, and post-USB gate.
3. Stop at the first failure. Do not test Rockbox, Boot Settings, Volume-key routes, or
   FASTBOOT during component isolation.
4. If V47 passes, restore/re-prove official stock before isolating V42 LK.

## 2026-07-16 - V46 Passed; V42 System Isolation Next

Status: exact V42 boot over the complete official image set passed every stock power/USB
gate; proceed to a full-stock/V42-system package

Completed:

- Passed V46 idle timeout and short-power sleep/wake.
- Passed the three-second power menu.
- Passed stock USB-storage enable/disable.
- Passed sleep/wake after USB storage and again after unplugging.
- Did not run Rockbox or another alternate route.
- Cleared the exact V42 boot image as a sufficient cause when paired with all other
  official images.

Next:

1. Build and validate V47 with exact V42 `system.img` and every other required file exact
   official stock.
2. Flash V47 only through the proven full-ZIP manual `Download Only` workflow.
3. Run the same no-button timeout, sleep/wake, long-power, USB, and post-USB gate.
4. Stop at the first failure and do not run Rockbox.

## 2026-07-16 - V46 Full-Package Boot Isolation Ready

Status: V46 built reproducibly; only V42 `boot.img` differs from official stock; 13/13
dedicated checks and generic full-package validation pass

Completed:

- Accepted the tester constraint that the flash input must be a complete ZIP.
- Built a standard 13-file package from exact official stock with only the verified
  original V42 `boot.img` substituted.
- Verified the original V42 source ZIP and boot hashes.
- Verified every non-boot payload is byte-identical to the complete official reference.
- Verified ZIP integrity/members, BOOTIMG partition fit, manifest hashes, and scatter.
- Produced the complete ZIP twice with identical SHA-256
  `68B1EC37EC149B1F57C178BBE83FC4A089C600D800F14FE6BE1CAB02FD365262`.
- Reconfirmed that the official-stock physical baseline passed immediately beforehand.

Next, in strict gates:

1. Flash `12_build_outputs/y2-v46-full-stock-v42-boot-isolation.zip` only through the
   proven manual `Download Only` workflow. Never use the automatic updater/Format All.
2. Normal no-button boot; wait 60 seconds and require idle timeout.
3. If it passes, require three short-power sleep/wake cycles and the long-power menu.
4. If those pass, require one stock USB on/off cycle and post-USB sleep/wake.
5. Stop at the first failure and never run Rockbox during this isolation test.
6. If V46 passes, restore/re-prove stock and build a full-stock/V42-system isolation ZIP.

## 2026-07-16 - Exact V42 Failed Clean Gate A; Bisect from Official Stock

Status: exact original V42 failed timeout, short-power sleep/wake, and stock USB before
Rockbox; previous V42 initial passes are not reproducible

Official stock has now been restored after that failure and the complete factory
baseline passed again. Proceed directly to the isolated V42 `BOOTIMG` test; do not build
another combined prototype first.

Completed:

- Re-proved the complete official factory power/USB baseline immediately before V42.
- Flashed the exact original V42 package and stopped at its first no-key stock gate.
- Confirmed stock UI boot and the three-second power menu still work.
- Confirmed idle timeout, short-power sleep/wake, and stock USB storage fail.
- Did not run Rockbox or another alternate route.
- Inspected drive D read-only; only the preserved pre-V45 diagnostic archive exists, so
  no old session was mislabelled as a fresh V42 capture.

Next, in strict gates:

1. Restore official `UBOOT`, `BOOTIMG`, `RECOVERY`, and `ANDROID` with manual Download
   Only and re-prove the complete factory baseline.
2. Flash only V42 `BOOTIMG`; leave every other partition unchecked.
3. Run the no-key stock gate: 60-second settle, timeout, three sleep/wake cycles,
   long-power menu, one USB cycle, and post-USB sleep/wake. Stop at the first failure.
4. Restore and re-prove official stock before another isolated test.
5. If boot-only passes, flash only V42 `ANDROID` and repeat the same gate.
6. Do not test recovery yet; normal no-key boot does not execute it. Defer LK unless
   boot-only and system-only both pass.

## 2026-07-16 - Exact V42 Gate-A Reproduction Is Next

Status: V45 failed first-stock sleep/wake after a complete passing official baseline;
V45 rejected; exact V42 package verified for a no-alternate-route A/B

Completed:

- Re-proved official stock across sleep/wake, timeout, USB, and post-USB sleep.
- Stopped V45 when its first no-key stock UI again could not sleep/wake.
- Confirmed the long-power menu still works and no alternate route ran.
- Preserved the old SD sessions without mislabelling them as V45; the one-shot collector
  missed the external-card mount even after its old destination was renamed.
- Verified the original V42 ZIP SHA-256 as
  `EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A`.
- Confirmed V42 and V45 have exact LK/system images and differ only in boot/recovery.

Next, in strict gates:

1. Restore official stock again and require the complete factory power/USB baseline.
2. Flash the exact original V42 package with manual `Download Only`.
3. Run only no-key stock: 60-second settle, idle timeout, three sleep/wake cycles,
   long-power menu, one USB cycle, and one post-USB sleep/wake.
4. Stop at the first failure. Never boot V42 Rockbox during this A/B.
5. If V42 passes, isolate the V42/V45 boot-recovery delta. If V42 fails, begin a clean
   prototype bisect from official stock rather than another forward fix.

## 2026-07-16 - V45 Rolls Back the Immediate Stock-Power Regression

Status: V44 failed clean Gate A; V45 built twice reproducibly; 18/18 structural checks
passed; official-stock recovery baseline required before any V45 flash

Completed:

- Proved official stock sleep/wake, idle timeout, USB storage, and post-USB sleep/wake.
- Stopped V44 when its first no-key stock boot loaded the root UI but failed sleep/wake,
  idle timeout, and USB before any alternate route ran.
- Preserved the current SD-card boot snapshot and Windows composite-device evidence.
- Isolated the immediate boundary to the V43 system image inherited by V44: V42's first
  stock gate passed and V43 changed only `system.img`.
- Composed V45 from exact V42 `system.img` plus exact V44 boot/recovery images.
- Verified that V45 differs from V42 only in boot/recovery and from V44 only in system.
- Fixed the generic validator so an explicitly supplied but incomplete official
  comparison reference now fails instead of rendering an ambiguous empty diff.
- Built `12_build_outputs/y2-v45-v42-system-nonstopping-guard.zip` with SHA-256
  `F4E5D532DC08AA72296472681BEA4294DDC0CC3A4B720906564186ED3D61778B`.

Next, in strict gates:

1. Restore official stock with the proven manual `Download Only` workflow.
2. Re-prove stock sleep/wake, long-power menu, idle timeout, USB, and post-USB sleep.
3. Only then flash V45 and repeat the complete no-key stock gate.
4. If Gate A passes, cold boot Volume Down and prove Rockbox sleep/wake without USB.
5. Return to no-key stock and repeat sleep/wake plus USB; this is the direct V42
   post-Rockbox regression test.
6. Defer Rockbox USB, Settings, FASTBOOT, and theme work until all earlier gates pass.

Test details: `00_project_docs/Y2_V44_PHYSICAL_CLEAN_STOCK_FAILURE_AND_V45_BUILD.md`.

## 2026-07-16 - V44 Removes Persistent Force-Stop State

Status: built twice reproducibly; 24/24 structural checks passed; official-stock
recovery baseline required before any V44 flash

Completed:

- Stopped V43 at its first stock gate when the normal root UI loaded but sleep/wake did
  not work before Rockbox or USB ran.
- Rejected the V43 Java wake/restoration theory as a recovery for the existing state.
- Traced the repeated V41-V43 post-route stock failures back to the V40 root guard's
  once-per-second `am force-stop com.innioasis.y2` loop.
- Verified in Android 4.4.2 AOSP that force-stop sets per-user package stopped state and
  schedules package restrictions for persistence.
- Replaced package force-stop with exact-name process-only termination on alternate
  routes; no package stopped/enabled state is mutated.
- Kept normal stock init, all init route hooks, kernels, LK, the V43 system/APK, USB
  behavior, and every other firmware file unchanged.
- Built `12_build_outputs/y2-v44-nonstopping-route-guard.zip` with SHA-256
  `335EA54E0E90B14C0597924D9C01046C2BA494267ABD3672A51D9EEC8545987D`.

Next, in strict gates:

1. Restore official stock with the proven recovery workflow.
2. Prove stock short-power sleep/wake, long-power menu, idle timeout, and one USB cycle.
3. Only if that baseline passes, flash V44 and repeat the complete stock gate.
4. Cold boot Volume Down, wait 60 seconds, and prove Rockbox sleep/wake without USB.
5. Cold boot no-key stock and repeat sleep/wake plus stock USB. This is the decisive
   V40 force-stop hypothesis test.
6. Defer Rockbox USB, Settings, FASTBOOT, and theme work until all preceding gates pass.

Test details: `00_project_docs/Y2_V43_PHYSICAL_INITIAL_STOCK_FAILURE_AND_V44_BUILD.md`.

## 2026-07-16 - V43 Stock Power Isolation Is the Next Candidate

Status: built twice reproducibly; 31/31 structural checks passed; physical test pending

Completed:

- Stopped V42 after its initial stock/Rockbox/USB checks passed but stock power-button
  sleep/wake failed after the Rockbox transition and again after a full no-key boot.
- Audited Android Java and hosted paths for wake locks, screen-timeout writes, power-key
  handlers, window flags, service restoration, HOME routing, and delayed launch work.
- Removed every Rockbox-app acquisition of `TURN_SCREEN_ON`, `SHOW_WHEN_LOCKED`, and
  `KEEP_SCREEN_ON`; both Rockbox and the HOME shield now clear those flags.
- Added route authority checks to Rockbox storage wait, service start, new-intent, and
  resume paths so a restored task finishes on stock.
- Changed RockboxService from sticky to non-sticky.
- Added ordered stock cleanup: block launch, cancel delayed work, start stock, then stop
  an existing Rockbox runtime.
- Preserved the V42 USB-session fix, V41 theme/database work, V40 route guards, all
  boot-critical files, and all 42 native Rockbox libraries.
- Built `12_build_outputs/y2-v43-stock-power-isolation.zip` with SHA-256
  `D24D9887397A822BDD1616DB565DA8D4F9346C46BE11DC261A59BC71F0DD131E`.

Next, in strict gates:

1. Flash the complete V43 ZIP with the proven `Download Only` workflow. Never use
   `Format All`.
2. Prove stock across an initial boot, a full power-off/no-key boot, three sleep/wake
   cycles on each, and one complete stock USB cycle.
3. Cold boot Volume Down, require stable Rockbox for 60 seconds, and run three Rockbox
   sleep/wake cycles.
4. Power off fully, no-key boot stock, and repeat three sleep/wake cycles. This is the
   direct V42 regression gate.
5. Prove the stock Restart path and another three sleep/wake cycles.
6. Only then select SNAZZ3 and run two complete Rockbox USB enable/disable cycles.
7. Re-prove stock sleep/wake after USB, then test Volume Up and both-volume FASTBOOT.

Test details: `00_project_docs/Y2_V42_PHYSICAL_STOCK_POWER_FAILURE_AND_V43_BUILD.md`.

## 2026-07-16 - V42 Boot-Scoped USB State Is the Next Candidate

Status: built twice reproducibly; 22/22 structural checks passed; physical test pending

Completed:

- Stopped V41 after a clean stock boot was followed by a Volume Down
  `Storage is not ready for Rockbox` failure and then unreliable stock sleep/USB.
- Isolated the cold Rockbox failure to persistent, route-agnostic V41 USB-return state.
- Added one firmware-session boundary per physical boot/route and cleared stale return
  state before RockboxActivity can evaluate its storage gate.
- Made non-Rockbox storage broadcasts side-effect-free for Rockbox routing.
- Required a Rockbox session to reach native main before any USB export can arm an
  automatic return.
- Made ordinary mounted broadcasts and `UMS_DISCONNECTED` unable to manufacture or
  cancel a return transition.
- Removed the stock route's firmware-shield `TURN_SCREEN_ON` request.
- Preserved V41 theme/database safeguards and all V40/V41 boot-critical payloads.
- Built `12_build_outputs/y2-v42-boot-scoped-usb.zip` with SHA-256
  `EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A`.

Next, in strict gates:

1. Prove restored official stock sleeps/wakes and exposes USB storage normally before
   flashing another prototype.
2. Flash V42 with the proven complete-ZIP `Download Only` workflow. Never use
   `Format All`.
3. Re-prove V42 no-key stock, three sleep/wake cycles, and one complete stock USB cycle.
4. Only then cold boot Volume Down with no cable and require stable Rockbox for 60
   seconds with no storage error.
5. Return to stock and repeat one sleep/wake plus USB-control check to prove route
   switching did not disturb stock.
6. Only after those gates pass, select SNAZZ3 and run the two Rockbox USB cycles.
7. Defer Volume Up and FASTBOOT until the stock/cold-Rockbox/USB gates all pass.

Test details: `00_project_docs/Y2_V41_PHYSICAL_COLD_BOOT_FAILURE_AND_V42_BUILD.md`.

## 2026-07-16 - V41 USB/Theme Stability Is the Next Physical Candidate

Status: built twice reproducibly; 19/19 structural checks passed; physical test pending

Completed:

- Stopped V40 testing safely after the second USB return produced a Rockbox/database
  relaunch loop.
- Proved V40's route isolation worked for no-key stock and Volume Down Rockbox, with no
  language chooser, stock root UI, scan/rescan popup, or stock status-strip artifact.
- Identified and fixed the exact theme-reset defect: Rockbox-owned `config.cfg` files
  are no longer mistaken for outdated Y2 defaults.
- Disabled automatic tagcache updates in the Y2 default and added conservative cleanup
  for empty temp headers while preserving payload-bearing temp databases.
- Added a five-second quiet/readiness gate for USB return and removed
  `UMS_DISCONNECTED` as a standalone return signal.
- Added a same-boot rapid-relaunch circuit breaker and richer V41 evidence markers.
- Preserved every V40 firmware file except `system.img` and kept all 42 native Rockbox
  libraries byte-identical.
- Built `12_build_outputs/y2-v41-usb-stability.zip` with SHA-256
  `83D5DB334C569290DA2FF2EEEE13149E6094402352976A1E2FFDC2011B3790E2`.

Next:

1. Flash V41 with the same proven complete-ZIP `Download Only` workflow. Never use
   `Format All`.
2. Prove no-key stock, then Volume Down Rockbox with no overlays or database prompt.
3. Select SNAZZ3, wait 30 seconds, and run two USB enable/disable cycles.
4. Require one stable Rockbox return per cycle, no database prompt, and persistent
   SNAZZ3 configuration. Allow roughly 5-15 seconds for the deliberate remount gate.
5. Safely eject/disable, unplug only after Rockbox returns, and require Rockbox to remain
   foreground.
6. If the focused USB test passes, complete Volume Up Boot Settings, final no-key stock,
   and both-volume fastboot checks.
7. After the route/USB baseline passes, continue the pre-release USB theme-installation
   workflow, then Bluetooth, Wi-Fi, FM radio, and centre-press wake investigations.

Test details: `00_project_docs/Y2_V41_USB_STABILITY_BUILD_AND_TEST.md`.

## 2026-07-16 - V40 Route Isolation Is the Next Physical Candidate

Status: built twice reproducibly; 32/32 structural checks passed; physical test pending

Completed:

- Physically proved V39 no-key stock, Volume Down Rockbox, Volume Up Boot Settings, and
  both-volume fastboot routes.
- Proved V39 direct USB-storage handoff and automatic Rockbox return when storage was
  turned off.
- Identified the remaining overlays as `com.innioasis.y2` activity/process behavior.
- Identified the USB-unplug fallback as a task-foreground bug, not a reboot or route
  change.
- Added a root route guard only to the Rockbox and Settings init paths.
- Changed USB return to bring the existing single-task Rockbox activity forward.
- Preserved normal stock init, LK, kernels, logo, boot animation, V39 USB guard, and the
  native Rockbox payload.
- Built `12_build_outputs/y2-v40-route-isolation.zip` with SHA-256
  `B232D654E0A6AF28671F3926426678B05BD43C91623BC0A2E8DB36D377B9729B`.

Next:

1. Flash V40 only with explicit approval and the proven Download Only workflow.
2. Prove no-key stock first.
3. Prove Volume Down reaches stable Rockbox with no Innioasis scan/status/root overlay.
4. Exercise USB enable, disable, repeat, and unplug; Rockbox must return/remain foreground.
5. Prove Volume Up Boot Settings has no Innioasis overlays.
6. Re-prove no-key stock, then both-volume fastboot.
7. Only after V40 passes, investigate route-specific Rockbox logo/boot animation and the
   later custom GIF.

Test details: `00_project_docs/Y2_V39_PHYSICAL_RESULTS_AND_V40_ROUTE_ISOLATION.md`.

## 2026-07-14 - V15 Readable Dual-Boot Prototype Ready

Status: next flash candidate

Completed:
- Physically tested V14 and preserved marker files as:
  - `Progress logs/y2_rockbox_v14_landscape_marker_physical_root.txt`
  - `Progress logs/y2_rockbox_v14_landscape_marker_physical_app.txt`
- Confirmed V14 reached native 480x360 framebuffer first update.
- Confirmed no uncaught Java exception was captured in the marker.
- Identified readability as a config/theme issue: V14 used MacClassic, 24-point font, and tight viewport.
- Added an Android-level boot choice screen for Rockbox vs stock after boot.
- Rebuilt resources as a full zip so the larger 32-point font is available.
- Built and validated `12_build_outputs/y2-rockbox-system-prototype-rom-v15-readable-dualboot.zip`.

Next:
- Flash V15.
- First test: allow the boot choice to timeout and confirm stock UI remains usable.
- Second test: choose Rockbox and confirm the UI is readable.
- Third test: browse to `Music` and capture whether it stays in Rockbox, returns to stock, or crashes.
- Preserve `y2_rockbox_v15_readable_dualboot_marker.txt` from exposed storage.

Important constraint:
- V15 is not true pre-Android dual boot. It is an Android system-app chooser after stock boot. True button-held-at-power firmware selection would require earlier boot-stage work, likely `lk`/boot image changes, and is deliberately not part of this safer `system.img`-only prototype path.

## 2026-07-14 - V14 Landscape Prototype Ready

Status: next flash candidate

Completed:
- Physically tested V13 and preserved the marker files as:
  - `Progress logs/y2_rockbox_v13_display_marker_physical_root.txt`
  - `Progress logs/y2_rockbox_v13_display_marker_physical_app.txt`
- Confirmed V13 forced portrait: Android reported `displayMetrics=360x480` and `surface=360x480`.
- Confirmed V13 entered native `main()`, attached a 320x480 framebuffer, then crashed before the first framebuffer update marker.
- Identified a likely V13 crash contributor: the default config still used `ui viewport: 6,3,468,354`, invalid for a 320-pixel-wide native framebuffer.
- Restored landscape orientation and rebuilt Rockbox target 201 as 480x360 for V14.
- Replaced the `.rockbox` startup wait with an external-storage readiness gate.
- Built and validated `12_build_outputs/y2-rockbox-system-prototype-rom-v14-landscape.zip`.

Next:
- Flash V14.
- Preserve `y2_rockbox_v14_landscape_marker.txt` from exposed storage.
- First success criterion: stock UI is no longer left sideways after Rockbox launch/crash.
- Second success criterion: readable Rockbox UI.
- If readable, test Y2 key handling, storage browsing, and first audio playback.
- If it still crashes, inspect whether V14 reaches `RockboxFramebuffer:firstUpdate` or records `UNCAUGHT_EXCEPTION`.

Public-readiness direction:
- Do not build a custom flasher yet.
- First public path should be a user-side patcher/packager that takes an official Y2 firmware package supplied by the user, verifies it, injects Rockbox, and emits a validated package.
- Avoid redistributing vendor firmware and avoid local usernames/personal identity in generated docs and artifacts.

## 2026-07-14 - V13 Display Prototype Ready

Status: physically failed; superseded by V14 landscape build

Completed:
- Physically tested V12 and preserved the marker files as:
  - `Progress logs/y2_rockbox_v12_launch_marker_physical_display_corrupt_root.txt`
  - `Progress logs/y2_rockbox_v12_launch_marker_physical_display_corrupt_app.txt`
- Confirmed V12 passed the native-library blocker: `System.loadLibrary rockbox success`.
- Confirmed V12 extracted Rockbox resources, wrote config, entered native `main()`, and attached the framebuffer.
- Interpreted the photographed V12 output as a likely framebuffer/surface geometry mismatch, not a Java launch crash.
- Rebuilt Rockbox Android target 201 as 320x480 portrait for V13.
- Updated the Java framebuffer bridge to copy from a fixed 320x480 RGB565 source bitmap and scale/center into the Android surface.
- Added marker logging for display metrics, `surfaceChanged`, destination rectangle, and first framebuffer update.
- Built and validated `12_build_outputs/y2-rockbox-system-prototype-rom-v13-display.zip`.

Next:
- Flash V13.
- Preserve `y2_rockbox_v13_display_marker.txt` from exposed storage.
- First success criterion: readable Rockbox UI instead of the V12 repeated striped display.
- If readable, test Y2 key handling, storage browsing, and first audio playback.
- If still corrupt, use the V13 marker lines to compare actual Android surface size against the native 320x480 framebuffer.

Public-readiness direction:
- Do not build a custom flasher yet.
- First public path should be a user-side patcher/packager that takes an official Y2 firmware package supplied by the user, verifies it, injects Rockbox, and emits a validated package.
- Avoid redistributing vendor firmware and avoid local usernames/personal identity in generated docs and artifacts.

## 2026-07-14 - V12 System-Library Diagnostic Ready

Status: physically passed native-library load; superseded by V13 display build

Completed:
- Rebuilt Rockbox as `12_build_outputs/rockbox-android-y2-v12/rockbox-y2-v12-system-libs.apk`.
- Updated marker filename to `y2_rockbox_v12_launch_marker.txt`.
- Added `RockboxService` fallback to `/system/lib/libmisc.so`.
- Built `12_build_outputs/y2-rockbox-system-prototype-rom-v12-system-libs.zip`.
- Installed only `/lib/librockbox.so` and `/lib/libmisc.so` alongside `/app/Rockbox.apk`.
- Validated package shape, SP Flash plan, critical-file diff, sparse no-FILL compatibility, e2fsck, dumped APK hash, and dumped system-library hashes.

Next:
- Flash V12 as the next physical test.
- Preserve `y2_rockbox_v12_launch_marker.txt` from exposed storage afterward.
- First success criterion is reaching `RockboxService:System.loadLibrary rockbox success`.
- Continue using marker output to decide whether the next blocker is resource extraction, framebuffer attach, native `main()`, or later Rockbox runtime behavior.

## 2026-07-14 - V11 Launch Reached Native Library Load And Failed

Status: Rockbox launch path confirmed; next blocker is native library placement

Completed:
- Physically flashed `12_build_outputs/y2-rockbox-system-prototype-rom-v11-launch-marker.zip`.
- Found `F:\y2_rockbox_v11_launch_marker.txt` and app external copy under `F:\Android\data\org.rockbox\files\`.
- Preserved the root marker as `Progress logs/y2_rockbox_v11_launch_marker_physical_fail.txt`.
- Confirmed `BOOT_COMPLETED`, delayed launch, `RockboxActivity`, and `RockboxService` all ran.
- Confirmed the APK contains `lib/armeabi/librockbox.so`.

Important finding:
- V11 failed at `System.loadLibrary("rockbox")`.
- Android reported `UnsatisfiedLinkError` because the class loader searched `/vendor/lib` and `/system/lib`; it did not load `lib/armeabi/librockbox.so` from the system APK.

Next:
- Build V12 with Rockbox native libraries installed into `/system/lib` inside `system.img`.
- Include at least `librockbox.so`; preferably install all `lib/armeabi/*.so` files from the APK because Rockbox codecs are also native libraries.
- Keep the V11 marker instrumentation until Java library load, extraction, framebuffer, and native `main()` entry are proven.
- Defer key/input/audio testing until Rockbox gets past native library load.

## 2026-07-13 - V10 Rockbox Baseline Ready For Physical Test

Status: first Rockbox-bearing package built and validated offline

Completed:
- Built `12_build_outputs/y2-rockbox-system-prototype-rom-v10-baseline.zip`.
- Preserved stock `MyLauncher.apk`.
- Injected Rockbox as `/app/Rockbox.apk`.
- Added Rockbox boot receiver/service for delayed auto-launch after Android boot.
- Built landscape `800x480`; manifest dump confirms Android landscape orientation.
- Patched WPS previous/next handling for Y2 `DPAD_LEFT` and `DPAD_RIGHT`.
- Validator reports changed files vs official: `system.img`; changed critical files: none.

Next:
- Flash V10 only when ready for the first Rockbox-bearing physical test.
- Validate stock boot, Rockbox auto-launch, orientation, key handling, storage browsing, and audio playback.
- Keep dual-launch settings and future lock/wake/volume features deferred until baseline Rockbox passes.

## 2026-07-13 - V8 Proved Auto-Launch; Input Capture Is Next

Status: launch path proven; Rockbox still gated by input

Completed:
- Physically flashed `12_build_outputs/y2-probe-system-prototype-rom-v8-autolaunch.zip`.
- Confirmed the Y2 boots through the normal startup animation and reaches the stock UI.
- Confirmed the injected system probe receives boot flow and opens its own foreground UI after the 60-second boot marker.
- Confirmed `F:\y2_probe_v8_launch_marker.txt` contains `BOOT_COMPLETED:start`, `BOOT_COMPLETED:15s`, `BOOT_COMPLETED:60s`, `BootLogService:launchActivity`, and `MainActivity:onCreate`.
- Confirmed `/storage/sdcard0` is visible, readable, and reported writable from the probe.

Important finding:
- V8 is a major breakthrough because it proves a stock-preserving firmware package can create a user-visible app launch path without replacing stock `MyLauncher.apk`.
- Hardware input remains unresolved. Buttons and wheel movement did not visibly reach the simple probe activity's key logger.

Next:
- Build a V9 input-capture probe before any Rockbox package.
- V9 should log input to storage and keep results visible without scrolling.
- Test stock-style key handling, media-button paths, focus/window flags, and lower-level event options.
- Keep Rockbox flashing blocked until Y2 input capture is proven.

## 2026-07-13 - Proceed With Firmware Flashing While Preserving ADB Option

Status: firmware path active; ADB opportunistic

Decision:
- Press on with the Y2 firmware-package path because Innioasis has explicitly denied third-party APK install support.
- Keep ADB/PackageInstaller documented as a possible future lower-risk route if independent evidence appears later.
- If ADB or PackageInstaller becomes available, use it for inspection and APK install before further firmware flashing.

Next:
- Continue from the current probe-firmware state.
- Solve app exposure/launch from stock UI or a controlled firmware entrypoint.
- Keep Rockbox blocked until the probe can launch and report key/storage behavior.

## 2026-07-13 - Vendor Support Closed Normal APK Install Route

Status: ADB/PackageInstaller path parked

Support response:
- Innioasis support replied on 2026-07-13 at 19:31 that they can only provide firmware for flashing and that the Y Player does not support installing other applications.
- Follow-up support reply stated: `Y2 does not support downloading third-party apps in APK format.`

Decision:
- Stop waiting on vendor instructions for ADB, Developer Options, PackageInstaller, File Manager APK opening, or sideloading.
- Treat stock APK installation as explicitly unsupported by the vendor.
- Keep the route documented in case independent evidence appears later.
- Continue the firmware-package path cautiously, with probe-only payloads before Rockbox.

Next:
- Solve probe exposure/launch from the stock UI or another controlled entrypoint.
- Keep Rockbox firmware-package installation blocked until probe behavior is proven.

## 2026-07-13 - Install Strategy Pivoted To Y2 Firmware Package

Status: active primary path

Decision:
- Stop treating hidden ADB / PackageInstaller as the main blocker.
- Use the official Innioasis Y2 firmware package plus recovery PDF as the stock restore basis.
- Proceed with the same method class as Y1: a Y2-specific firmware/ROM package through the MediaTek restore lane.
- Do not use any Y1 firmware payloads on Y2.

Current target:
- First modified package is the probe system-app prototype, not Rockbox.
- Prototype folder: `12_build_outputs/y2-probe-system-prototype`.
- Expected package diff: `system.img` only.
- Critical restore files must remain byte-identical to official stock.

Next:
- Revalidate official stock package.
- Revalidate probe prototype against official stock.
- Prepare the physical flashing runbook around stock restore readiness and probe-only flash.
- Plug in the Y2 only when ready to run the physical restore/probe session.

## 2026-07-13 - APK Route Audit Completed

Status: no APK load route found; support answer or backup path needed

Completed:
- Added `Y2_APK_LOAD_ROUTE_AUDIT.md`.
- Confirmed Y1 updater APK install routes require ADB first.
- Confirmed Y1 Fast Update is a rooted/system update path, not a stock APK sideload route.
- Added validator exit gates for any package diff and critical package diff.
- Added `Y2_PROJECT_STATUS_BRIEF.html`.

Important finding:
- Y2 has PackageInstaller and standalone MediaTek FileManager, but no reachable stock launch path has been found.
- Powered-off preloader should not be confused with ADB; it is useful only for read-only backup/recovery planning.

Next:
- Wait for Innioasis support for a supported ADB/APK route, or proceed later with read-only MTKClient backup.
- Keep firmware modification dry-run only until backup/restore confidence exists.

## 2026-07-13 - Dry-Run Installer Analysis Advanced

Status: offline safety tooling improved; no device write performed

Completed:
- Strengthened `00_tools/y2_firmware_validator.py` to inspect the Y2 SP Flash config as well as the firmware payload.
- Confirmed `install_rom_sp_y2.xml` describes a full `format-download` / `FormatAll` restore flow.
- Regenerated the Y2 firmware validation report with SP Flash config details and inert MTK offset-script preview lines.

Important finding:
- Copying the Y1 installer model means building a Y2-specific firmware-package/restore flow.
- It does not solve APK sideloading by itself and should not be run until read-only backup/restore confidence exists.

Next:
- Use the analyzer as the base for future package-diff checks.
- Refuse any prototype that changes preloader, MBR/EBR, `lk`, boot, or recovery unless there is an explicit reason and recovery path.
- If Innioasis does not provide ADB/APK access, the next hardware step is still read-only MTKClient detection/backup, not flashing.

## 2026-07-13 - Patched Rockbox APK Built In WSL

Status: build complete; installation still blocked

Completed:
- WSL2 Ubuntu build environment is working.
- Linux Android SDK/NDK tooling is installed.
- Patched Rockbox source builds successfully.
- APK and ZIP artifacts are stored in `12_build_outputs/rockbox-android-y2-wsl`.
- Manifest safety check confirms no HOME launcher replacement and no superuser permission.

Important finding:
- Build-host blocker is resolved.
- The remaining blocker is still installation access on stock Y2, not compilation.

Next:
- Do not install the Rockbox APK yet.
- Continue waiting for Innioasis support or a proven harmless probe APK install route.
- If no support response arrives, the next non-install hardware path is MTKClient read-only detection only.

## 2026-07-13 - Powered-On Pinhole Press Exposed PreLoader Briefly

Status: completed test; low-level reset path confirmed

Completed:
- Ran powered-on pinhole watch with USB storage off.
- ADB stayed absent.
- Windows briefly exposed `MediaTek PreLoader USB VCOM (Android) (COM7)` with `VID_0E8D&PID_2000`.

Important finding:
- The pinhole can trigger a short MediaTek PreLoader/VCOM window when pressed from powered-on state.
- It is still not an Android ADB or APK install route.

Next:
- Do not run `adb install`.
- Treat pinhole as a reset/preloader helper only.
- Continue toward MTKClient read-only detection only if explicitly approved.

## 2026-07-13 - Dedicated Pinhole Watch Did Not Expose USB Interface

Status: completed test; no useful interface observed

Completed:
- Ran a powered-off pinhole-only USB watch.
- ADB remained absent.
- No MediaTek `VID_0E8D` interface appeared.
- No File-CD/mass-storage interface appeared.

Important finding:
- Pinhole-only plug-in did not expose ADB or PreLoader/VCOM during this test.
- The useful low-level path observed so far is powered-off button-held connection, not pinhole-only connection.

Next:
- Use the powered-off volume-button path if proceeding to MTKClient read-only detection.
- Keep pinhole-only testing parked unless Innioasis support says it requires a different timing/sequence.

## 2026-07-13 - Powered-Off Button Watch Found MediaTek PreLoader

Status: completed test; useful low-level route found

Completed:
- Ran a powered-off button-held USB watch.
- ADB remained absent.
- Windows exposed `MediaTek USB Port (COM8)` with `VID_0E8D&PID_0003`.
- Windows then exposed `MediaTek PreLoader USB VCOM (Android) (COM7)` with `VID_0E8D&PID_2000`.

Important finding:
- The powered-off path can reach MediaTek preloader/VCOM.
- This supports the staged MTKClient read-only detection path.
- It does not help normal APK install or ADB sideload.

Next:
- Keep install/flash blocked.
- Use this only for a read-only MTKClient session after explicit approval.
- If the pinhole was not separately tested, run a dedicated pinhole-only watch and record whether it exposes the same interface.

## 2026-07-13 - Volume Up + Volume Down Plug-In Did Not Expose ADB

Status: completed test; ADB still absent

Completed:
- Ran a 120-second watch during a Volume Up + Volume Down plug-in attempt.
- Observed USB disconnect and reconnect.
- Reconnected device remained `VID_0BB4&PID_0001` mass storage/File-CD Gadget.
- ADB device list stayed empty.

Important finding:
- Powered-on button-held plug-in did not reveal an ADB interface.
- It also did not reveal a MediaTek PreLoader/VCOM interface in Windows during the watch.

Next:
- If testing button-held USB states further, do it as a separate powered-off watch.
- Do not treat the volume-button result as an install route.

## 2026-07-13 - Storage-Off Reconnect Still Does Not Expose ADB

Status: completed test; ADB still absent

Completed:
- User turned off USB storage mode, disconnected, and reconnected the powered-on Y2.
- Checked ADB again with `adb devices -l` and `adb get-state`.
- Checked Windows drive and USB device state.

Important finding:
- `F:` and `G:` remain as placeholders, but no filesystem, size, or free-space data is available.
- Windows still sees `Linux File-CD Gadget USB Device` entries with no media/size.
- ADB is still absent.

Next:
- Normal powered-on USB routes are exhausted unless Innioasis support provides a hidden setting/button/menu sequence.
- The next technical path is the staged MTKClient read-only detection session, only if explicitly approved.
- Keep app install and firmware write paths blocked.

## 2026-07-13 - Powered-On USB Storage Does Not Expose ADB

Status: completed test; still blocked for app install

Completed:
- Tested the Y2 while powered on and mounted as `F:\` internal storage and `G:\` microSD.
- Confirmed both storage volumes are FAT32 and visible through USB mass storage.
- Confirmed both `probe.apk` copies match the expected SHA-256.
- Ran `adb devices -l`; no device was listed.
- Ran `adb get-state`; returned no devices/emulators found.

Important finding:
- Active USB storage mode is not an ADB route.
- The Y2 is currently visible to Windows as `USB Mass Storage Device / Linux File-CD Gadget`, not Android ADB.

Next:
- Stop USB storage on the Y2 or reconnect in a powered-on non-storage state, then rerun `adb devices -l`.
- If ADB remains absent, use the separately staged MTKClient read-only detection plan only after explicit approval.
- Do not run Rockbox install or firmware write steps.

## 2026-07-13 - Offline Phase Complete Until Device Checks

Status: waiting on physical Y2 for next confirmation

Completed:
- Local ADB tooling is installed and ready.
- Hidden-entrypoint analysis is complete for the current firmware/source set.
- Y2 firmware package validator exists and has validated the official 3.1.7 package in dry-run mode.
- Validator now flags Y1 marker contamination before accepting a package as Y2-shaped.
- Read-only backup plan and command sheet exist.
- Rockbox Android source has been patched away from Y1-specific launcher/root/key assumptions.
- Android NDK r10e and build-tools 19.1.0 are staged.
- Rockbox `configure` now succeeds through standalone toolchain creation.

Blocked:
- ADB/install access is still not exposed by the stock Y2.
- Rockbox APK installation remains blocked until a safe install route is proven.

Next:
- Plug in the Y2 while powered on and run ADB presence checks across normal, USB-storage, and post-eject states.
- If ADB appears usable, test only `probe.apk`.
- If ADB does not appear, decide whether to set up WSL/MSYS2 for APK build work first or schedule the explicitly approved MTKClient read-only backup session.

## 2026-07-13 - Offline Fallback Work Completed

Status: partially complete

Completed:
- Installed local Android SDK Platform Tools for future ADB checks.
- Built and ran an offline hidden-entrypoint mapper.
- Built and ran a dry-run Y2 firmware package validator.
- Drafted the read-only MBR/EBR-aware backup plan.
- Applied the first Y2 safety patch set to the local Rockbox Android source.

Blocked:
- A real Rockbox APK build needs a compatible MSYS/WSL/Linux `make` plus host compiler environment; SDK, build-tools 19.1.0, and NDK r10e are now staged locally.
- ADB device checks still need the Y2 physically connected.

Next:
- Perform physical ADB checks with `00_tools/android-sdk/platform-tools/adb.exe` when the Y2 is available.
- Prepare WSL/Linux or equivalent native build tooling for the patched Rockbox source.

## 2026-07-13 - No Support Response Fallback Defined

Status: active planning

Completed:
- Added `00_project_docs/NO_SUPPORT_RESPONSE_FALLBACK_PLAN.md`.
- Defined a staged fallback if Innioasis does not provide ADB, Developer Options, or sideload instructions.

Important finding:
- The fallback should proceed from normal ADB checks, to hidden-entrypoint analysis, to dry-run updater validation, to read-only backup planning, and only then to modified firmware package prototyping.

Next:
- Install Android SDK Platform Tools for controlled ADB presence checks.
- Build a dry-run Y2 updater/package validator before any firmware-level action.
- Keep all real flashing blocked unless separately approved.

## 2026-07-13 - Updater Route Assessed

Status: candidate fallback path

Completed:
- Inspected the public Innioasis Updater source and release feeds.
- Confirmed Y1 Rockbox first install is primarily a full firmware package flow using `rom.zip`, SP Flash Tool, and MTKClient-style flashing.
- Confirmed the updater already has Y2 configuration for MT6582, `install_rom_sp_y2.xml`, and `rom_y2.zip` handling.

Important finding:
- A Y2 updater is feasible as a stock restore/package validation tool.
- A Y2 Rockbox installer is not the same thing as an APK installer; it would mean creating and flashing a modified Y2 firmware package.

Next:
- Treat updater work as a fallback track, not the immediate first install path.
- First useful artifact should be dry-run only: validate Y2 package contents, hashes, scatter, preloader, and planned partition writes.
- Do not create or run a Rockbox flashing package until app-first options and read-only recovery/dump work are resolved.

## 2026-07-13 - Y1 Research And Pinhole Role Clarified

Status: active blocker

Completed:
- Researched Y1 Rockbox launch/update material for hidden ADB, dev-mode, APK-install, and button-route clues.
- Rechecked Y2 launcher source for direct routes to Development Settings, PackageInstaller, secret-code testing, or standalone MediaTek FileManager.
- Classified the Y2 pinhole/reset button as firmware-update/recovery relevant, not a normal Android app-install trigger.

Important finding:
- Y1 does not give us a clean "open APK from stock File Manager" model to copy.
- The next real unblocker is likely an Innioasis support answer, a documented hidden route, or a safe way to invoke an already-present Android component.

Next:
- Wait for Innioasis support response on ADB, Developer Options, and supported APK sideload/install access.
- Keep the probe APK blocked until a normal install trigger is found.
- Do not use the pinhole for APK install testing.

## 2026-07-13 - Stock UI Path Ruled Out

Status: active blocker

Completed:
- Performed stock Y2 UI inspection on firmware 3.1.7.
- Confirmed Settings opens but shows only a limited storage/version surface.
- Confirmed no visible build number, Developer options, USB debugging, Security, Unknown sources, or Applications settings.
- Confirmed USB storage mode exposes internal storage and microSD to the computer.
- Confirmed the visible File Manager can browse both internal storage and microSD but cannot open `probe.apk`.
- Confirmed PackageInstaller does not appear and no error message appears.

Important finding:
- The stock UI does not expose the Android install/ADB triggers that are present in the firmware offline.
- The next route must come from Innioasis support, hidden activity/button-sequence discovery, or another normal Android trigger that does not require flashing or system writes.

Next:
- Send the Innioasis support email with the concrete UI findings.
- Continue offline hidden-entrypoint research against stock launcher/settings/file-manager code.
- Do not repeat the same File Manager or Settings checks unless new instructions or a new hidden path is found.

## 2026-07-13 - Next Device Session Implementation Ready

Status: waiting on physical Y2 interaction

Completed:
- Added a device-session runbook for Settings, Developer options, USB debugging, Unknown sources, standalone FileManager, PackageInstaller, ADB, and probe validation.
- Added a current Innioasis support email draft focused on supported ADB/APK install access.
- Prepared local `probe.apk` with recorded SHA-256.
- Confirmed host ADB tooling is not currently available on PATH.

Next:
- Run the physical Y2 UI inspection from `00_project_docs/Y2_NEXT_DEVICE_SESSION_RUNBOOK.md`.
- Install Android SDK Platform Tools or otherwise provide `adb.exe` before testing the ADB path.
- Keep Rockbox blocked until the probe app installs and reports key/storage results.

## 2026-07-12 - Y2 Firmware Deep Research Completed

Status: documented

Completed:
- Added `00_project_docs/Y2_FIRMWARE_DEEP_RESEARCH.md`.
- Inspected the official Y2 firmware package under `Y2`.
- Unpacked boot/recovery ramdisks and confirmed ADB-capable USB init triggers exist.
- Confirmed normal boot defaults to secure, non-debuggable, mass-storage-only USB.
- Confirmed Settings contains exported Development Settings with a normal `enable_adb` flow.
- Confirmed standalone MediaTek FileManager can dispatch file `ACTION_VIEW` intents.
- Confirmed PackageInstaller accepts normal APK install intents.

Important finding:
- The firmware contains the components we need, but the reachable stock UI path is still missing.
- The best next target is not flashing. It is reaching Development Settings, standalone MediaTek FileManager, or PackageInstaller through stock UI or supported ADB enablement.

Next:
- On-device, look specifically for About-device developer unlock, Developer options, USB debugging, Security/Unknown sources, USB connection settings, and a separate File Manager app.
- Ask Innioasis support how to enable USB debugging/ADB or launch PackageInstaller/install a normal APK on Y2.
- Keep firmware updater paths limited to recovery/update only.

## 2026-07-12 - Vendor Flashing Tutorial Reviewed

Status: documented

Completed:
- Reviewed `Flashing-tutorial-y2_v3.1.7-20260601.pdf`.
- Added `00_project_docs/Y2_FLASHING_TUTORIAL_FINDINGS.md`.
- Confirmed official Y2 firmware can be loaded with Innioasis Updater using the `y2_v3.1.7-20260601` zip.

Important finding:
- This is a full firmware formatting/updating path.
- It does not provide ADB, USB debugging, PackageInstaller, or APK sideload guidance.
- It strengthens the recovery picture but does not unblock the app-first probe path.

Next:
- Treat the tutorial as official firmware restore/update documentation only.
- Ask Innioasis support for a supported Y2 ADB/USB-debugging/APK-install route.

## 2026-07-12 - Y1 Launch/Install Research Completed

Status: documented

Completed:
- Added `00_project_docs/Y1_LAUNCH_AND_INSTALL_FINDINGS.md`.
- Confirmed Y1 Rockbox is an Android APK with launcher and HOME intent filters.
- Confirmed Y1 manual install uses ADB/root/system-keylayout changes and `adb install`, not File Manager APK opening.
- Confirmed public Y1 stock/Rockbox switching is an installed-system behavior, not an APK install trigger.
- Confirmed Y2 `PackageInstaller.apk` can receive normal APK install intents.

Important finding:
- The Y2 File Manager test was a safe install-trigger experiment only.
- The project should now search for a reachable Y2 stock UI or ADB path that invokes PackageInstaller.
- The desired boot behavior, normal power-on to stock and MENU-held power-on to Rockbox, is a later boot/launcher integration goal and must not be attempted before recovery and safe install are proven.

Next:
- Inspect stock Y2 UI for a separate MediaTek FileManager, Security/Unknown sources, Developer options, USB debugging, and About-device developer unlock path.
- If ADB becomes available, install only the harmless probe APK first.
- Keep the first Y2 Rockbox APK blocked until probe install/key/storage checks are complete.

## 2026-07-12 - File Manager APK Install Path Failed

Status: active blocker

Completed:
- Renamed the probe APK to `probe.apk`.
- Copied `probe.apk` to both internal storage and microSD.
- Confirmed stock File Manager could not open the APK from either storage location.
- Tested center press, right button, and play/pause from both locations.
- Confirmed PackageInstaller did not appear and no unknown-sources prompt appeared.

Important finding:
- The File Manager path is now tested and failed for the tried storage locations and short filename.
- Storage placement is possible, but stock File Manager does not appear to dispatch APK files to PackageInstaller through the tested controls.
- Probe keycode/storage readout remains blocked because the probe app is not installed.

Next:
- Stop repeating the same File Manager APK-open path unless a new interaction path is found.
- Inspect stock Settings for `Unknown sources`, `Developer options`, or `USB debugging`.
- If USB debugging can be enabled safely, test `adb devices` and then normal `adb install probe.apk`.
- If ADB remains unavailable, continue offline investigation of standalone `FileManager.apk` and `PackageInstaller.apk`.
- Continue avoiding firmware updater paths, flashing, `/system`, `/proc`, Rockbox install, and launcher replacement.

## 2026-07-12 - Folder Consolidation Note

Status: partially complete

Completed:
- Copied the legacy local project folder into the main project folder.
- New copied location: nested under the main project folder as `Y2 Rockbox`.
- Confirmed the main working project remains the current repository root.

Important finding:
- The legacy folder only contained an empty `.git` directory with no commits and no remote.
- Windows/Codex had the legacy folder locked, so the original local legacy folder still exists.

Next:
- Treat the current repository root as the real project folder.
- The copied legacy folder can be kept as a temporary archive or removed later after closing anything that may be locking the original folder.

## 2026-07-12 - Offline Pre-Device Plan Implemented

Status: complete for offline scope

Completed:
- Added `00_project_docs/OFFLINE_PRE_DEVICE_PLAN.md`.
- Added `00_project_docs/PROBE_APK_DEVICE_TEST_CHECKLIST.md`.
- Added `00_project_docs/BASELINE_ROCKBOX_BUILD_NOTES.md`.
- Added `00_project_docs/BASELINE_BRANCH_PLAN.md`.
- Confirmed the next device-facing action remains the harmless probe APK only.

Next:
- Do not plug in or modify the Y2 for this offline phase.
- When the user approves a physical test session, copy/install only the probe APK through normal Android package installation.
- Record keycode and storage results before creating the baseline Rockbox branch.

## 2026-07-12 - Future Feature Backlog Captured

Status: documented

Completed:
- Added `00_project_docs/FUTURE_FEATURES.md`.
- Captured deferred feature branches for lock/wake/volume long-press behavior.
- Clarified that these features wait until baseline Rockbox is running.

Next:
- Keep `main` as the stable baseline branch.
- Test the probe APK install/key/storage path before any Rockbox runtime changes.
- Defer future input features to separate branches after baseline success.

## 2026-07-12 - MTKClient Log Interpretation Updated

Status: documented

Completed:
- Reviewed every file under `Progress logs`.
- Documented the test history in `00_project_docs/MTKCLIENT_TEST_HISTORY.md`.
- Updated project understanding: official Y2 preloader resolves DRAM init and reaches stage 2/eMMC info; `printgpt` is the wrong query for this MBR/EBR device.

Next:
- Do not repeat `printgpt` as the main recovery/dump step.
- Keep any future MTKClient work read-only and explicitly approved.
- Continue the app-first Rockbox path unless the user chooses a read-only dump planning session.

## 2026-07-12 - Probe APK Build Complete

Status: complete for local artifact

Completed:
- Built and signed `12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk`.
- Verified Android 4.4 compatibility target: min/target SDK 19.
- Verified no root permission and no HOME launcher category.
- Verified probe includes `classes.dex`.

Next:
- Keep the APK as a local artifact.
- Do not install it on the Y2 without explicit approval.
- Use a normal Android package install path only; do not use firmware updater/flashing paths.

## 2026-07-12 - Y1 Source Imported and Probe Work Started

Status: active

Completed:
- Added Y1 Rockbox Android fork under `11_rockbox_android/rockbox-y1`.
- Identified the key Y1 Android files for manifest, key handling, root behavior, and storage assumptions.
- Added `00_project_docs/Y1_ANDROID_SOURCE_REVIEW.md`.
- Added `00_project_docs/Y2_ROCKBOX_PATCH_PLAN.md`.
- Added `00_project_docs/SAFE_INSTALL_PATH_NOTES.md`.
- Added `11_rockbox_android/y2_key_storage_probe` as the harmless Android 4.4 test APK project.

Next:
- Build the probe APK locally.
- Verify the probe APK manifest has no root permission and no HOME category.
- Verify all target Y2 keycodes are handled by the probe.
- Keep real-device install blocked until the user explicitly approves a normal Android install attempt.

## 2026-07-12 - Repo and Documentation Baseline

Status: active

Goal:
- Convert the handoff into a local git repository with durable, top-updated project docs.

Completed:
- Created `00_project_docs` with handoff and inventory subfolders.
- Added safety, progress, roadmap, repository layout, and Codex working docs.
- Set git ignore rules so large/generated firmware artifacts do not swamp source control.

Next:
- Import or link the Y1 Rockbox Android source into `11_rockbox_android`.
- Locate the Android keymap, manifest, launcher/home intent handling, storage roots, and any privileged-app assumptions.
- Draft the minimal Y2 Android key/storage patch set.
- Build a harmless Android 4.4-compatible key/storage test APK before modifying Rockbox.

## Phase 0 - Safety and Preservation

Status: in progress

Goal:
- Preserve recovery options before any device writes.

Tasks:
- Keep the official Y2 firmware package untouched.
- Keep hashes and inventory for important firmware files.
- Document scatter and MBR/EBR layout.
- Use MTKClient read-only only.
- Create future actual-device dumps under `10_device_dumps`.

Exit criteria:
- Known good official firmware package.
- Known good documentation.
- Known dump/recovery strategy.

## Phase 1 - Compare with Y1 Rockbox Android

Status: next

Goal:
- Understand the Y1 Rockbox Android implementation and compare it to the confirmed Y2 app stack.

Tasks:
- Bring Rockbox/Y1 source into `11_rockbox_android`.
- Locate Android target files.
- Locate Y1 Android keymap.
- Locate APK manifest.
- Locate launcher/home intent setup.
- Locate storage browser defaults.
- Locate system-app or signature assumptions.

Y2 key map to target:

```text
KEYCODE_DPAD_UP             19 -> wheel/up
KEYCODE_DPAD_DOWN           20 -> wheel/down
KEYCODE_DPAD_LEFT           21 -> left/previous
KEYCODE_DPAD_RIGHT          22 -> right/next
KEYCODE_BACK                 4 -> back
KEYCODE_MEDIA_PLAY_PAUSE    85 -> play/pause
KEYCODE_ENTER               66 -> center/OK
KEYCODE_VOLUME_UP           24 -> volume up
KEYCODE_VOLUME_DOWN         25 -> volume down
```

Exit criteria:
- Exact Rockbox source files to patch are known.
- Y2 keymap patch is drafted.

## Phase 2 - Build Minimal Safe Test APK

Status: blocked by install path

Goal:
- Build a harmless Android 4.4-compatible test APK before touching Rockbox.

Tasks:
- Build a test APK targeting Android 4.4 / SDK 19 compatibility.
- Add key-event logger screen.
- Add storage browser test for `/storage/sdcard0` and `/storage/sdcard1`.
- Do not request root.
- Do not modify `/system`.
- Do not write to `/proc`.
- Do not replace the stock launcher yet.

Exit criteria:
- APK builds.
- Safe install path is understood.

## Phase 2B - Minimal Firmware Prototype Preparation

Status: offline smoke test passed, device write blocked

Goal:
- Prepare the least-invasive firmware prototype path without flashing the Y2.

Completed:
- Verified that `probe.apk` can be inserted into a disposable raw ext4 copy of the Y2 system image as `/system/app/Y2Probe.apk`.
- Verified the inserted APK by dumping it back out and matching SHA-256.
- Verified the modified raw ext4 image with read-only `e2fsck`.
- Added a project-local Android sparse image toolchain without needing global WSL sudo installation.
- Converted the disposable modified raw image back to sparse `system.img`.
- Confirmed sparse -> raw round-trip is byte-identical to the modified raw image.
- Validated a prototype payload folder with only `system.img` changed and no critical restore file changes.

Remaining tasks:
- Complete read-only physical backup before any write.
- Prove restore confidence on this exact device before any write.

Exit criteria:
- A dry-run prototype package exists with only expected `system.img` changes.
- Validator rejects any critical partition change.
- Backup/restore plan is proven before flashing is discussed.

## Phase 3 - Adapt Rockbox Android

Status: planned

Goal:
- Adapt Y1 Rockbox Android app to Y2.

Tasks:
- Patch keymap.
- Patch storage roots.
- Patch display/screen assumptions if needed.
- Confirm audio output.
- Confirm screen-off behavior.
- Confirm package/signing strategy.
- Avoid launcher replacement until safe install/recovery is understood.

Exit criteria:
- Rockbox starts.
- Buttons map correctly.
- File browser can access internal and microSD storage.
- Audio plays.

## Phase 4 - Launcher / Stock Switching

Status: planned

Goal:
- Allow safe switching between stock UI and Rockbox.

Tasks:
- Study HOME/LAUNCHER intent behavior.
- Study Y1 Rockbox stock-switch method.
- Avoid replacing stock launcher until recovery is proven.
- Prefer safe launcher selection or explicit intents first.

Exit criteria:
- Safe stock-to-Rockbox and Rockbox-to-stock path is documented.
- No irreversible system replacement.

## Phase 5 - Custom Lock Behavior

Status: planned

Goal:
- Implement the desired lock behavior.

Concept:
- Power button acts like an iPod-style hold/lock switch.
- Wheel buttons can wake, but unlocking requires a deliberate full wheel-rotation gesture.
- Center click may wake the screen if Android delivers the event.
- Optional future volume long-press behavior can map volume up/down to next/previous track while preserving short-press volume.
- Accidental button presses are ignored while locked.

Preferred implementation order:
- Implement inside Rockbox app-level key handling.
- Test without touching `/proc/tpd_keys_enable`.
- Only later consider deeper stock/kernel lock integration.
- Develop and test each behavior on its own feature branch after baseline Rockbox works.

Exit criteria:
- Lock works in Rockbox without risking device input lockout.
