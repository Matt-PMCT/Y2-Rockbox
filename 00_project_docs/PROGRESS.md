# Progress Log

Newest updates go at the top of this file.

## 2026-09-29 — V2.5 published and public assets anonymously verified

The exact qualified V2.5 release is public at
https://github.com/SPYCEMAGIC/Y2-Rockbox/releases/tag/v0.2.5-beta. An anonymous
GitHub re-download reproduced firmware SHA-256
`bbdd139a9a52f90570ef04dec4aeb143a361a1d28a90f7be6d37d44c554bee9a`
and corresponding-source SHA-256
`3873095f72f7be3925f9d538cd63e9e3fae060fc8b76020345fa68b5548bca41`.

V1 now retains its original firmware bytes under the canonical `rom_y2.zip`
asset name and is marked stable. V2 remains prerelease-only without a generic
full-ROM alias. The direct Y2 Rockbox catalogue change is a one-line manifest
update in upstream PR https://github.com/y1-community/Innioasis-Updater/pull/48;
no updater code is modified.

## 2026-09-29 — V2.5 public full-ROM passes macOS and Windows

The exact complete Stock-3.2FM-based `rom_y2.zip` passed both public
installation paths at 361,644,736 bytes and SHA-256
`bbdd139a9a52f90570ef04dec4aeb143a361a1d28a90f7be6d37d44c554bee9a`.
It retains official 3.2FM MBR/EBRs, preloader, SEC_RO, cache, userdata and
scatter bytes and replaces only the five physically qualified V2.5 images.

macOS passed the public Community Updater hand-off to the Innioasis Y2 Install
Tool, including complete readback, clean 28-second cold boot, MacClassic-Dark,
sleep/wake, USB safe eject/return and Stock 3.2FM route round trip.

Windows passed from a freshly restored Stock 3.2FM baseline through a clean
checkout of public Updater CE `310dd54`. SP Flash Tool sent all 529.72 MiB and
reported `Download Succeeded`, `All command exec done!`, and `Disconnect!`.
The updater GUI failed to parse that successful completion and showed a false
error; this upstream feedback defect is documented separately. The installed
firmware passed the same clean 28-second boot, theme, sleep/wake, USB and route
matrix. Publication of these exact bytes is authorized.

## 2026-09-28 — RC6 passes both platforms; deterministic final wrapper built

The exact RC6 qualification archive passed the complete clean Stock 3.2 to
Beta V2.5 Class A path on macOS and Windows. Both lanes completed the guarded
five-target write and mandatory readbacks, clean Rockbox and Stock routes,
Boot Settings round trips, sleep/wake, USB lifecycle and shutdown.

The deterministic final wrapper changes only `UPDATE-MANIFEST.json` and
`SHA256SUMS.txt`; all six flashable members are byte-identical to physically
passed RC6. Two independent builds reproduced the same 361,551,680-byte ZIP at
SHA-256 `de15535d9eb82fdcfa1215bae5c59ae01142a33b3a8a8e615668b851ae5fc7f2`.
Release validation passes 23/23. The Mac and Windows aliases are byte-identical
and use their guarded manual-selection filenames. `rom_y2.zip` remains
forbidden because the public generic route is not Class A safe.

The final wrapper remains private until this exact new hash is selected and
verified through the repinned guarded route. No firmware payload was rebuilt
and no device was accessed while creating it.

Both updater routes are now repinned to that exact wrapper. The final macOS
helper is 19,378,432 bytes at SHA-256
`3aee749ed7c2b923ede74163011f04843423a4df62dc18571ae49e1f2f4cece5`;
its offline validation and runtime import check pass without device access.
The combined guarded updater regression suite passes 46/46. The only remaining
gate is a manual-selection flash of the exact final wrapper.

## 2026-09-23 — RC6 frozen and offline-qualified for dual-platform physical test

RC6 fixes the clean-Stock RC5 artifact failure by isolating exactly seven Stock
components before Stock can draw on Rockbox/Boot Settings routes, with symmetric
restoration on the Stock route. Only boot and recovery differ from RC5.

The Mac and Windows qualification wrappers are byte-identical: 361,551,368
bytes, SHA-256
`8fe4d258ad70994f89113a873356402712b0c8ef258f4c1f6c6d372e510bfc54`.
Independent archive review and deterministic rebuild pass. The Mac validator
passes 9/9, the guarded updater tests pass 20/20, the reproducible helper and
launcher preflight pass, and the Windows guard accepts the exact non-public
five-target qualification lane. No device was accessed during these gates.

Firmware source is frozen at `ee669ca726c5d6dc20a8ffbaba818a9a19cfe6ed`;
updater source is frozen at `7c400bfe3f1324c1b11e71cfa18d55cac0e82737`.
Publication remains blocked until clean Stock 3.2-to-RC6 physical qualification
passes on both macOS and Windows.

## 2026-09-23 — Reset RC5 rejected on the clean-Stock distribution path

The exact frozen Beta V2.5 RC5 archive (SHA-256
`7711d46a9ae259bf2d3960fdaabeb2c4e69fb7f450594391969028f3f9de3cf8`)
passed guarded macOS writes and full readback for all five permitted targets,
but failed its first runtime boot after a genuine Stock 3.2.0 restore. Rockbox
root arrived at about 35 seconds with persistent Stock upper-right artifacts.

Live boot `975db835-e25a-4cf7-9d26-fcf1a756cad3` proved RC5's cleanup request
and ACK completed, yet RC5 omitted Stock's `UnmountSdcardReceiver` and
`StateBarService`. USB could therefore relaunch Stock and recreate its status
surface. More importantly, live PID, WindowManager and SurfaceFlinger absence
did not clear pixels already retained by the physical panel. Late cleanup and
elapsed settle are consequently not a redraw guarantee.

RC6 is constrained to boot.img/recovery.img and must perform bounded seven-
component Stock isolation on non-Stock routes as soon as Package Manager is
available, before `sys.boot_completed` and before Rockbox dispatch. Stock must
symmetrically re-enable all seven. See
`P20_20260923_V25_RC5_CLEAN_STOCK_FAILURE_RC6_PLAN.md`. Publication remains
blocked pending clean-Stock macOS and Windows qualification.

# 2026-09-20 — Reset RC1 Functionally Passed; RC2 Targets Title Artifact

Status: RC1 visually rejected; RC2 deterministic/offline-qualified for one guarded physical test; publication blocked

- RC1 reached a responsive Rockbox root in 28 seconds. Screen timeout, centre
  wake, power sleep/wake, USB mount, USB-off return and unplug behavior passed.
- Its upper-right artifact appeared only with the Rockbox title and cleared at
  the root, isolating the remaining failure to transition ordering.
- RC2 retains the physically tested RC1 payload and changes only
  `sbin/y2v36route.sh` and `sbin/y2v40routeguard.sh` in boot/recovery.
- The guard now requests a boot-ID-bound, bounded one-shot Stock cleanup after
  authenticating the title and reveals it only after the matching acknowledgment
  and a one-second compositor settle. Independent 45/75-second fail-open bounds
  remain intact.
- Exact RC2 package SHA-256:
  `3b309c2e449bf5426daaacb52c5a9921a4d603b0f8c2241e79211af433872ac2`.
- Focused validation and the guarded offline five-write/five-full-readback plan
  pass. There is no format, whole-USER erase, preloader write or protected
  overlap.
- Physical handoff:
  `00_project_docs/P20_20260920_V25_RESET_RC2_PHYSICAL_HANDOFF.md`.
- Publication remains blocked.

# 2026-09-13 — V16 Blocked Offline; V17 Bounded Overlay Guard Built

Status: V17 deterministic, independently audited, and qualified for one guarded physical test; publication blocked

- V15's boot/root behavior passed at 28 seconds without boot artifacts, but
  its two-second absence gate consumed the native Rockbox title and USB media
  broadcasts exposed the Stock `StateBarService` overlay.
- V16 was not flashed. Review found an inherited system-broker package
  force-stop and insufficient disconnect rearm evidence.
- V17 uses only current-boot-authorized, `/proc`-revalidated exact-PID cleanup
  in both the 100 ms USB monitor and Stock system broker. It caps suppression
  at 12 kills per session and rearms after five seconds of continuous physical
  disconnect. The USB screen requires two Stock-absence observations.
- The presentation guard now performs two 500 ms absence checks, intended to
  expose roughly one second of the authenticated native Rockbox title without
  delaying the root unnecessarily.
- V17 changes only two ramdisk scripts in boot/recovery and the system broker.
  It makes no package/component, userdata, shared-storage, or MicroSD mutation.
- Exact package SHA-256:
  `b09addf481b2f4adc1f576b31e6fae627d33b9f05b7efa4ee3498b8c1c642531`.
  Two deterministic builds matched and focused validation passes 46/46.
- The corrected guarded writer is bound to V17's decoded ANDROID SHA-256
  `2a8e20c16c6ca2be37c82a0b6fac96497bac8dda272a1b2a52358a87d18ddbf7`.
  Its offline plan is exactly five writes/five full readbacks, no format,
  no whole-USER erase, no preloader write, and zero protected overlaps.
- Independent review passed V17 for one controlled physical test and confirmed
  the wrong-token path rejects before device access. Remaining timing risks
  require physical checks of title visibility, USB artifacts/return, and sleep.
- Physical handoff:
  `00_project_docs/BETA_V2_5_V17_BOUNDED_OVERLAY_GUARD_PHYSICAL_TEST_HANDOFF.md`.
- Publication remains blocked.

# 2026-09-13 — V15 Clean Boot Passed; V16 USB-Overlay Guard Built

Status: V15 rejected for USB artifacts; V16 deterministic/offline-qualified and awaiting guarded physical flash

- V15 reached a clean, responsive Rockbox root in 28 seconds with working
  screen timeout and power sleep. No root artifacts appeared, but the title
  was not visibly held and plugging in USB exposed upper artifacts.
- Current-boot evidence proves the title guard consumed the entire native
  2.5-second title dwell. USB media broadcasts then repeatedly relaunched
  Stock 3.2 and its `StateBarService` faster than the inherited one-second
  package-level guard reacted.
- V16 retains two pre-reveal absence checks at 500 ms intervals and replaces
  the USB guard with 100 ms, current-boot-authorized, exact-PID suppression.
  It makes no persistent package/component changes and does not touch user
  storage.
- V16 changes only `sbin/y2v40routeguard.sh` and `sbin/y2v39usbguard.sh` in
  boot/recovery. Stock 3.2.0 system, Rockbox APK/native runtime, LK, logo, and
  all other payloads are byte-identical to V15.
- Exact package SHA-256:
  `efda0da2e15f0e4e09c6882ac57d08499278dea9d3cd21e98b90a798f348cb13`.
  Three builds matched and focused validation passes 45/45.
- The locked plan remains Class A, no-format, state-preserving, exactly five
  targets/five full readbacks, with zero protected overlaps. Publication is
  blocked.
- Physical handoff:
  `00_project_docs/BETA_V2_5_V16_USB_OVERLAY_GUARD_PHYSICAL_TEST_HANDOFF.md`.

# 2026-09-13 — V14 Overlay Cause Proven; V15 Test Candidate Built

Status: V14 physically rejected; V15 deterministic/offline-qualified and awaiting guarded physical flash

- V14 reached responsive Rockbox root in about 25 seconds with working screen
  timeout and USB, but upper-right artifacts began at the Rockbox title and
  remained in the root UI.
- Current-boot evidence is preserved under
  `build-intermediates/beta-v2.5-v14-physical-artifacts-20260913/`.
- A simultaneous 480x360 Android screenshot was clean while the panel showed
  artifacts. Logcat records Stock 3.2 `Y1Application` starting
  `StateBarService`, and later records its vendor-window death when the USB
  broker removes `com.innioasis.y2`. This proves a separate Stock overlay,
  not corrupt Rockbox framebuffer pixels.
- Binary audit confirms Rockbox APK/native, bootanimation, display/compositor
  libraries, LK, and logo are unchanged from the accepted Beta V2 equivalents.
- V14's intended 750 ms `toolbox usleep` measured only about 50 ms; it has been
  removed rather than extended.
- V15 changes only `sbin/y2v40routeguard.sh` inside boot and recovery. On the
  Rockbox route only, it keeps bootanimation visible, kills only exact hidden
  Stock PIDs if present, requires two consecutive absent observations, and revalidates
  current-boot route/title authority before revealing Rockbox. It does not
  set package-stopped state, disable components, clear data, alter the Stock
  route, or touch user media. Its eight-attempt budget is global and cannot be
  restarted by the presentation loop.
- V15 package SHA-256:
  `80c72963892a4cb747b648554ccd3cd4fc3bc7ff93bae7cb32a6b554c605cdfc`.
- Two deterministic rebuilds matched. Focused validation passes 61/61. The
  guarded plan retains exactly five writes/five full readbacks and zero
  protected overlaps; wrong-token execution is rejected.
- Physical handoff:
  `00_project_docs/BETA_V2_5_V15_OVERLAY_QUIESCE_PHYSICAL_TEST_HANDOFF.md`.
- Publication remains blocked.

# 2026-09-13 — V13 Runtime Path Passed; V14 Presentation Repair Built

Status: V13 presentation-rejected; V14 test-only candidate awaiting guarded physical flash

- V13 proved the corrected clean-Stock route ordering: live capture showed
  `sys.boot_completed=1`, `mBootCompleted=true`, User 0 `RUNNING`, responsive
  Rockbox, working screen timeout and power sleep, an attached USB
  mass-storage LUN, clean USB-off return, and normal power-off.
- V13 still showed transient upper-edge artifacts. Its current-boot final title
  authenticated at uptime 19.22 seconds and presentation released at 19.28,
  while clean accepted evidence allowed at least about 654 ms of compositor
  time.
- V14 changes only `sbin/y2v40routeguard.sh` in boot and recovery. It waits a
  bounded 750 ms after the authenticated protocol-v3 Rockbox title record,
  then revalidates the physical route, effective route, dispatch boot ID, and
  title record before releasing the animation.
- Exact V14 package SHA-256 is
  `7008F885D6EE28B2B23F9A413532DD94D78E893BCC02C6E67F13ECD0703030A4`.
  It rebuilt byte-identically twice; focused validation passes `58/58`.
- The package is Class A state-preserving, five-target, no-format, and remains
  explicitly blocked from publication. Stock 3.2, the accepted Beta V2 APK and
  native runtime, route dispatcher, USB policy, logo, and animation are
  unchanged from the fully read-back V13 candidate.
- Handoff: `BETA_V2_5_V14_PHYSICAL_TEST_HANDOFF.md`.

# 2026-09-12 — V7 Clean-State Failure Isolated; V8 Internal Diagnostic Ready

Status: V7 rejected; V8 diagnostic-only image awaits controlled clean-state test

- The exact V7 baseline failed on its first boot from pristine Stock 3.2.0:
  expected early presentation, about 55 seconds of animation, a glitch, then a
  black screen with no Rockbox title or root.
- The failed state exposed no ADB or enumerated USB device to the Mac. This
  invalidates USB as the sole first-failure evidence path.
- The current cause hypothesis is a successful route dispatch before Stock
  finishes pristine-data framework reconciliation, followed by a framework
  restart after the one-shot dispatcher has exited.
- V8 waits boundedly for final Android boot completion before routing and adds a
  120-second logger mirrored to internal shared storage at
  `/storage/sdcard0/RBOX_TEST_LOGS/<boot-id>/`; it does not require or modify a
  MicroSD card.
- The exact test-only package is 361,554,860 bytes with SHA-256
  `4E48ABBD41A0A20B286E838B9F79DE633FC7B8F4C30BF8A90BCEC7FA7E9EF6BB`.
  It repeat-builds byte-identically, passes focused validation `30/30`, and its
  five-target guarded writer passes offline validation.
- A clean official Stock 3.2.0 restore followed directly by V8, without first
  booting Stock, is the required next physical test. Publication remains
  blocked.
- Handoff: `P20_20260912_V7_FAILURE_AND_V8_INTERNAL_DIAGNOSTIC_HANDOFF.md`.

# 2026-09-01 — Mandatory Cross-Beta Updater Safety Gate Added

Status: Beta V2 runtime retained; every public flash installer remains blocked

- Added `BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md` as mandatory reading for
  every current and future beta release/tester compile and packaging cycle.
- The gate records both Windows failures, rejected artifact hashes, file/image
  types, update-versus-recovery boundaries, prohibited format/cleanup behavior,
  exact-path physical qualification, atomic publication order, stop conditions,
  and a mandatory release acknowledgement template.
- `AGENTS.md` and `CODEX.md` now require the gate before beta work. The Beta V2
  checklist adds a new release-blocking public-installer gate.
- The former updater-format approval is explicitly superseded. Deterministic
  bytes and a physically accepted runtime no longer count as public-installer
  acceptance.
- Project-owned flash assets remain withdrawn. Community mirror removal request
  `y1-community/rockbox-y2-rom#1` and emergency catalogue-removal PR
  `y1-community/Innioasis-Updater#44` remain open.

# 2026-09-01 — Public Updater Packaging Hotfix Contained and Built

Status: unsafe assets withdrawn; corrected packages repeat-verified offline;
physical public-updater validation pending

- A public Updater CE Windows install reported a non-bootable result and
  recovered through another complete firmware image.
- Root cause is the mismatch between Updater CE's `FormatAll` workflow and the
  published package's five-target state-preserving development scatter.
- Both flashable Beta V2 ZIPs were immediately removed from GitHub release
  `v0.2.0-beta`. Updater CE PR #42 was closed with a safety warning and its
  fork branch was deleted. No public release notes or documentation changed.
- Corrected packages enable the complete twelve supplied full-install
  partitions while retaining every accepted firmware payload byte-for-byte.
- Two builds reproduce sparse package SHA-256 `0B75B269...6F1CA` and CE
  package SHA-256 `6ACCB71D...8D46`; dedicated validation passes `16/16` with
  no device access.
- Re-upload and a fresh catalogue PR remain blocked until exact-package
  physical validation through the actual public updater workflow.
- The corrected CE candidate and checksum are isolated in a conspicuously
  labelled test-only prerelease for the original Windows tester. GitHub's
  server digest matches `6ACCB71D...8D46`; the normal release remains without
  either flashable ZIP and no updater catalogue points at the test asset.
- This initial correction was later physically rejected. The complete retained
  incident and prevention record is now
  `BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md`.

# 2026-09-01 — Beta V2 Published on GitHub

Status: GitHub release, source, tracker, discussion and Updater CE PR public;
Reddit and Ko-fi account posting awaiting an authenticated browser session

- Public prerelease:
  <https://github.com/SPYCEMAGIC/Y2-Rockbox/releases/tag/v0.2.0-beta>.
- The clean public source snapshot is commit
  `A2FDF49DD89BC17EE59E0009374DD775624363A4`; tag
  `v0.2.0-beta` points to that reviewed history without exposing the private
  development graph.
- All 14 GitHub release assets report state `uploaded`. GitHub's
  server-computed SHA-256 digests match every local artifact, including sparse
  firmware `B9F0A445...7D026E`, `rom_y2.zip`
  `22195AB5...EB2A46`, and source archive
  `E5958749...8729BC`.
- The exact Rockbox source commit
  `5073CC9D380F8D01016ACE6DCEEA89E0684038C1` is public in
  `SPYCEMAGIC/rockbox-y1` and referenced by the public parent submodule.
- Beta V2 feedback is consolidated in issue #9. Superseded Beta V1 trackers
  #1, #2, #4 and #5 were updated and closed. Issue #6 remains open until the
  updater catalogue change lands; reporter retest issue #7 remains open.
- Discussion #8 is now titled `Beta V2 is live` and contains the release
  link, highlights, tracker and announcement image.
- `y1-community/Innioasis-Updater#42` contains the corrected final
  `rom_y2.zip` identity and is ready for review.
- Reddit and Ko-fi drafts plus PNG artwork are complete under the final local
  release directory. This runtime had neither an authenticated social tab nor
  its required browser-control component, so those two account-backed posts
  were not falsely recorded as published.
- Detailed public-state record:
  `BETA_V2_PUBLICATION_RECORD_20260901.md`.

# 2026-09-01 — Beta V2 Release Gates Complete

Status: physically accepted; superseded by the published-release entry above

- P17 is merged into local `main`. The accepted Rockbox commit
  `5073CC9D380F8D01016ACE6DCEEA89E0684038C1` is now published in the new
  `SPYCEMAGIC/rockbox-y1` fork referenced by `.gitmodules`.
- The merged-source release directory contains the physically accepted sparse
  package, byte-identical repeat-built Updater CE package, complete source
  snapshot, legacy updater, checksums, guide, notes, license and public
  packaging manifest.
- The release-directory validator passes `12/12` with no device access.
- Repository release gates and owner shipment approval are complete. The
  immutable source snapshot, GitHub prerelease, issue/discussion updates and
  Updater CE PR were subsequently published as recorded above.

# 2026-09-01 — P17 Centre Context V1 Physically Passed

Status: corrected Beta V2 runtime accepted; final release assembly in progress

- The exact candidate flashed through the hash-bound five-target writer.
  Exact device/table probes passed; UBOOT, BOOTIMG, RECOVERY, LOGO and ANDROID
  all passed complete readback; `STEP:DONE`, `PROGRESS:100` and exit code `0`
  were recorded.
- ANDROID readback SHA-256 was
  `805ED8A23E1DF13867C5EE789117CA90C6680779D20DD8884AD413DDD98FB00C`.
  Flash log SHA-256 was
  `988878D232894558A84FE471E711F3547F79D81FCBF081DFB857DFEAA4333247`.
- Short Centre pause/resume, the standard long-Centre context menu with
  Bookmarks and no release select-through, Power sleep with uninterrupted
  audio, direct Centre wake, short Back to root and long Back to Database all
  passed.
- A final no-button cold boot reached clean responsive Rockbox root in 28
  seconds with no artifacts. P17 Centre Context V1 is physically accepted.
- The canonical Updater CE package was independently derived twice and
  compared byte-for-byte at SHA-256
  `22195AB5EF775585D73929C05B2FED28BB497C150705A91CC484A02308EB2A46`.
  Its raw `system.img` exactly matches the physical ANDROID readback.
- Evidence: `Progress logs/p17-final-release-evidence/evidence-summary.md`.

# 2026-09-01 — P17 Centre Context V1 Ready for Exact Physical Test

Status: exact corrected candidate hash-bound; physical approval required

- The corrected APK uses version code 127 so Android 4.4 cannot retain the
  accepted build's version-126 compiled classes. APK SHA-256 is
  `B4A1F9D6...E3315B08`; the accepted native core and complete resource archive
  remain byte-identical.
- Complete extracted-system comparison proves only
  `/system/app/Rockbox.apk` changes. The complete firmware delta is ANDROID
  only; UBOOT, boot, recovery, logo, partition tables, cache and userdata are
  exact accepted P15/P16 bytes.
- Two independent APK builds and two complete package assemblies compared
  byte-identically. Exact candidate SHA-256 is
  `B9F0A4459B3C3DE0E9F5A6C99EC2F3246492EA065E43FF5996A5BEB0777D026E`.
- Focused offline validation passes `18/18`; the hash-bound five-target
  state-preserving writer passes `5/5` and pins the complete ANDROID readback
  to `805ED8A2...98FB00C`. No device was accessed.
- Handoff: `P17_CENTRE_CONTEXT_V1_PHYSICAL_TEST_HANDOFF.md`.

# 2026-09-01 — P17 Long-Centre Physical Failure Isolated and Repaired in Source

Status: prior exact final candidate superseded; corrected candidate build required

- The exact P15/P16 runtime failed the remaining P17 input gate: holding Centre
  from Now Playing did not open the standard context menu. Short Centre,
  Centre wake, short Back/Menu and long Back/Menu had already passed.
- The feature was intended for Beta V2 and entered the parent repository on
  2026-08-22 at `6168F11`, backed by Rockbox commit `1DC8D4B`. The WPS keymap
  was present in the installed source lineage, but its Android transport had
  never received physical acceptance.
- Root cause: the framebuffer withheld the initial Centre down for wake-only
  safety, then emitted only `BUTTON_DPAD_CENTER|BUTTON_REPEAT`. Rockbox's WPS
  context mapping requires the immediately preceding plain Centre down, so the
  repeat could not match.
- The focused repair preserves the accepted short-Centre and orphan-wake paths,
  emits a deterministic down/repeat pair at the one-second timer, consumes
  Android's device-dependent Centre repeats, and emits the matching release.
  Now Playing navigation passes `13/13`; Centre-wake source regression passes
  `12/12`. No device was accessed.
- Because this is a runtime source change, the earlier P17 package and both
  release-format hashes are superseded for shipment. A fresh deterministic APK,
  system image and five-target package must be built and physically tested.

# 2026-09-01 — P17 Exact Final Candidate Reproduced and Validated

Status: superseded by the P17 long-Centre runtime repair

- Reconstructed the exact physically accepted P15/P16 runtime twice from its
  locked predecessor and deterministic guard delta. Both builds were
  byte-identical at 362,416,571 bytes and SHA-256
  `D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5`.
- The P17 offline release validator passes `8/8` with
  `device_accessed: false` and `physical_execution_started: false`. It confirms
  package integrity, reproducibility, guarded writer identity/range controls,
  five-target full readback, protected-partition exclusions, and the exact-hash
  P16 physical/recovery evidence.
- P16 was the final installation of these exact bytes. Its writer excluded
  USERDATA and CACHE, protected ranges compared byte-identically, and the
  retained settings, SD playback, database/media behavior and route state all
  passed after installation.
- A final no-button cold boot again reached clean Rockbox root in 28 seconds
  with no artifacts. Final Centre wake passed with uninterrupted audio, direct
  return to Now Playing and no select-through. Short Back/Menu returned
  directly to the Rockbox root and long Back/Menu returned to the previous
  Database context. The remaining P17 physical work is the long-Centre Now
  Playing context-menu regression.
- Evidence: `Progress logs/p17-final-release-evidence/evidence-summary.md`.

# 2026-09-01 — P16 V2 Stock Rollback and Recovery Physically Passed

Status: P16 accepted for Beta V2; P17 may begin

- Guarded official Stock rollback and the isolated exact accepted-runtime
  reinstall both preserved protected device state. The final comparator exited
  0 with `pass-byte-identical-protected-ranges`; private device-unique reports
  remain under ignored `local-inputs`.
- The accepted-runtime writer passed exact Y2/eMMC identity, all five writes,
  full readback of all five targets, `STEP:DONE`, `PROGRESS:100`, and exit code
  0. The full ANDROID readback matched the accepted image.
- The read-only BROM capture leaves the Y2 in DA state because it performs zero
  resets. One physical pinhole reset is now recorded as the required hardware
  boundary before runtime testing.
- The valid no-button run reached clean responsive Rockbox root in 28 seconds.
  Sleep/wake, timeout sleep, SD playback, volume, track skip and the complete
  Rockbox USB lifecycle passed.
- Volume-Up Stock and its complete USB lifecycle passed. Three consecutive
  Volume-Down Boot Settings cold boots, saved Stock, saved Rockbox and final
  sleep/wake passed; Rockbox remains selected.
- The known imperfect power-down animation remains accepted for Beta V2 and
  deferred to Beta V3.
- Evidence: `Progress logs/p16-v2-physical-pass/evidence-summary.md`.

# 2026-08-31 — P15 V3 Physically Passed

Status: P15 accepted for Beta V2 and merged into `main`

- The exact V3 candidate flashed with `STEP:DONE` / `PROGRESS:100`, exact Y2
  identity and partition-table probes, and full UBOOT/boot/recovery/logo/Android
  readback.
- No-button Rockbox retained the accepted clean under-30-second P14 launch and
  complete sleep/wake behavior.
- Active Rockbox USB remained artifact-free beyond ten seconds. Disable,
  cable-attached wait, unplug, reconnect and the second unplug were clean, with
  no crash popup or foreground regression.
- Stock boot and its full USB lifecycle remained clean and independent.
- Three consecutive powered-off Boot Settings entries passed without a loop or
  pinhole reset. Saved Stock and saved Rockbox dispatch both passed.
- Returned SD evidence was readable and contained no fatal route, USB or Stock
  event contradicting the physical result.
- The final power-down animation was visually imperfect, but shutdown
  completed. The project owner accepted this for Beta V2 and explicitly moved
  repeated power-down-animation verification and polish to Beta V3.
- Evidence: `Progress logs/p15-v3-physical-pass/evidence-summary.md`.

# 2026-08-30 — P15 V3 Active USB Suppression Ready

Status: exact V3 candidate ready for physical test; no device action

- Root cause was narrowed to Overlay V7's one-shot disconnect cleanup. Media
  broadcasts could restart the vendor `Y1Application`/`StateBarService` after
  that edge while the Rockbox cable-session latch remained active.
- V3 changes only `sbin/y2v39usbguard.sh` in boot and recovery relative to V2.
  It suppresses a running vendor process before SystemUI USB Storage is shown
  and whenever it reappears throughout the complete Rockbox-only latched
  session and five-poll physical-unplug rearm window.
- Stock route cannot enter the new suppression path. V2's P14 presentation,
  persistent return broker, accepted Overlay V7 latch, system/Stock/Rockbox,
  cache and userdata remain unchanged.
- Candidate SHA-256:
  `D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5`.
  Two assemblies were byte-identical; focused validation passes `19/19`.
- The hash-bound state-preserving writer passes `5/5` with identical offline
  preflights, exact Y2 identity/range guards and full five-target readback.
- The physical matrix requires artifact-free active Rockbox USB, clean V2
  return/reconnect behavior, unchanged Stock USB, and three consecutive cold
  Boot Settings entries because V2 produced one intermittent pre-Android loop.
- Handoff: `P15_V3_PHYSICAL_TEST_HANDOFF.md`.

# 2026-08-30 — P15 V2 Rejected; Active USB Overlay Root Cause Isolated

Status: P15 V2 physical fail; V3 required

- The exact V2 candidate flashed with `STEP:DONE` / `PROGRESS:100` and full
  readback. No-button P14 presentation, responsive root and sleep/wake passed.
- V2 fixed V1's USB return/unplug failure: disabling storage returned cleanly,
  the cable could remain connected and then be removed without artifacts,
  foreground regression or `Unfortunately, Y1 has stopped`, and reconnect
  opened USB Storage exactly once.
- V2 still failed while Rockbox USB Storage was actively enabled: the
  upper-right vendor strip appeared and persisted. Active Stock USB remained
  clean, proving the shared SystemUI activity is not the limitation.
- Source and SD evidence isolate the remaining gap. The privileged hidden-Stock
  force-stop is requested only after Rockbox USB return; it is never requested
  at active Rockbox USB entry, so `Y1Application` can keep its always-on
  `StateBarService` above the USB screen.
- Stock boot/USB and saved Stock/Rockbox dispatch otherwise passed. One
  Volume-Down cold boot looped before Android logging and required a pinhole
  reset; the immediate retry passed, so V3 must repeat this check.
- V3 must add route-scoped hidden-Stock suppression at active Rockbox USB entry
  without modifying Stock behavior, SystemUI USB ownership, the accepted V7
  session latch or V2's now-clean return/unplug path.
- Evidence: `Progress logs/p15-v2-physical-failure/evidence-summary.md`.

# 2026-08-30 — P15 V2 Repair Built and Hash-Bound

Status: P15 V2 ready for physical test; no device action

- Restored the privileged system-broker `ready|poll` lifecycle only after P14
  presentation release on Rockbox and Boot Settings routes. Stock retains its
  accepted isolation-and-exit behavior.
- Only `sbin/y2v40routeguard.sh` changes inside `boot.img` and `recovery.img`.
  P14 presentation logic, Overlay V7 USB guard, route script, system/Stock,
  LK/logo, cache and userdata remain exact accepted P14 V8 runtime bytes.
- Candidate SHA-256:
  `ABCC0FE6BD61BD7CCFA805E76718CACF852D867F8D85C69AFA493B405E36BAD5`.
- Two source assemblies were reproducible at each locked source revision; the
  final candidate is bound to source commit
  `77ccfc06182e1e3770a9b3d5e5942009a31ea3ba`.
- Focused validation passes `20/20`. The hash-bound, state-preserving writer
  passes `5/5` with two identical offline preflights, exact Y2 identity/range
  guards, and full readback of all five written targets.
- The writer preserves preloader, MBR/EBR, SEC_RO, cache and userdata. No Y2
  was accessed during build or validation.

# 2026-08-30 — P15 V1 USB Failure Isolated; V2 Repair In Development

Status: P15 V1 rejected physically; no V2 device action

- P14's no-button boot, responsive root, and sleep/wake passed the P15 V1
  regression, but USB return exposed upper-right vendor artifacts and unplug
  produced `Unfortunately, Y1 has stopped`.
- SD evidence records hidden-Stock cleanup request `56433856`, no privileged
  acknowledgement, a six-second fail-open, and the later vendor popup path.
- The accepted Overlay V7 USB guard is unchanged. The privileged system broker
  is also byte-identical between P12 and P14. P14's replacement presentation
  guard removed the persistent broker `ready|poll` calls and exited at title
  release, leaving the cleanup mailbox unserviced.
- P15 V2 restores the broker only after P14 presentation has completed, so the
  accepted under-30-second animation/title/root path is not put back on the
  slower P12 boot guard. Stock keeps its existing isolation-and-exit path.
- V2 is restricted to `sbin/y2v40routeguard.sh` in `boot.img` and
  `recovery.img`; system, USB guard, route script, Stock, cache and userdata
  must remain exact P14 V8.

# 2026-08-29 — P15 V1 Final Cross-Route Regression Ready

- Started fresh branch `beta2/04-rockbox-stock-overlay-suppression` from current
  local `main` `2ce18f46ff99315360d57ab5fcc2fafd6d0a0d33` with Rockbox submodule
  `4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab`.
- Rebuilt the complete P14 V8 runtime. Its APK remains exact at
  `E76B3DB371F73B1AABAE57F1CE10C12065AE2E9055B13910AC1D9D7704352F88`;
  every firmware payload is byte-identical to physically accepted P14 V8.
- P15 adds only regression metadata. Its runtime delta from accepted P14 is
  empty, so the accepted runtime already installed on the Y2 is the exact P15
  test runtime and no flash is required.
- Two complete assemblies reproduced candidate SHA-256
  `94076154E3CE383323DD3EA115FE4296E4B1B25EF0EA6AE86CB51325B2D0E467`.
  Focused P15 validation passes `16/16`; no device was accessed.
- The remaining physical matrix covers clean Rockbox fullscreen ownership, the
  Rockbox USB session latch/rearm lifecycle, Stock boot/media scan/USB, Boot
  Settings and saved-route dispatch, sleep/wake, and absence of artifacts,
  black stranding, Stock overlays, or Y1 crash popups. P15 is ready, not passed.

# 2026-08-29 — P14 V8 Physically Passed

- Exact candidate SHA-256
  `3FEB37A830A10B9677145B4282415F46A5017F475D69A6629E7848D0BE91E689`
  flashed with `STEP:DONE` / `PROGRESS:100` and full readback of all five
  state-preserving targets.
- Frame review of `IMG_3128.MOV` records first visible SPYCE at 2.9 seconds,
  motion at 10.8 seconds, complete Rockbox title at 25.8–27.9 seconds, and a
  clean responsive root at 28.0 seconds.
- The sequence has no dimming, black gap, freeze, restart, upper-right artifact,
  or title contamination. Root navigation responds immediately and two
  short-Power sleep/wake cycles succeed.
- Current-boot SD evidence records authenticated title release, native root
  readiness, one one-shot Android destination haptic, no rapid Rockbox failure,
  and preserved theme, database, media, and resources.
- The project owner accepted the physical result. P14 is passed and merged;
  P15 is the next Beta V2 gate.

# 2026-08-29 — P14 V7 Stable Benchmark; V8 Title Candidate Ready

- `IMG_3127.MOV` establishes the V7 rollback benchmark: first visible SPYCE at
  about 2.73 seconds, motion around 10.4 seconds, and clean responsive Rockbox
  root around 26.48 seconds. Brightness stays constant, the handoff is clean,
  and short-Power sleep/wake works. The required Rockbox title is not visible.
- SD chronology proves a timing race rather than a failed title render. The
  complete title is posted at uptime 21.155, the authenticated guard releases
  animation at about 22.39, and root is drawn at 22.475. V7's 1.25-second hold
  therefore leaves only about 85 ms of exposed title.
- V8 retains V7's route, animation, brightness, haptic, sleep/wake, and clean
  root behavior and changes only the native title hold to 2.5 seconds. The
  measured path predicts about 1.265 visible title seconds and root around
  27.73 seconds.
- Two independent builds reproduced package SHA-256
  `3FEB37A830A10B9677145B4282415F46A5017F475D69A6629E7848D0BE91E689`
  and APK SHA-256
  `E76B3DB371F73B1AABAE57F1CE10C12065AE2E9055B13910AC1D9D7704352F88`.
  Focused validation passes `27/27`; the state-preserving guarded writer passes
  `7/7`; no device was accessed. V8 is ready for the P14 physical gate.

# 2026-08-29 — P14 V6 Transport Failure Proven; V7 Ready

- `IMG_3126.MOV` measures first visible SPYCE around 4 seconds, motion around
  10 seconds, and responsive Rockbox root around 58 seconds. Sleep/wake passes,
  but V6 fails duration, title, constant-brightness, and two-haptic gates.
- Current-boot SD evidence proves package readiness at uptime 14.01,
  authenticated Rockbox dispatch around 18.75, and no authenticated title
  release. Presentation remains hidden until the 45-cycle foreground fail-open
  at uptime 53.10.
- V7 supplies the canonical KitKat runtime environment to the init `content`
  client so it can read the boot-ID-authenticated provider mailbox. It also
  replaces the brightness-changing screen wake lock with a CPU-only wake lock;
  the native animation is the sole panel-brightness owner.
- The existing final Rockbox haptic remains one-shot and the complete title is
  still posted for 1.25 seconds before the clean root draw.
- APK and complete package were rebuilt twice byte-identically. Exact package
  SHA-256 is
  `6D498BABA0AE5A80229C0772AE5EC586553BB02DFBB80228EAE4376F718A999A`;
  focused validation passes `26/26`, guarded-writer validation passes `7/7`,
  and no device was accessed. V7 is ready for the complete P14 physical gate.

# 2026-08-29 — P14 V5 Route Race Proven; State-Preserving V6 Ready

- V5 physically failed with more than two minutes of animation and no Rockbox;
  the operator stopped it with the pinhole reset.
- SD evidence proves route dispatch completed at uptime 18.65 seconds. The
  isolated `:route` process had already cached `route=unset`, then silently
  rejected the Rockbox service start at uptime 18.715. No authorization,
  activity, native-core, title, or root marker followed.
- V6 carries the authenticated route and boot ID directly into the non-exported
  service, refreshes the route session within `:route`, logs every rejection,
  and adds one two-second HOME fallback if service authorization is missing.
- The final title dwell is reduced to approximately one second. The accepted
  P12 features, V5 brightness/sleep lifecycle, and five-target state-preserving
  writer remain intact.
- Exact V6 package SHA-256 is
  `59449B90B05DE4B99344C9F0522C781EB23EF6A9180B549300B700B3A057960F`;
  APK SHA-256 is
  `E265377262D86B6DB22D1C39C0C752B63ECE26B9CF912016B54FDCC69ED273B8`.
  Focused validation passes `24/24`; guarded-writer validation passes `7/7`;
  no device was accessed. V6 is ready for the complete P14 physical gate.

# 2026-08-28 — P14 V4 Physical Failure Diagnosed; V5 Not Built

- `IMG_3125.MOV` reaches first SPYCE at about 3.0 seconds, dims around 57
  seconds, shows the title around 66.5 seconds, and reaches a title-contaminated
  root around 68.5 seconds. The first sleep/wake test then failed.
- The route log proves `am start -W` blocked for 33.834 seconds and dispatch
  was not acknowledged until uptime 57.59. The presentation guard subsequently
  missed valid provider readiness and released through its diagnostic
  foreground fail-open at uptime 62.13.
- Root contamination is stale native title pixels: the title backing buffer is
  never cleared before the root menu's partial first draw.
- Dimming is Android's normal screen timeout while no visible window owns
  `KEEP_SCREEN_ON`; the bounded boot-presentation wake-lock design already
  exists as isolated prior work.
- V4's 12-target writer rewrote both `CACHE` and `USRDATA`, resetting the saved
  clock and triggering slow first-boot package/dex work. Historical five-target
  V17 preserved state and physically reached responsive root in 26 seconds.
- Under 30 seconds remains achievable for a state-preserving update and normal
  cold boot. V5 must use a five-target writer, a real package-readiness probe,
  one nonblocking authenticated HOME dispatch, a bounded authenticated ready
  query, a boot-only wake lock, a clean title-to-root backing-buffer handoff,
  and sleep-aware Firmware Home behavior. No V5 was built during diagnosis.

# 2026-08-28 — P14 V3 Physical Failure Proven; V4 Ready

- `IMG_3124.MOV` measures first SPYCE at about 3.0 seconds, animation at 10.5
  seconds, the complete Rockbox title at about 66.5 seconds, and a lit black
  screen from about 68.5 seconds through the 92.408-second end. Rockbox root
  never appeared, so V3 is rejected despite its good title frame and dwell.
- The SD marker records `rapidRockboxFailures=2` and `relaunchBlocked=true`.
  The black surface was the existing process-loss safety shield.
- V3 changed three `org.rockbox` components with `pm enable` after acknowledged
  HOME dispatch. Android 4.4 performs that operation without `DONT_KILL_APP`,
  allowing Package Manager to kill the running package. This accounts for the
  two rapid losses.
- V4 retains the V3 native title path byte-for-byte, repairs Rockbox component
  state before launch, allows one supported second for package changes to
  settle, and prohibits post-launch Rockbox package mutation.
- Two builds reproduced package SHA-256
  `ADFE9551B2224D65CEB7EADF6BAFC70A4274DC700F96D455546EC43EF1B2C345`
  and APK SHA-256
  `BB393731E6209F11F995F8D8870BDE43A5E5631ECC554AC85A71B684D4E3794B`.
  Focused validation passes `26/26`; guarded-writer validation passes `7/7`;
  no physical/device action occurred. V4 is ready for physical test, not
  passed.

# 2026-08-28 — P14 V2 Rejected; Root-Cause-Driven V3 Ready

- `IMG_3120.MOV` proves V2 never reached Rockbox through 110.215 seconds and
  produced extra haptics. SD evidence records 646 nominal readiness retries in
  roughly 61 seconds.
- The decisive fault was `toolbox usleep`: official Android 4.4 toolbox has no
  such command, so the supposed half-second delays returned immediately and
  hammered package/provider services during startup.
- V2 also marked the early Rockbox logo as title-ready even though upstream
  startup still had storage, settings, and database initialization remaining.
- V3 uses supported one-second sleeps, removes repeated package dumps and
  storage probes from pre-dispatch, bounds provider queries, dispatches HOME
  before noncritical policy, and publishes the complete title only at the final
  pre-root point. Its destination haptic is one-shot per boot.
- Two builds reproduced the exact package SHA-256
  `BE729DD4F70030A114CC0FD9BDEBDB8B5648B71FA750F35500381D027F4A8286`
  and APK SHA-256
  `D5D3410602ADC3067ED8443779B1B4ADAF2759276AA45F2677EE7788860CA7F0`.
  Focused validation passes `26/26`; the guarded writer passes `7/7`; no device
  was accessed. P14 V3 is ready for physical test, not passed.

# 2026-08-27 — P14 V2 Corrected Candidate Ready

- Replaced V1's known-broken app-private title file with a boot-ID-bound
  `title_ready` endpoint in the existing isolated Binder provider.
- Restored registered-component, writable-primary-storage, acknowledged launch,
  and dispatch-retry correctness while leaving P12 feature/runtime work intact.
- Removed the timer-only presentation release that exposed the blank Android
  surface in `IMG_3119.MOV`.
- Retained post-foreground Stock isolation and the two-haptic route contract.
- Complete package reproduced byte-for-byte twice at
  `65DA82FA...9DDE09`; focused validation passes `22/22`; guarded writer
  validation passes `7/7`; no device access occurred.

# 2026-08-27 — P14 V1 Physical Failure and V2 Root Cause

- Exact P14 V1 was rejected physically. Video `IMG_3119.MOV` shows animation
  until about 60 seconds, lit black by about 65 seconds, vendor status icons
  over the blank surface by about 75 seconds, and no Rockbox title/root through
  the 91.528-second recording.
- The SD card has no P14 export or fresh Rockbox completion marker.
- Root cause 1: the V1 fast route removed P12's package-component, writable
  storage, acknowledged-dispatch, and retry correctness gates.
- Root cause 2: the V1 title signal crossed directly from app-private storage
  to `init_shell`, the same transport already proved broken by V81/V82 and
  replaced with Binder IPC in V83.
- V2 work is limited to a boot-ID-authenticated provider title signal, proven
  component/storage readiness, acknowledged route dispatch, and removal of the
  timer-only blank-surface release.

# 2026-08-27 — P14 V1 Deterministic Candidate Ready

Status: **Ready for test**; physical execution not started

- Built P14 V1 from current local `main` `4a6e436` and the exact accepted P12
  package `1127A6E7...BC491`; no rejected P13 FM work is present.
- The visible contract is now native animation, complete Rockbox title for one
  second, then Rockbox root. A boot-ID-authenticated title marker owns the
  animation release; presentation fails open at 35 seconds and cannot own the
  Rockbox launch gate.
- The authenticated Rockbox HOME path no longer blocks on package dumps,
  synchronous `am -W`, storage evidence copies, or sync. The native animation
  was reduced from three identical 39-frame cycles to one continuously looped
  cycle without changing its pixels or frame rate.
- Two full assemblies reproduced the exact 362,405,972-byte candidate at
  SHA-256 `EC9C96EB...6D7CFC`; APK SHA-256 is `EFCDCB2A...2FF16`.
- Focused validation passes `29/29`; the hash-bound guarded writer passes
  `7/7`, preserves the accepted 12-write/protected-range-safe contract, and
  did not access the device. The signed updater seal re-verifies cleanly.
- Required physical gate: under-30-second responsive no-button root, one-second
  title, no black/dim/freeze/artifact, exactly two haptics, clean sleep/wake,
  and clean Stock plus Boot Settings route boots.

# 2026-08-23 — P12 V5 Screen-Off Track Skipping Passed

Status: complete physical pass; merge authorized

- The exact V5 package flashed with `STEP:DONE`, `PROGRESS:100`, and verified
  legacy partition tables, then reached a responsive Rockbox root UI.
- Rockbox passed enabled and disabled short/held behavior in both awake and
  sleeping states. Each enabled sleeping hold produced exactly one skip, with
  no duplicate action, stuck input, or retained transient volume change.
- The option persisted across restart and remained functional.
- Stock completed media scan and playback, then kept short and held Volume
  Up/Down as volume-only controls. No skip occurred, proving route isolation.
- The SD Rockbox marker proves explicit receiver delivery for Up and Down,
  including both a normal restored-volume hold and a maximum-volume boundary
  hold. The optional standalone helper log was absent; the successful runtime
  marker and physical behavior remain conclusive.
- P12 is passed and may merge. Screen-off Play/Pause, newly requested after
  observing Stock behavior, is separate work and must use a new branch after
  P12 reaches `main`.

# 2026-08-23 — P12 V4 Transport Failure Proven; Explicit V5 Ready

Status: V4 rejected; deterministic V5 offline-qualified for physical test

- Corrected the earlier V3 evidence claim: its SD session proves monitor
  startup/input open and a separate JNI mismatch, but not end-to-end private
  hold-signal delivery.
- V4 physically proved the corrected JNI path and armed screen-off Up/Down
  volume changes, but no raw-hold dispatch, rejection, or transport failure
  reached the APK. Its implicit broadcast transport is therefore rejected.
- Android 4.4 research confirms the behavior is possible. CyanogenMod 11
  implements the same screen-off volume-hold conversion in key policy; the Y1
  Rockbox and JJ Launcher projects only consume existing media keys.
- V5 retains non-grabbing `mtk-kpd` timing and targets a declared Rockbox
  receiver explicitly. The receiver uses a bounded wake lock and preserves the
  boot, route, screen, active-playback and saved-option gates. Persistent SD
  transport diagnostics now record down/up and actual command completion.
- Two complete builds reproduced the exact 362,427,605-byte package at SHA-256
  `1127a6e7...bc491`. Only `system.img` differs from accepted P11.
- Focused validation passes `12/12`, source delivery checks pass `7/7`, the
  awake gate passes `6/6`, Integrity V3 re-passes `20/20`, and the hash-bound
  writer passes `7/7` without device access.

# 2026-08-22 — P12 V3 JNI Failure Proven; V4 Candidate Ready

Status: V3 rejected; deterministic V4 offline-qualified for physical test

- The physical V3 SD session proves the raw monitor opened `mtk-kpd` event0
  and separately records both new JNI calls failing with `UnsatisfiedLinkError`.
  It does not prove the private hold signal reached the V3 APK.
- Root cause was an APK/system native-library mismatch: Android loaded the old
  `/system/lib/librockbox.so`, not the updated copy packaged in the APK.
- V4 installs one identical P12 native library in both locations and verifies
  both required JNI entry points as dynamic exports after final system-image
  readback.
- Two complete builds reproduced the exact 362,426,574-byte package at SHA-256
  `7dc23578...bb63c`. Only `system.img` differs from accepted P11.
- Integrated validation passes `12/12`, both focused gates pass `6/6`, and the
  hash-bound guarded writer passes `7/7` with no device access.

# 2026-08-22 — Integrated P12 Raw-Key V3 Candidate Ready

Status: deterministic candidate offline-qualified; physical matrix required

- Built V3 from the exact accepted P11 package; only `system.img` differs and
  the accepted P11 resource archive remains byte-identical.
- Added a non-grabbing ARMv7 monitor for the proven `mtk-kpd` event0 down/up
  pair. The trusted broker starts it only on the Rockbox route, and its private
  signal is bound to the current boot ID.
- Rockbox accepts the signal only while its screen is asleep, its option is
  enabled, and the matching initial Android volume step is pending. It restores
  that step and dispatches exactly one Previous/Next action.
- Two complete builds reproduced the exact 362,426,203-byte package at SHA-256
  `a2138979...a58c`. Integrated validation passes `11/11`, focused raw-key
  checks pass `6/6`, and the guarded writer passes `7/7` without device access.

# 2026-08-22 — P12 V2 Screen-Off Hold Failed; Raw-Key V3 Required

Status: V2 rejected; P12 remains in progress

- The exact V2 candidate flashed successfully and retained all awake P12
  behavior, including disabled volume-only input and enabled one-skip holds.
- With the screen asleep, a short press changed volume, but a three-second hold
  generated only one volume step and no skip. The Android music-volume
  broadcast layer therefore cannot distinguish a hold on this firmware.
- SD evidence records distinct raw down/up events from `/dev/input/event0`
  (`mtk-kpd`) with accurate held durations and no intervening repeat events.
- V3 will use a non-grabbing, root-owned raw-key monitor and a private,
  boot-bound Rockbox signal. Short presses remain on Android's existing path;
  an enabled screen-off hold restores the initial volume step and dispatches
  exactly one Previous/Next action.

# 2026-08-22 — Integrated P12 V2 Screen-Off Hold Candidate Ready

Status: deterministic candidate offline-qualified; physical matrix required

- Added a screen-off classifier to Rockbox's existing Android music-volume
  broadcast path. It requires three bounded same-direction events, restores
  pre-hold volume, dispatches one native skip, and suppresses held repeats.
- Awake behavior remains governed by the existing native state machine; the
  setting remains off by default and disabled behavior remains passthrough.
- Two clean builds reproduced the exact APK and 362,417,264-byte firmware
  package. Package SHA-256 is `d0cfa784...fe42`; only `system.img` differs from
  accepted P11.
- Integrated validation passes `10/10`, awake transitions pass `75/75`, sleep
  classifier transitions pass `22/22`, and guarded-writer checks pass `7/7`
  without device access.
- The next action is physical testing of the exact V2, with particular focus on
  short volume changes and one-and-only-one long-hold skip while asleep.

# 2026-08-22 — P12 V1 Awake Pass, Screen-Off Hold Repair Required

Status: V1 not accepted; V2 implementation in progress

- Exact P12 V1 flashed successfully and reached Rockbox root after clearing the
  post-flash power-controller state with one pinhole reset.
- Playback Settings placement/default, disabled short/hold volume behavior, and
  enabled awake long-press track skipping behaved correctly.
- Screen-off short presses changed volume, but screen-off holds did not skip.
  This expands the P12 acceptance matrix and blocks the merge.
- Source tracing shows the screen-off keys bypass the foreground framebuffer
  state machine and are handled by Android AudioService. V2 uses Rockbox's
  existing music-volume broadcast hook to classify a bounded hold, restore the
  pre-hold volume, dispatch one native skip, and suppress later repeats.
- The new pure classifier passes `22/22` transitions and its integration gate
  passes `6/6`; a fresh deterministic image is still required.

# 2026-08-22 — Integrated P12 Volume Long-Press V1 Ready

Status: deterministic candidate offline-qualified; physical matrix required

- Built P12 from exact accepted P11 package `227c3ede...7768`; only
  `system.img` changes and the P11 resource archive remains byte-identical.
- Two full native/APK and firmware builds reproduced the exact 362,415,703-byte
  package at SHA-256 `6a6128c6...f5d1`.
- Integrated image validation passes `9/9`, the focused gate passes `6/6` with
  all `75` compiled input transitions, and guarded-writer validation passes
  `7/7` without device access.
- The next action is the focused physical disabled/enabled short-press and
  long-hold matrix on this exact candidate.

# 2026-08-22 — P12 Volume Long-Press Branch Updated to Passed P11 Main

Status: implementation retained; integrated candidate rebuild required

- Merged clean `main` `6563438`, including accepted P01–P11 and the P11
  PictureFlow runtime, into isolated branch `beta2/12-volume-long-press-skip`.
- Merged the passed P11 Rockbox runtime into the focused long-press state-machine
  implementation at submodule commit `acd779a` without a production-code
  conflict.
- The earlier V1 package `9045eb70...ab49` remains useful offline evidence but
  is prohibited for physical testing because it predates the accepted P11 main.
- The next work is a new deterministic P12 package from this integrated baseline,
  followed by the focused validator, guarded-writer checks, and physical
  disabled/enabled short/hold matrix.
- Earlier branch work passed `6/6` focused checks and `75` compiled state-machine
  transitions; those checks must be rerun against the integrated source.

# 2026-08-22 — P11 PictureFlow Accepted for Beta 2

Status: physical gate passed by project-owner scope decision; merge authorized

- Exact V8 flashed with `STEP:DONE` / `PROGRESS:100`, Rockbox reached root, and
  PictureFlow opened a fundamentally functional carousel.
- The missing-art placeholder remained plain black. The project owner accepted
  P11 for Beta 2 and deferred the branded SPYCE placeholder plus faster
  adjacent-cover loading to Beta 3.
- The physical flash log is preserved at
  `12_build_outputs/beta2-p11-pictureflow-v8-physical-evidence/` with SHA-256
  `7b922ae...806e`.
- All P11 branch work is authorized for merge into `main`; P11 must not be
  reopened in Beta 2 for either deferred PictureFlow polish item.

# 2026-08-22 — P11 PictureFlow V8 SPYCE Placeholder Repair Ready

Status: deterministic focused candidate ready for physical test; not a Beta release

- V7 physically opened a functional PictureFlow carousel without the former
  stage-5 empty-slide failure. The project owner accepted the fundamental
  carousel behavior for Beta 2 and moved faster adjacent-cover loading to Beta 3.
- The requested SPYCE missing-art cover still rendered as plain black. V7's
  resource was a 192x192 alpha-capable 32-bit extended BMP; Rockbox rejected that
  decode path and intentionally used the emergency black fallback.
- V8 preserves the exact flat red-on-black pixels and changes only their storage
  to an uncompressed 192x192 24-bit Windows BMP. It does not use the shaded
  generated variant. Cache version 9 / `PFR9` replaces the old derived black
  slide and resource marker 29 forces the V8 bitmap and plugin to install.
- Two package builds reproduced the 362,413,309-byte candidate exactly at
  SHA-256 `227c3ede...7768`; only `system.img` differs from Integrity V3.
- Focused V8 validation passes `21/21`; guarded writer and execution wrapper
  pass `7/7` each. No device was accessed during build or validation.

# 2026-08-22 — P11 PictureFlow V7 Seven-Cover Window Ready

Status: deterministic focused candidate ready for physical test; not a Beta release

- V6 physically passed stage 5 and opened PictureFlow, but scrolling from the
  first album to approximately the fourth evicted the first real cover. A black
  slot appeared while PFRAW reloaded when the user scrolled back.
- Root cause is RAM residency, not disk-cache corruption: Android reserved only
  512 KiB for plugins, with one quarter used by the decoder. V7 raises this to
  4 MiB and protects exactly seven carousel covers—the current album plus three
  on each side—before presenting the new position.
- The Y2 worst-case seven-cover window is 645,120 bytes against a nominal
  3,145,728-byte slide allocation. Cache diagnostics now record the actual
  buffer, preload failures, render misses, evictions, and resident high-water.
- Cache version 8 / `PFR8` refreshes derived files. Resource marker 28 deploys
  the V7 plugin and the new 192x192 flat red-on-black SPYCE missing-art cover;
  that cover is not used as a loading placeholder for albums with real art.
- Two complete package builds reproduced the 362,413,883-byte candidate exactly
  at SHA-256 `f623edad...d1b3`; only `system.img` differs from Integrity V3.
- Focused V7 validation passes `20/20`; guarded writer and execution wrapper
  pass `7/7` each. No device was accessed during V7 build or validation.

# 2026-08-22 — P11 PictureFlow V6 Empty-Slide Recovery Ready

Status: deterministic focused candidate ready for physical test; not a Beta release

- V5 ran the exact installed plugin but stopped at stage 5. Its device log
  records one empty-slide decode failure before any PFRAW write or RAM fallback.
- The stale 92,168-byte file retained untouched `192x240` target dimensions and
  arbitrary pixels, matching the old unchecked early-failure serialization.
- V6 requires the plugin plus both companion bitmaps, advances the resource
  marker to 27, bumps derived cache to `PFR7`, and uses a deterministic black
  placeholder if the bitmap cannot decode. Exact probe/decoder/buffer results
  are now written to the bounded diagnostic log.
- Two post-commit builds reproduced the 362,409,459-byte candidate exactly at
  SHA-256 `c27250cb...a859f`; only `system.img` differs from Integrity V3.
- Integrity V3 passes `20/20`; focused V6 passes `19/19`; guarded writer and
  execution wrapper pass `7/7` each. No device was accessed during validation.

# 2026-08-22 — P11 PictureFlow V5 Deployment Repair Ready

Status: deterministic focused candidate ready for physical test; not a Beta release

- Read-only mounted-storage evidence invalidated the repeated V4 stage-5 result:
  installed `pictureflow.rock` was old SHA-256 `405d1815...1af5`, not packaged
  V4 SHA-256 `523ecaad...55e5`. Resource marker version 25 caused startup to
  skip extraction, so neither V3 nor V4 PictureFlow code actually ran.
- V5 retains the V4 atomic stale-file replacement and in-memory empty-slide
  fallback, then advances the Rockbox resource marker to version 26 so the
  exact new plugin is deployed. The resource payload excludes user
  `config.cfg` and `rocks.data` state.
- Two clean legacy-container builds reproduced package, APK, resources,
  sparse/raw system images, core library and plugin exactly. Candidate
  `beta2-p11-pictureflow-v5-integrity-test.zip` is 362,408,688 bytes with
  SHA-256 `d7bace0d...b453a`; only `system.img` differs from Integrity V3.
- Integrity V3 passes `20/20`; focused V5 validation passes `19/19`; guarded
  writer and execution wrapper pass `7/7` each. Two direct offline wrapper runs
  were identical and did not access the Y2.
- The physical test must verify marker `26` and installed plugin SHA-256
  `51daa68d...82cc` before opening PictureFlow. It must then prove stage 5,
  cache rebuild, carousel persistence, manual rebuild, reopen, restart and
  diagnostics before P11 may pass.

# 2026-08-22 — P11 PictureFlow V4 Stale-Cache Repair Ready

Status: deterministic focused candidate ready for physical test; not a Beta release

- Bound the V4 repair to the preserved V3 failure: the old 92,168-byte
  `emptyslide.pfraw` had a legacy `192x240` header and no `PFR6` magic, while
  the bundled empty-slide BMP was present and intact.
- PictureFlow now retries atomic replacement by removing only the verified
  derived-cache target when Android/FAT refuses overwrite. If persistence still
  fails, the decoded bundled placeholder remains available from RAM instead of
  aborting launch.
- V4 includes current `main` `496810f...` and Rockbox submodule `1178ac4...`,
  including the accepted Now Playing Centre-context implementation.
- Two clean builds reproduced all six locked artifacts exactly. Candidate
  `beta2-p11-pictureflow-v4-integrity-test.zip` is 362,408,628 bytes with
  SHA-256 `188cda9f...36bb`; only `system.img` differs from accepted Integrity
  V3.
- Integrity V3 re-passes `20/20`; P11 focused validation passes `18/18`;
  guarded writer and execution wrapper pass `7/7` each. Offline writer output
  is repeatable and no device was accessed.
- Physical testing must first prove the preserved stale cache upgrades without
  the V3 empty-slide error, then complete carousel, rebuild, reopen, restart,
  artwork-interoperability and Centre-context regressions.

# 2026-08-22 — P11 PictureFlow V3 Physical Empty-Slide Failure

Status: failed focused physical test; V3 superseded; repair in progress

- Guarded installation of exact V3 SHA-256 `6bdea5a...e9aa` completed with all
  12 targets, partition-table readback, protected-range suppression, and no
  unnecessary PRELOADER rewrite.
- Normal boot reached a responsive Rockbox root UI, but PictureFlow stopped at
  load stage 5 with `Could not load the empty slide`; Centre returned to
  Shortcuts. The carousel test could not begin.
- The complete internal PictureFlow cache was preserved before any alteration.
  `emptyslide.pfraw` is the stale 92,168-byte legacy file with an 8-byte
  `192x240` header, not the required cache-v6 `PFR6` header. The plugin config
  records `cache version: 0`, proving the forced upgrade failed and reset the
  cache instead of recovering it.
- The external SD held the music library but not this cache. Exact cache and
  flash evidence is under
  `12_build_outputs/beta2-p11-pictureflow-v3-physical-evidence/`.
- V4 must integrate current `main`, safely replace the stale empty slide and
  retain an in-memory fallback if derived-cache persistence fails. V3 must not
  be flashed again.

# 2026-08-21 — P10 PictureFlow V3 Rebuilt from Accepted Integrity V3

Status: Ready for focused physical test; not a Beta release

- Merged latest accepted `main` `fed352f5...` into the isolated P10 branch and
  intentionally integrated PictureFlow onto accepted Rockbox submodule
  `fc7e079...`. The resulting submodule `13c3310...` retains all Integrity V3
  route/feedback changes and adds only P10 identity plus PictureFlow source.
- Used exact accepted Integrity V3 package SHA-256 `0e800f...f35c` as the
  firmware input. The old P10 V2 `55b99d...e159` remains superseded.
- Two clean builds reproduced APK `96aa3a...fa77`, resource archive
  `dfff7f...70e2`, system image `b84b91...694c`, and complete candidate
  `6bdea5...e9aa` byte-for-byte.
- Integrity V3 re-passed `20/20`. P10 validation passes `17/17`: every
  non-system partition is exact, only the APK/resource mirror changes inside
  system, only PictureFlow changes inside Rockbox resources, and the filesystem
  is clean and no-FILL.
- Guarded writer and execution wrapper each pass `7/7`: 12 ordered writes,
  PRELOADER last, no whole-user erase, no auxiliary reset or protected overlap,
  all unapproved paths rejected, and no device access.
- Exact candidate:
  `build-intermediates/beta2-p10-pictureflow-v3-integrity-test.zip`, 362408161
  bytes, SHA-256
  `6bdea5a57e7ad5a598abfffc562fe56eb6b5f30fc85ce406b64e5ed80940e9aa`.
- Physical acceptance is still open. The next authorized step is the guarded
  flash followed by the focused PictureFlow cache, scroll, rebuild, reopen and
  restart sequence. The untracked `IMG_1980.jpg` reference remains untouched.

# 2026-08-21 — P10 Integrated PictureFlow V2 Ready for Physical Test

Status: Ready for test; exact hash-locked candidate, not a Beta release

- Rebuilt the retained V1 PictureFlow implementation on accepted P01–P09
  `main` commit `3c1c0ba`; build-time P10 head was `4723116` and the ancestry
  check passed.
- Two full container builds reproduced APK `84D9D501...D6556E`, system image
  `517E357F...274D8`, source package `98A1677F...9E883`, and final candidate
  `55B99D27...3E159` exactly.
- The 362,350,842-byte candidate is
  `beta2-p10-pictureflow-v2-integrated-test.zip`. It differs from physically
  accepted P09 only at `system.img`.
- Full filesystem comparison limits the delta to Rockbox.apk and its mirrored
  libmisc resource archive. Core/codec native libraries are exact and the only
  resource delta is the CRC/cache-hardened PictureFlow plugin.
- Integrated validation passes `16/16`; the guarded writer binding and
  approval-gated execution wrapper each pass `7/7`. No physical execution
  started and no device write occurred.
- Physical acceptance must now complete cache-v6 rebuild, slow and fast
  scrolling, repeated revisit, manual rebuild, corrupt-cache recovery, reopen,
  restart, and final SD diagnostic review.

# 2026-08-21 — P10 PictureFlow Reopened on Latest Accepted Baseline

Status: In progress; integrated rebuild required before physical testing

- Retained the committed V1 PictureFlow implementation on
  `beta2/08-pictureflow-cache-artwork` and preserved the worktree's pre-existing
  documentation/manifests in commit `ec689ef` before baseline integration.
- Began merging accepted `main` commit `3c1c0ba` into P10. PictureFlow source
  and its Rockbox submodule commit had no code conflict with P01–P09.
- The previously built V1 package predates P09 and is superseded. It must not be
  flashed or reused.
- Next work is to complete the merge, rerun the focused PictureFlow validators,
  audit the integrated delta, rebuild deterministically, and only then present
  an exact hash-locked candidate for physical cache/artwork testing.
# 2026-08-22 — Now Playing Centre Hold Opens Context Menu

Status: runtime mapping merged into local `main`; physical regression pending

- Retained short-Centre play/pause and mapped a one-second Centre hold to the
  standard Rockbox Now Playing context menu.
- Used exact press prerequisites so release after a long press does not also
  toggle playback. Existing short/long Back/Menu navigation and Previous/Next
  track seeking are unchanged.
- Confirmed in source that the context route includes Rockbox's Bookmarks
  create/list controls. Future lyrics access should use this context/plugin
  path first; short Centre remains play/pause for Beta V2.
- Expanded `validate_y2_beta2_now_playing_navigation.py`; all `12/12` checks
  pass. No device was accessed and no firmware or flash artifact was created.
- Added `BETA_2_NOW_PLAYING_CONTEXT_AND_BUTTON_MAPPING.md` with the exact
  mapping and focused physical checklist.
- Merged parent commit `369006dcd6d000d69dd09f3f7d46538486b551dd`
  with Rockbox submodule commit
  `1dc8d4b0ac4e926d7e4536de723b435739b2bbbd` into local `main`.
- Because this advances Rockbox runtime source, the former P11 candidate
  `6bdea5a...e9aa` is superseded. P11 must incorporate the new local `main`,
  rebuild, revalidate and record a new package hash before its next test.

# 2026-08-21 — Beta V2 Naming Standardized and Track Seeking Recorded

Status: Track Seeking merged; remaining priorities relabeled P11–P17

- Standardized human-facing beta names across project Markdown: the released
  build is Beta V1, the current release is Beta V2, and the next planned beta
  is Beta V3. Legacy branch, filename, link, and artifact identifiers remain
  unchanged so existing workflows and hashes stay valid.
- Added Track Seeking as Beta V2 P10 with status Merged. The implementation is
  already contained in `main`, and retained V95 evidence records backward and
  forward seeking plus correct stop-on-release behavior. This closes the
  feature request raised in the public Beta V1 Reddit discussion.
- The project owner reconfirmed the integrated behavior on 2026-08-21 by
  booting the Y2 into Rockbox, playing a database-selected track, and seeking
  successfully in both directions.
- Relabeled the remaining work P11–P17 without renaming its established
  branches. The current table is `BETA_2_GATE_EXECUTION_ORDER.md`; the feature
  record is `BETA_2_TRACK_SEEKING.md`.
- Preserved the latest PictureFlow state under its new P11 label: the isolated
  branch's V3 candidate is Ready for test at SHA-256 `6bdea5a...e9aa`; no
  physical action or feature-code merge was performed during this docs update.
- Audited the post-build `main` delta as documentation-only: it changes no
  source, script, config, manifest, submodule pointer, firmware input,
  validator, artifact lock, or generated payload. The exact P11 candidate is
  therefore not superseded merely by recording this naming/status update.

# 2026-08-21 — Integrity Baseline V3 Physically Passed and Locked on Main

Status: accepted development baseline; PictureFlow (now P11) unblocked for integration and a
fresh V3-based rebuild

- The project owner completed the exact V3 focused test and reported every
  step passed. No-button Rockbox, saved-Stock normal boot, mapped Volume-Up
  Rockbox, both USB volumes, clean Rockbox return, post-USB sound isolation,
  playback and final power/route smoke checks passed without the V2 artifact,
  black stranding or Stock key tones.
- The initial date/time reset was expected because the complete development
  flash rewrote `USRDATA`. A value saved within V3 returned broker `status=ok`
  and survived the next cold boot; the later session records
  `Fri Aug 21 20:42:56 GMT 2026`.
- The mapped session records exact current-boot authentication for boot ID
  `46e82c52-4eb0-444f-b958-594cb210d0d9`, then
  `successful_phase=actual-target-foreground` and the real
  `org.rockbox/.RockboxActivity`. Feedback logs record
  `implicitHaptic=false`, `implicitSound=false`, successful Stock haptic/sound
  suppression, zero rapid failures and no blocked relaunch.
- The exact accepted package remains
  `0e800fdbc28231dbf3dea3b64580cd3799b03ce290396eb7b8098d21f3e9f35c`.
  Its implementation is parent commit `66175e47...` plus Rockbox submodule
  commit `fc7e079...`; both are contained in `main`.
- The flash log hash is
  `cde795162afa3a54008eda798cd66652c76f9093b4ae52f6126441f43bc5a07a`.
  Five SD session identities and portable manifest hashes are preserved in
  `Progress logs/integrity-v3-physical-pass/evidence-summary.md`.
- Added `config/y2-beta2-current-accepted-baseline.json` as the machine-readable
  artifact/source lock. Git ancestry alone is no longer accepted as proof of a
  correct firmware base.
- The old P10 package `55b99d...e159`, Integrity V2 `98c09f...504f`, and the
  reused P09/V99 assembly `c29290...7e0e` are superseded and must not be
  flashed or used as build inputs.
- P10 must merge the latest `main`, integrate its PictureFlow submodule changes
  onto `fc7e079...`, use the exact V3 package as input, rebuild twice, pass the
  V3 `20/20` validator plus P10 checks, and receive a new hash before testing.
  Full handoff: `INTEGRITY_BASELINE_V3_PHYSICAL_PASS_AND_P10_HANDOFF.md`.

# 2026-08-21 — Light Integrity Baseline V3 Reproduced and Offline-Passed

Status: exact package ready for guarded bundle binding; focused physical pass
required before P10

- Diagnosed V2's saved-Stock plus Volume-Up Rockbox failure: the root route
  script derived Rockbox correctly, but the Android wrapper rejected it against
  the stale persisted `stock` route. V3 authenticates a mapped launch with the
  root-published effective route and exact current Linux boot ID, then records
  success only after the real target is foreground.
- Extended the crash-safe feedback journal to suppress and restore Android
  `SOUND_EFFECTS_ENABLED` with Stock haptics, addressing the Stock key tones
  heard only after a Rockbox USB cycle.
- Rebuilt twice in isolated clean Docker homes. The APK reproduced at SHA-256
  `7d566e1a13f33f0586f6f621b0ae6df15ff35fdff6561e184cef7333bb684237`;
  the complete package reproduced at SHA-256
  `0e800fdbc28231dbf3dea3b64580cd3799b03ce290396eb7b8098d21f3e9f35c`.
- The `20/20` focused validator proves that only `boot.img`, `recovery.img`,
  and `system.img` differ from Integrity V2; all other partitions, accepted USB
  guard, clock writer, broker, native library/resources, keylayouts, filesystem,
  and preservation boundary remain exact.
- Fastboot and simultaneous-volume input are removed from Beta V2 scope and
  from the active documentation/test plan. They can be reconsidered only after
  the supported boot and recovery paths are substantially more stable.
- At this offline-build point P10 remained paused pending the narrow physical
  gate. The newer entry above records that gate's pass and unblocks P10.

# 2026-08-21 — Integrity Baseline V2 Guarded Flash Passed

Status: exact V2 candidate installed successfully; streamlined physical
regression is next

- Installed the exact Integrity Baseline V2 package with SHA-256
  `98c09f61598c1e4d39009d28f0b3cfee7fec80ce6928a4a84af1e59774a9504f`
  through the guarded Mac writer.
- The writer matched the expected MT6582 Y2, exact eMMC CID
  `4e58324d15010046e0f5444d42063522`, boot-region geometry, and USER size
  before permitting any write.
- All 12 ordered targets completed. Critical early-member sample readbacks and
  final MBR/EBR1/EBR2 verification passed; the existing matching PRELOADER was
  safely skipped. The writer reported `Flash complete` and exited successfully.
- Protected auxiliary resets remained suppressed and no protected-range or
  whole-USER erase was performed.
- Preserved flash log:
  `12_build_outputs/integrity-baseline-v2-3c1c0ba-flash-ready/physical-evidence/flash-integrity-v2-20260821.log`
  with SHA-256
  `ecb26886606d1ed8fd6cef9559026deaf7d483a5f7a4b546fe59e9382161c681`.
- The Y2 has not yet been rebooted. Insert the diagnostic microSD before first
  boot and run the focused time/date, route-artifact, Bluetooth, and baseline
  smoke checks before P10.

# 2026-08-21 — Integrity Baseline V2 Rebuilt and Flash-Ready

Status: offline gates passed; exact guarded candidate ready for separately
approved physical installation

- Rejected the earlier `c292903f...e0e` integrity assembly as the wrong
  partition lineage: it carried merged Git ancestry but rebuilt firmware from
  V99/V88 and omitted the accepted `/system/bin/y2_clock_set` payload.
- Rebuilt twice from the byte-exact, physically accepted Bluetooth/Stock V8
  payload, which already contains the accepted Bluetooth V2 APK, Wheel V3
  isolation, Time/Date V2 clock writer and monotonic native library, centre
  wake keylayouts, route/USB lineage, and Stock/Rockbox cleanup. Both rebuilds
  reproduced package SHA-256
  `98c09f61598c1e4d39009d28f0b3cfee7fec80ce6928a4a84af1e59774a9504f`.
- The strict final-ZIP gate passes `23/23`. It directly verifies every
  partition hash, both boot ramdisks, Stock V8 handoff/cleanup, the accepted
  USB guard, the LK Volume-Up/Volume-Down input lineage, clock
  writer mode/context, broker binding, accepted Bluetooth/Wheel APK, monotonic
  `librockbox.so`, centre-wake keylayouts, clean ext4 filesystem, and the P09
  non-download FAT boundary.
- Focused gates also pass: Bluetooth V2 `19/19`, Stock V8 `10/10`, Time/Date V2
  `18/18`, centre wake `12/12`, Now Playing `8/8`, route persistence `11/11`,
  and preservation `13/13`.
- The guarded writer offline plan validates all 12 ordered writes, exact Y2
  eMMC identity, payload rehash before connection, PRELOADER last, zero
  protected-range overlap, zero auxiliary reset, and no whole-user erase. The
  complete launcher was exercised through its first arm prompt and stopped on
  `N`; no device was accessed and no physical execution started.
- Flash-ready bundle:
  `12_build_outputs/integrity-baseline-v2-3c1c0ba-flash-ready/`.
- This is an internal integrity-test candidate, not a Beta release. Physical
  testing remains required before progressing to P10.

# 2026-08-21 — P09 User-Data Preservation Physical Gate Passed

Status: Passed; ready for integration

- Installed the exact `c292903f...e0e` integrated candidate through the guarded
  writer; all 12 write targets and their readbacks passed.
- Immutable evidence hashes are `3d2f3d2e...d761a` before and
  `fa348f69...c0ce6` after. The comparison passed all five categories across
  2,998 files with no missing, changed, or added file.
- After safe eject and a complete cold boot, MacClassic-Dark remained selected,
  the database played a known SD-card track without rebuild, the saved `0 ms`
  wheel setting remained silent, all seven installed themes remained, and
  iClassic-MOD loaded before MacClassic-Dark was restored cleanly.
- The observed delayed haptic/animation, interrupted animation, and long black
  boot gap are recorded for P13 and do not change the P09 result.
- P09 is ready to merge. P17 retains the requirement to repeat the immutable
  preservation boundary around the final release installation.

# 2026-08-21 — P09 Integrated Preservation Candidate Ready for Test

Status: Ready for physical test; immutable before snapshot required before flash

- Rebuilt P09 from branch head `24a96d2`, which contains the latest accepted
  local `main` baseline `3118070` and therefore P01–P08. The ancestry check
  passed immediately before the build.
- Two complete isolated builds were byte-identical. The exact package is
  `362350575` bytes with SHA-256
  `c292903fe4da480e956062927bf5dc45ae7f84ef617ed8a1a55f909742b97e0e`.
  The earlier pre-integration package `259cfe66...9eb81` is superseded.
- Updated the runtime validator for the accepted verified native clock setter
  and locked the new APK, system-image, package, manifest, writer, and launcher
  identities. Runtime/package passes `9/9`; guarded writer and execution
  wrapper each pass `7/7`; preservation evidence passes `13/13`.
- No device was accessed and no physical write started. P09 cannot pass until
  the immutable before snapshot is collected, this exact candidate is
  installed, the after comparison passes all five categories, and the retained
  state is physically confirmed after a cold boot.

# 2026-08-21 — P09 User-Data Preservation Evidence Prepared

Status: Ready for integration; deterministic provisional build and offline
evidence pass; physical acceptance remains blocked behind P01–P08

- Reconciled Gate 09's incomplete evidence. V98 physically retained existing
  music, configuration, and `MacClassic-Dark`, but no immutable before/after
  inventory covered database files and every installed third-party theme.
- Confirmed the user-visible Rockbox storage boundary is the separate `FAT`
  partition with `is_download: false`; the current source also retains the V41
  user-config ownership and recoverable-database safeguards.
- Added a read-only mounted-volume snapshot/comparator covering music on both
  volumes, `config.cfg`, selected-theme fields, every `database*.tcd`, and all
  pre-existing files in the theme asset directories. Added files are allowed;
  any missing or byte-changed pre-existing file fails by category.
- The tool requires a complete database and a named installed third-party theme
  before recording evidence, validates its manifest before comparison, and
  refuses to place output inside either measured volume or over the immutable
  before snapshot.
- Focused offline validation passes `13/13`, including real CLI round-trips,
  deliberate mutations in every protected class, missing-theme detection, and
  the nonzero CLI failure path. It also covers the clean-worktree build parent
  and nested-worktree toolchain resolution fixes. Python compilation passes.
- Completed the isolated legacy-container build/package sequence twice. APK,
  system image, and full package were byte-identical across both builds. The
  provisional full package is `362342141` bytes, SHA-256
  `259cfe66b178b90c405bf2408c4cec92a90bde8c6014e66e39139e27be59eb81`.
- Runtime/package validation passes `9/9`; guarded-writer binding and execution
  wrapper/launcher validation each pass `7/7`. The execution paths remain
  separately approval-gated.
- No device was connected or accessed and no physical execution started. P09
  is Ready for integration, but P01–P08 must be accepted and an integration
  owner must rebuild the exact integrated candidate before physical testing.

# 2026-08-21 — P06 focused branch marked Passed from retained beta evidence

- Rechecked released V88 physical evidence: both Rockbox and Stock save
  transactions were received, verified, acknowledged and rebooted; both saved
  maps were consumed; saved Stock passed a repeated no-button cold boot,
  opposite Volume Up, and fixed Volume Down.
- V96 closes V88's listed gaps by physically saving the already-selected
  Rockbox choice, automatically restarting to Rockbox, reaching Stock with
  Volume Up, and later cold-booting no-button to Rockbox again. V98 separately
  proves the minimal Volume-Down UI and switching/saving to Stock.
- The fixed both-volume fastboot route was physically proven in V39 and remains
  outside the editable Android map; V99 restores the exact accepted V88 LK
  bytes. A later V88 support summary records one attempt that did not enter
  fastboot, so the final integrated regression must recheck that chord.
- P06 changes no production firmware. Its focused status is now **Passed**;
  final integrated-candidate route regression remains open under the
  execution-order policy and belongs to the integration owner.

# 2026-08-21 — P06 provisional V99-baseline package reproduced offline

- Staged the accepted V88 package and Android debug signing key only inside the
  isolated P06 worktree. Their SHA-256 values match the canonical locked values
  `40636D...88E4DE` and `94DA31...F4D232`.
- Canonical V88 baseline preparation completed under P06
  `build-intermediates/`, including APK/resource extraction and raw system-image
  conversion.
- Rebuilt the V97/V99 branding input from that V88 package. `logo.bin` SHA-256
  is `59F0B0B7C85EF2C1FC40AF58501CCD6195611F579EA1349A4E39316F29018E0E`;
  only normal slots 0 and 38 changed, while charging/error slots 1–37 remained
  exact.
- Retried in the pinned legacy container and completed two clean builds. Both
  reproduced APK `C41C8AD...CF7A36B`, system image `F3D8200A...571CA2D`, and
  the `362342141`-byte full package `259CFE66...9EB81` exactly.
- The second package passes runtime/package `9/9`, guarded-writer binding `7/7`,
  execution wrapper/launcher `7/7`, and the focused P06 source/behavior gate
  `11/11`. Physical execution did not start and no device was accessed.
- This package remains a provisional V99-baseline build. It is not eligible for
  P06 physical acceptance until P01–P05 are accepted/integrated and the exact
  integrated candidate is rebuilt and hash-bound.

# 2026-08-21 — Beta V2 P06 provisional offline gate passes

- Started the isolated `beta2/13-boot-settings-route-persistence` branch from
  V99 snapshot `0f9e712`; P01–P05 are not integrated, so all P06 results remain
  provisional.
- Source review found no production-code defect. The current UI keeps only the
  Rockbox/Stock normal default editable, derives Volume Up as the alternate
  player, fixes Volume Down to Boot Settings, and preserves V88 LK for the
  both-volume fastboot safety route.
- Added a focused source/behavior validator. It passes `11/11`, including both
  saved maps, a repeated unchanged Rockbox save, boot-bound readiness, atomic
  mode-`0600` persistence, acknowledgement-before-reboot, invalid/stale request
  rejection, V88 echo-only early readback, and fixed-route lineage.
- Reports are in `Progress logs/beta2-p06-offline-validation/`. No firmware
  artifact was built, no device was accessed, and no flash/write/fastboot
  operation occurred.
- P06 remains **Open**. After P01–P05 acceptance, the integration owner must
  rebuild an exact integrated candidate, rerun offline and guarded-writer
  checks, record its hash, and complete the ordered restart/cold-boot route
  matrix plus a non-modifying both-volume fastboot safety check.
- Work record: `00_project_docs/BETA_2_13_BOOT_SETTINGS_ROUTE_PERSISTENCE.md`.

# 2026-08-21 - P04 Now Playing Navigation Integrated

Status: focused branch evidence accepted and merged; final integrated regression
remains required

- Audited the P04 parent baseline `0f9e712` and Rockbox submodule baseline
  `b5ceaa2`. The required short Back/Menu to root and long Back to previous
  browser mappings are already present, so no runtime source change is needed.
- Added the read-only P04 validator. It verifies exclusive button mappings,
  modeled short/long event sequences with no release-through, WPS destinations,
  Android Back translation, action prerequisite semantics, and Centre-button
  play/pause retention.
- The focused offline gate passes `8/8`. No firmware image, package, or flash
  artifact was created, and the Y2 was not accessed.
- The project owner accepted the prior V98 physical evidence and unchanged
  mappings for branch integration. The behavior remains scheduled for the final
  combined-candidate regression.
- Work record: `BETA_2_11_NOW_PLAYING_NAVIGATION.md`.

# 2026-08-21 - Beta V2 P03 Integrated

Status: focused branch evidence accepted and merged; final integrated physical
regression remains open

- The project owner accepted the complete V98 physical behavior, the absence of
  a P03 runtime delta, and the dedicated `12/12` source-contract result as
  sufficient evidence for integration.
- Gate 10 is merged into local `main` with no runtime delta. Its release-blocking
  checkbox remains unchecked pending the exact final combined-candidate test.
- The integration owner must preserve the inherited wake implementation and run
  the short physical regression before final closure.
- No device access, package build, or physical step occurred for this status
  update.

# 2026-08-21 - Beta V2 P03 Centre-Wake Contract Audited

Status: P03 inherited implementation passes a dedicated offline source contract

- Confirmed the isolated assignment on `beta2/10-centre-button-wake` at parent
  base `0f9e71264acdceb9115327ec54da5974f1afd2c4` with Rockbox source
  `b5ceaa250ce987808b0026d96bcfbd8919d04f37`.
- Audited the inherited three-layer implementation: both Y2 Centre keylayouts
  use `ENTER WAKE_DROPPED`, Rockbox consumes the orphan post-wake release, and a
  Rockbox-only post-boot `SCREEN_ON` receiver restores the existing `singleTask`
  activity without touching audio.
- Added `00_tools/validate_y2_beta2_10_centre_button_wake.py`; its deterministic
  source-contract result is `12/12` checks passed.
- Added the active work record and exact final regression procedure in
  `00_project_docs/BETA_2_10_CENTRE_BUTTON_WAKE.md`.
# 2026-08-21 — Bluetooth Stock V8 accepted in both boot orders

- The exact V8 artifact was flashed and tested Stock-first, then rehashed,
  flashed again, and tested Rockbox-first. Both writes completed at
  `STEP:DONE`/`PROGRESS:100`; package SHA-256 remained
  `98C09F61598C1E4D39009D28F0B3CFEE7FEC80CE6928A4A84AF1E59774A9504F`.
- Stock's automatic media scan returned without a USB-storage cycle, and its
  Music library populated. Stock freshly paired the JBL in the first order;
  Rockbox freshly paired it after the second clean flash. The following UI in
  each order inherited the shared Android bond and reconnected successfully.
- Both UIs passed A2DP playback, Y2 play/pause and Next, disconnect pause,
  reconnect, and resumed JBL playback. The Rockbox presentation regression
  showed no persistent upper-right artifacts.
- Four copied V8 SD sessions identify the exact build. Both Stock sessions used
  one successful native Splash start and completed foreground isolation; both
  Rockbox sessions completed hidden-Stock cleanup. All four quiesced without a
  V7 relaunch loop or route failure. Beta V2 Bluetooth item 7 is complete.
- A fresh-Rockbox-first `0 ms` wheel-vibration regression was independently
  exposed during the reverse-order run. It remains owned by the wheel gate and
  will be repaired from the integrated mainline; no wheel change is folded into
  this accepted Bluetooth branch.

# 2026-08-21 — Stock Bluetooth V7 SD root cause fixed in V8 candidate

- V7 SD evidence proves its first Stock start succeeded into signed Splash and
  first-run language selection. The script incorrectly demanded exact Main,
  relaunched Main ten times over the legitimate language page, failed at uptime
  88.13 seconds, and never created its Stock-quiesced marker. The presentation
  guard consequently released through its 75-second fail-open at uptime 80.20
  seconds, matching the delayed dim/black reveal.
- Stock Files saw the SD music while Music stayed empty. Offline source confirms
  first-use scanning starts from Stock Main; the repeated launches disrupted
  that normal startup path. Stock launcher, Bluetooth, MediaProvider, Settings,
  userdata, and accepted Rockbox Bluetooth remain exact, so payload mixing is
  ruled out.
- V8 starts signed Stock Splash once and passively accepts any signed Stock-owned
  foreground Activity, including Splash, first-run language, scan UI and Main.
  It never relaunches Main over a legitimate Stock page and retains V7's
  Rockbox hidden-Stock cleanup.
- Built `beta2-07-bluetooth-stock-v8-test.zip`, SHA-256
  `98C09F61598C1E4D39009D28F0B3CFEE7FEC80CE6928A4A84AF1E59774A9504F`.
  Focused validation passes 10/10, writer validation passes 9/9, repeat builds
  are byte-identical, and the offline plan reports 12 writes, zero protected
  overlaps, no whole-user erase, and no device access.

# 2026-08-21 — Stock Bluetooth V7 closes the measured presentation gaps

- V6 physically passed native Stock discovery, pairing, A2DP playback,
  controls, disconnect pause, reconnect and resumed JBL playback. Its following
  no-button Rockbox boot also reconnected the JBL and resumed A2DP playback.
  The Bluetooth implementation itself is therefore preserved and functional.
- Presentation still failed. Stock's native animation was released at uptime
  58.40 seconds but Stock Main did not own foreground until 67.79 seconds. On
  the Rockbox boot, a paired-device reconnect restarted `com.innioasis.y2`;
  evidence found it alive after Rockbox foreground ownership. Its
  `Y1Application` unconditionally starts vendor `StateBarService`, matching the
  persistent upper-right residue. The prior clean boot had no Stock process.
- V7 starts from exact V6 and changes only the route and guard scripts in boot
  and recovery. It holds native animation until Stock Main is foreground and
  isolated, and force-stops hidden Stock after Rockbox foreground ownership but
  before Rockbox's first complete frame/root reveal. A failed cleanup stops the
  handoff rather than exposing another dirty surface. The Volume-Up ready
  haptic is moved to the same foreground/quiescence boundary.
- Built `beta2-07-bluetooth-stock-v7-test.zip`, SHA-256
  `1A66A8CD252F3D9997C411EA08991A19A74F8AB6C577530320492D88FA5BB0B8`.
  Focused validation passes 10/10, writer validation passes 9/9, repeat builds
  are byte-identical, and no device was accessed.

# 2026-08-21 — Stock Bluetooth V6 repairs the proven foreground omission

- V5 physical evidence proves the LK and route reconstruction worked:
  `UNKNOWN BOOT` became physical Volume Up and selected the Stock route.
  However, root brought `Y2FirmwareHomeActivity` forward and the app logged
  `FirmwareRoute:stock route, no activity launched`. All later window samples
  remained on that blank Rockbox HOME activity, exactly matching the black
  screen and upper-right artifacts. Stock Main was never launched.
- V6 starts again from exact Stock V3, which contains the physically accepted
  Rockbox Bluetooth V2 payload and the Stock isolation that passed native
  Bluetooth under normal boot. It retains V5's bounded `SW_REBOOT=3` marker
  and adds only a conditional root handoff: after the router accepts the
  reconstructed Volume-Up Stock route and blocks Rockbox, explicitly start the
  signed Stock Main activity and prove it owns foreground.
- Built `beta2-07-bluetooth-stock-v6-test.zip`, SHA-256
  `D729B48953235E5BA1E248CDE8D32469059675418B575541AFCE7DDF232220A3`.
  Repeat builds match; firmware checks pass 12/12, writer checks pass 9/9, and
  both full offline preflights bind the exact artifact, plan 12 intended
  writes, find zero protected overlaps, and report no device access.

# 2026-08-21 — Stock Bluetooth V5 replaces rejected alarm marker

- Stock V4 physically reached Android's power-off alarm screen because its
  Volume-Up marker was MediaTek `ALARM_BOOT`. The normal power menu was
  unavailable; one pinhole reset recovered the powered-off device cleanly. V4
  is rejected and no Bluetooth test was attempted.
- Stock V5 returns to the exact Stock V3 base and encodes Volume Up as
  `SW_REBOOT=3`. MediaTek LK loads ordinary `boot.img` for that mode and emits
  no factory/meta tag. The exact unchanged kernel reports this otherwise
  unnamed mode through `/proc/boot_mode` as `UNKNOWN BOOT`, which the root route
  script maps back to physical Volume Up before applying the saved route map.
- Built `beta2-07-bluetooth-stock-v5-test.zip`, SHA-256
  `20FC528CAA59F809B09410B16C054E59D0CB59B71D4C2289F3B683A6B79994BA`.
  Only LK and one script in boot/recovery differ from V3; both kernels and all
  Bluetooth, Stock, system, userdata, and remaining partition payloads are
  exact. Repeat builds match; firmware checks pass 12/12, writer checks pass
  9/9, and the complete offline writer preflight reports 12 intended writes,
  zero protected overlaps, and no device access.

# 2026-08-21 — Stock Bluetooth V4 removes the factory-boot variable

- Stock V3 physically proved its Rockbox-runtime isolation, but JBL discovery
  still failed when Stock was entered through Volume Up. A controlled route-map
  swap then entered Stock through normal no-button boot on the exact same
  installed image. The native page immediately found the JBL and TV; JBL
  pairing, A2DP audio, Stock controls, disconnect pause, reconnect, and resumed
  JBL playback all passed.
- The controlled test isolates Volume Up's MediaTek `FACTORY_BOOT` environment
  as the remaining cause. Stock V4 changes that LK input to `ALARM_BOOT`, which
  loads normal boot without the factory/meta tag, while the route script maps
  the resulting `/proc/boot_mode` indication back to physical Volume Up.
- Built `beta2-07-bluetooth-stock-v4-test.zip`, SHA-256
  `014CA7E2F6B462EF25BD8BA42C0BE6D6C60A9331A8843428E405C8649F530A00`.
  Only LK and the route script inside boot/recovery differ from V3; the kernels,
  system, Stock and Rockbox Bluetooth implementations, userdata, and all other
  partitions remain exact. Repeat builds are byte-identical; firmware checks
  pass 12/12, writer checks pass 9/9, and the complete offline writer preflight
  plans 12 writes with zero protected overlaps and no device access.

# 2026-08-20 — Stock Bluetooth V3 runtime-isolation candidate ready

- Stock V2 physically failed native discovery: the actively discoverable JBL
  Flip 6 did not appear during the first scan, Bluetooth off/on retry, or page
  reopen. Its diagnostic storm was gone, so load reduction alone was not the
  complete fix.
- Exact image comparison also rules out userdata. The remaining meaningful
  Stock-route difference is Rockbox's active route/storage/media receivers and
  persistent route guard after Stock reaches foreground.
- Stock V3 restores those Rockbox components at each boot, then on the Stock
  route disables the three receivers, force-stops Rockbox, records an isolation
  marker, and exits the route guard. The accepted root USB broker and all
  non-Stock behavior remain intact.
- Built `beta2-07-bluetooth-stock-v3-test.zip`, SHA-256
  `D073603CD4730291BAB33B2F25A921F827DB7EF81BC546409A56D4F6CF989D18`.
  Only two scripts inside boot and recovery differ from Stock V2; kernels and
  every other partition are exact. Repeat build is byte-identical; firmware
  checks pass `11/11`, writer checks pass `9/9`, and both preflights report no
  device access. Physical testing remains.

# 2026-08-20 — Stock Bluetooth V2 regression fix ready

- Untouched official Stock 3.1.7 physically passed native JBL Flip 6 discovery,
  pairing, A2DP playback, Stock play/pause and next, disconnect pause, automatic
  reconnect, and resumed playback. The earlier manufacturer-defect conclusion
  is rejected; the accepted integrated build has a runtime regression.
- Failed integrated evidence shows Stock's hidden A2DP connect call was
  accepted, then fell back to disconnected after about nine seconds while load
  averages remained around 8.5–10.3. Two live log collectors, repeated system
  snapshots/storage copies, and thousands of short-lived diagnostic helpers
  continued after foreground readiness.
- A binary audit proves the Bluetooth framework, APKs, signed Stock launcher,
  native libraries, kernel, and firmware are exact official-Stock files.
- Stock V2 retains the native Stock Bluetooth page and accepted Bluetooth V2
  system image. It stops route diagnostics at foreground readiness and replaces
  the duplicate early collector with a single marker. Only two scripts inside
  boot and recovery change; both kernels and every other partition remain
  exact.
- Built `beta2-07-bluetooth-stock-v2-test.zip`, SHA-256
  `83C9AFF38D545A84948A549BE5E1040CDBD07726E96E60CD570648F833C174F1`.
  Repeat builds are byte-identical; firmware checks pass `12/12` and guarded-
  writer checks pass `9/9` without device access. Physical testing remains.
# 2026-08-19 — Beta V2 Bluetooth V2 physically accepted

- The exact guarded V2 image completed with `STEP:DONE`, `PROGRESS:100`,
  verified partition tables, no protected auxiliary reset, and no unnecessary
  PRELOADER rewrite.
- Normal boot reached the Rockbox root UI without upper-right artifacts.
  Bluetooth Settings opened cleanly, Bluetooth enabled, and a JBL Flip 6 paired
  and carried active Rockbox playback over A2DP.
- Wheel volume, Y2 play/pause, Y2 next/previous, JBL play/pause, and JBL next all
  worked. The JBL does not expose triple-press previous; its triple press was
  interpreted as next plus pause, so that hardware behavior is not a Y2 fault.
- Bluetooth loss safely paused playback. Manual Play resumed locally, and JBL
  reconnection transferred playback back over A2DP. Reopening Settings and Back
  returned cleanly to Rockbox.
- SD evidence identifies `beta2-07-bluetooth-v2` and records two successful
  resolved Settings launches, two A2DP connections, one disconnect and local
  fallback, reconnect refresh, 23 play/pause and 11 next key-down events, and no
  Rockbox crash or ANR.
- Beta V2 checklist item 7 is complete. Parked boot-presentation work remains
  isolated.

# 2026-08-19 — Bluetooth V2 rebased onto accepted Wheel V3

- Merged accepted Wheel V3 into the isolated `beta2/07-bluetooth` branch and
  retained the Bluetooth V1 implementation unchanged. Both the top repository
  and Android submodule are on their Bluetooth branches; parked boot work is
  excluded.
- V1 was superseded without a physical flash because its Wheel V2 baseline no
  longer met the strengthened Stock/Rockbox haptic-separation gate.
- Built `beta2-07-bluetooth-v2-test.zip`, size `362388778`, SHA-256
  `0893FCB424C400DB1D8E1AFA2317A3B5B6A32592D47B6F71A20F47646CA167AA`.
  Only `system.img` changes from accepted Wheel V3; native code, resources,
  boot, recovery, userdata, and every other partition remain exact.
- A clean repeat build reproduced APK SHA-256
  `2A941913B350B8C38502197CED34BEE1A7410DC6C8905745A03514B56C1F9DB6`
  and the package hash. Focused checks pass `19/19`; guarded-writer checks pass
  `9/9`; offline preflight accessed no device.

# 2026-08-19 — Beta V2 item 07 Bluetooth V1 candidate

- Started isolated branch `beta2/07-bluetooth` from the merged, physically
  accepted Wheel V2 baseline. Parked boot-presentation work remains excluded.
- Reconciled the regression boundary: V92's immediate foreground Settings
  launch physically opened Bluetooth and paired, while V99 changed that path
  to a delayed service-context runnable and physically showed only a brief
  glitch.
- V1 resolves and starts Bluetooth Settings synchronously from the live
  Rockbox Activity, with a safe service fallback only when no Activity exists.
  A launch is reported successful only after Android accepts the actual start.
- Added standard and legacy MediaTek A2DP broadcast coverage, active-track
  route refresh, explicit disconnect-to-wired/local recovery, null-safe media
  button handling, and SD route/control diagnostics.
- Built `beta2-07-bluetooth-v1-test.zip`, size `362385727`, SHA-256
  `E96F8D29BC80DC0876794293A9384EF7530CF62FFB3FB38AFA7354F5A0413C76`.
  Only `system.img` changes from accepted Wheel V2. Native Rockbox, codecs,
  resources, boot, recovery, userdata, and every other partition remain exact.
- Legacy Android 19 compilation succeeds, focused validation passes `19/19`,
  both APK and full-package repeat builds are byte-identical, and guarded-
  writer/launcher validation passes `9/9` with offline preflights proving no
  device access. Physical testing remains required; this is not a Beta release.

# 2026-08-19 — Wheel V3 independently preserves Stock and Rockbox haptics

- The exact Wheel V3 guarded image completed with `STEP:DONE`, `PROGRESS:100`,
  exact CID/geometry checks, partition-table verification, no protected
  auxiliary reset, and no unnecessary PRELOADER rewrite.
- Stock Key vibration ON survived Rockbox `0 ms` and a forced Rockbox shutdown.
  Stock OFF then survived Rockbox `90 ms`. Re-enabling Stock left Rockbox's
  saved `90 ms` unchanged, proving separation in both directions.
- Rockbox `0 ms` was silent; `90 ms` produced one clear buzz per wheel step.
  Screen sleep/Centre wake remained responsive and retained the Rockbox value.
- SD evidence records 18 Rockbox entries paired with 18 complete restores. Both
  Stock values were captured, every write read back exactly, every journal was
  disarmed, and no isolation operation failed.
- A first-boot upper-right artifact remained for ten seconds but did not recur
  on either later Rockbox cold boot. It is retained as presentation/overlay
  evidence and did not affect haptic acceptance.
- Beta V2 checklist item 6 is complete on V3.

# 2026-08-19 — Wheel V2 separation reopened; crash-safe V3 ready

- Reopened checklist item 6 because V2 only observed Stock's pre-existing OFF
  value and held it in Activity memory. A forced shutdown could bypass the
  lifecycle restore and leak Rockbox's vendor-path suppression into Stock.
- V3 keeps Stock's Key vibration ON/OFF choice separate from Rockbox's bounded
  `0–220 ms` intensity. It journals the Stock value and suppression-active flag
  in SettingsProvider, uses ordered save/arm/suppress and
  restore/verify/disarm writes, and recovers stale suppression on Stock and
  Boot Settings routes.
- Built `beta2-06-wheel-vibration-v3-test.zip`, size `362386809`, SHA-256
  `760DD3CE198B78516468F96ED0BB9E76715D1CE747B205ED50C0D403D59417F1`.
  Only `system.img` changes from accepted Wheel V2; accepted native libraries,
  Rockbox resources, boot/userdata, and all other partitions remain exact.
- A clean repeat build reproduced the APK and package hashes. Focused checks
  pass `21/21`, including 14 interrupted-write/power-loss states; guarded
  writer checks pass `9/9`, and offline preflight accessed no device.
- Physical acceptance now requires both Stock directions: Stock ON must survive
  Rockbox `0 ms` and forced shutdown; Stock OFF must survive Rockbox non-zero;
  each Rockbox intensity must also remain unchanged by Stock's setting.
# 2026-08-19 — Beta V2 item 06 wheel vibration physically accepted

- The V2 guarded flash completed with `STEP:DONE`, `PROGRESS:100`, exact Y2
  CID/geometry and partition-table verification, protected auxiliary resets
  suppressed, and no unnecessary PRELOADER rewrite.
- The persisted `0 ms` value produced no vibration or selection beep in
  Settings or at the Rockbox root. `90 ms` restored feedback; `25 ms` and
  `40 ms` were softer/shorter, while `220 ms` was clearly stronger/longer.
  Feedback remained one buzz per wheel step with no duplicate vendor buzz.
- Returning to `0 ms` silenced Rockbox again. Sleep and Centre wake remained
  responsive, and `0 ms` survived a full power cycle and Boot Settings restart.
- The Stock isolation observation was also resolved from SD evidence. Stock's
  prior global haptic policy was already `0`; Rockbox observed that exact value
  at each foreground entry and all 13 matching pause/handoff restorations wrote
  and observed `0`. There were no suppression/restoration failures, so Stock's
  silent navigation was not a leaked Rockbox preference.
- The SD marker recorded explicit wheel requests across the complete bounded
  `0–220 ms` map, including every physically compared value. Beta V2
  checklist item 6 is complete. The unrelated uncertain shutdown/route event
  remains owned by item 13 rather than this branch.

# 2026-08-19 — Wheel-vibration V1 rejected; V2 candidate ready

- V1 booted responsively, saved and redisplayed `0 ms`, and produced no beep,
  but still vibrated on every wheel step. It is rejected.
- SD evidence proves V1 worked as implemented: each wheel event recorded
  `implicitHaptic=false`, `implicitSound=false`, setting index `0`, and an
  explicit `0 ms` vibrator cancellation.
- The actual remaining source is the MediaTek vendor InputReader. Kernel logs
  show its thread starting a fixed value-60 vibration before Rockbox receives
  the DPAD event; framework logs show it reading
  `haptic_feedback_enabled=1` on each key.
- V2 temporarily suppresses that vendor setting only while Rockbox is
  foreground and restores the exact prior value during activity pause/destroy.
  Stock and USB foreground ownership therefore retain their original policy.
- The exact Y2 framework declares `WRITE_SETTINGS` as a normal permission, and
  the V2 APK requests it. Rockbox's explicit bounded `0–220 ms` path remains
  the sole foreground wheel-feedback owner.
- Built `beta2-06-wheel-vibration-v2-test.zip`, size `362383561`, SHA-256
  `1FB76BB4147EEE86F143B6FE689C9FBFEFDFEC2CE09AB26AB265B998EF407CC0`.
  Only `system.img` changes from accepted Time/Date V2; all native libraries
  and resources remain exact.
- Focused validation passes `18/18`, clean repeat APK and package builds are
  byte-identical, and guarded-writer/launcher validation passes `9/9` with
  both offline preflights proving no device access. Physical testing remains
  required; this is not a Beta release.

# 2026-08-19 — Beta V2 item 06 wheel-vibration V1 candidate

- Started isolated branch `beta2/06-wheel-vibration-intensity` from the merged,
  physically accepted Time/Date V2 baseline.
- Reconciled V99 physical evidence: selecting `0 ms` produced a logged
  Rockbox request with `total_ms=0` and cancelled the explicit vibrator, while
  the later failed wheel scroll generated no Rockbox vibrator request. The
  remaining feedback therefore belongs to the parallel Android View/input
  feedback path.
- V1 disables haptic and selection-sound feedback on the focused Rockbox
  framebuffer only. It does not change Android's global settings or Stock UI.
  Rockbox's explicit bounded `0–220 ms` path and `0 ms` cancel remain intact.
- Added SD markers for each DPAD wheel key-down, including the live implicit
  haptic and sound state.
- Built `beta2-06-wheel-vibration-v1-test.zip`, size `362382925`, SHA-256
  `5BCB95AF6701077DE49EB5C25DB9C0BA881B2974CBECD9830FE09D98E24EA353`.
  Only `system.img` differs from accepted Time/Date V2; within the APK only
  `classes.dex` differs, and all native libraries/resources are identical.
- Focused offline validation passes `16/16`; repeat APK and full-package builds
  are byte-identical; guarded-writer/launcher validation passes `9/9`, with
  both preflights proving no device access. Physical testing remains required;
  this is not a Beta release.

# 2026-08-19 — Beta V2 item 05 time/date physically accepted

- The exact Time/Date V2 guarded flash completed with `STEP:DONE`,
  `PROGRESS:100`, exact Y2 CID/geometry verification, MBR/EBR readback, no
  protected auxiliary resets, and no unnecessary PRELOADER rewrite.
- Rockbox saved the selected value twice. Each `Time and date saved` message
  cleared automatically after about one second, returned to the Time & Date
  page, and left Back/Menu and the rest of the UI responsive.
- The corrected time showed advancing seconds before and after screen
  sleep/Centre wake.
- A complete power-off and Rockbox cold boot retained the corrected date/time.
  Volume-Up Stock boot then showed the same accurate time and the correct
  Wednesday label for 19 August 2026. January 2022 did not return.
- `System → Restart Rockbox` did not respond to Centre. The stronger full cold
  reboot still proved persistence across complete process recreation; the
  separate menu action repair is deferred to Beta V3.
- Beta V2 checklist item 5 is complete. The branch is ready to merge into
  the integration baseline; the next unresolved release gate is item 6, wheel
  vibration intensity.

# 2026-08-18 — Beta V2 item 05 time/date V2 ready for physical test

- V1 physically displayed `Time and date saved`, proving that the complete
  editor/JNI/broker/RTC path returned success, but Rockbox remained frozen on
  the success splash. Android input haptics and display sleep/wake remained
  responsive.
- SD evidence records request `20260818.002136`, the wall-clock jump from
  `1640995693926` to `1787012496762` ms, and broker `status=ok`. The writer did
  not falsely acknowledge the request.
- Root cause is the Rockbox hosted scheduler: its tick and callback POSIX
  timers used `CLOCK_REALTIME`, so the multi-year civil-time correction stopped
  tick-dependent UI continuation on the Y2 Android 4.4/Linux stack.
- V2 changes those two elapsed-runtime timers to `CLOCK_MONOTONIC`. The V1
  verified RTC writer and broker are preserved exactly; no boot-presentation
  work is included.
- The repeat ARM build is byte-identical. Disassembly confirms both
  `timer_create` sites pass clock ID 1. Inside the APK, only
  `lib/armeabi/librockbox.so` changes from V1, excluding signing metadata.
- Built `build-intermediates/beta2-05-time-date-v2-test.zip` at `362380925`
  bytes with SHA-256
  `70F66416D5614DBAA23E78E31E388F901DC0C40B7A03AB38242BC82F379833EF`.
  Only `system.img` changes from V1; all other partitions are byte-identical.
- Focused validation passes `18/18`, the repeat package is byte-identical, and
  guarded writer/launcher validation passes `9/9` with no device access. Item
  5 remains pending physical save, UI continuation, and persistence testing.

# 2026-08-18 — Beta V2 item 05 time/date V1 ready for physical test

- Started `beta2/05-time-date-persistence` from accepted `main` commit
  `3c9d53a`, with the boot-feedback branch kept parked and out of scope.
- Reconciled V90–V99 evidence. V98 proved the selected calendar value reached
  the Android service but app-level `SET_TIME` was denied. V99's root fallback
  could falsely acknowledge success because KitKat Toolbox `date -s` discards
  the RTC ioctl result, the Y2 image has no `hwclock`, and the broker performed
  no live readback.
- Added a root-only ARM clock writer that validates the complete calendar,
  uses `ANDROID_ALARM_SET_RTC` with a strict `/dev/rtc0` fallback, and returns
  success only after live-clock verification within four seconds.
- Reworked only the clock portion of the existing V99 system broker. The
  current-boot protocol, Rockbox/JNI/Java path, route persistence, USB cleanup,
  and all other broker behavior are preserved.
- Built `build-intermediates/beta2-05-time-date-v1-test.zip` from physically
  accepted Overlay V7. Only `system.img` changes; boot/recovery, the APK,
  native libraries, and every non-system partition remain byte-identical.
- Locked package SHA-256:
  `AE3C8E343B511EDA6B695C0CB003E075B9AD2BC031DF626287D455C0DEAAC22B`.
- Focused validation passed `14/14`, a repeat build was byte-identical, and the
  guarded writer/launcher safety gate passed `9/9`. No device was accessed.
- Physical acceptance must still prove save, live advance, sleep/wake,
  Rockbox restart, full power-off persistence, Stock UI agreement, and no
  January 2022 reversion. Item 5 remains pending.

# 2026-08-14 - Overlay V4 Physical Failure; V5 Binder Session Candidate Ready

Status: V4 rejected; V5 offline gates pass

- The exact V4 guarded flash completed at 100 percent. No-button Rockbox boot,
  USB-screen timing, activation, both Mac mounts, and both safe ejections
  passed.
- Device-side disable changed the button to `Turn on USB storage`, but no
  restoring shield appeared. After ten seconds the USB screen and upper-right
  artifacts remained. Unplug caused a brief black screen, then returned a
  responsive artifact-free Rockbox root; V3's popup did not recur.
- The root marker proves V4's fullscreen lifecycle worked: every requested
  `5895` pass was observed. The failure was an earlier authority gap. Native
  Rockbox treated its expiring process-local launch authorization as USB-ready
  proof but never transferred that proof to the route process.
- At USB export the route process therefore saw
  `rockboxUsbSessionReady=false`, ignored `MEDIA_EJECT` and `MEDIA_UNMOUNTED`,
  and never armed the return shield. Unplug made Android recreate Rockbox
  outside the guarded return path.
- V5 stores native-main USB readiness in the existing single-owner Binder
  provider, bound to current boot ID and Rockbox route. The route process can
  query it later without launch-token age or cross-process preference races.
- Legacy Android 19 compilation succeeded with version code 104 and identity
  `1.0-beta2-04-overlay-v5`. The package is 362,369,496 bytes with SHA-256
  `F9426CCBEB69CAA776228D341EC7F4D529ACDF38EF9CD1A03BF2BA4CC1BB25F8`.
  Only `system.img` changes from accepted v6.
- Focused validation passes 16/16 and guarded-writer/launcher validation passes
  9/9 without device access. Physical V5 acceptance must return Rockbox cleanly
  while the cable remains connected.

# 2026-08-14 - Overlay V3 Partial Pass; V4 Deterministic Candidate Ready

Status: V3 deadlock fixed but visual return failed; V4 offline gates pass

- The exact V3 guarded flash completed successfully. Rockbox enabled USB
  storage, both Mac volumes mounted and were safely ejected, and device-side
  disable returned from `Rockbox Restoring storage...` to a responsive root UI
  after about three seconds. This resolves the permanent V1/V2 deadlock.
- The complete Volume-Up Stock USB lifecycle also passed. Item 4 remains open
  because Rockbox briefly showed upper-right SystemUI artifacts after storage
  disable; unplug produced a brief popup and cleared them.
- SD evidence found no crash, ANR, fatal exception, process death, or filesystem
  fault. Android reset Rockbox's decor visibility to zero, while the route
  process hid its shield after observing a stale main-process USB-return
  preference before the real framebuffer was ready.
- V4 retains already-owned USB return through stale preference snapshots,
  applies fullscreen state to the shield window, and reasserts Rockbox's
  fullscreen lifecycle after vendor visibility/focus resets.
- Legacy Android 19 compilation succeeded with version code 103 and identity
  `1.0-beta2-04-overlay-v4`. APK SHA-256 is
  `D366AC2C5C5D63C6E86F9B5249F0733DB1F323319BE712B73826A0534F881A95`.
- The focused package is 362,368,426 bytes with SHA-256
  `78E543B16209AB7D253C50DE6C259279CC7E6E0FEE53871294E86DB4E0030912`.
  Only `system.img` changes from accepted v6; boot, recovery, storage layout,
  userdata, cache, preloader, LK, and logo are preserved byte-for-byte.
- Focused source/APK/system/package validation passes 14/14. The guarded writer
  and launcher pass 9/9 without device access. Physical V4 acceptance must show
  a clean Rockbox USB return with no artifact or popup.

# 2026-08-14 - Overlay V2 Physical Failure; V3 Deterministic Handoff Started

Status: v2 rejected; v3 locked candidate ready for guarded physical test

- The exact V2 guarded flash completed at 100 percent. No-button boot reached
  Rockbox, but took approximately 64 seconds. The project owner restored boot
  duration/presentation to the Beta V2 release gate: target under ten
  seconds, hard maximum fifteen seconds.
- Rockbox USB export passed through both Mac mounts and safe ejection, but
  device-side disable remained on `Rockbox Restoring storage...`; cable removal
  did not recover it.
- Live evidence proved both volumes mounted read/write with no crash, ANR, or
  filesystem fault. The route process authorized Rockbox, then the new main
  process read stale/reset `selected=unset`, `route=unset`, and
  `rockboxLaunchAllowed=false`. `RockboxService` correctly denied that invalid
  state, leaving the shield without a framebuffer-ready event.
- The overlay changes did not modify `Y2BootState` or the route shield. V1 and
  V2 exposed a latent Android 4.4 `MODE_MULTI_PROCESS` overwrite race already
  present in the accepted USB baseline: V1 lost the mount-return flag; V2 lost
  the launch authorization.
- V3 now sends relaunch authorization through the existing single-owner Binder
  provider, bound to current boot ID, Rockbox route, and a 15-second freshness
  window. Process-health bookkeeping is isolated in its own preference file,
  and the route process remains the sole owner of USB-return completion.
- The legacy Android 19 build compiled and signed version code 102,
  `1.0-beta2-04-overlay-v3`. The deterministic package reproduced twice at
  362,367,717 bytes with SHA-256
  `DE18D37C1CFF44F509E7168FB97D334D51ADAD25393E1D8024B2B4A8A8AFF0F2`.
  Only `system.img` changes from accepted v6.
- Focused source/APK/system/package validation passes 12/12. The dedicated
  Python 3.10 guarded binding, wrapper, and launcher pass 9/9 with exact Y2
  CID/geometry, 12 ordered writes, PRELOADER last, no whole-USER erase, no
  protected auxiliary resets, and complete payload rehash before connection.
- A real launcher invocation was supplied `N` and stopped after offline
  preflight without device access. The next authority boundary is the exact
  `FLASH OVERLAY V3` confirmation; no V3 device action has occurred.

# 2026-08-14 - Beta V3 Gate Feature List Established

Status: planned; blocked on completion of Beta V2

- Formalized the version naming: the existing second-beta checklist is public
  `Beta V2`; the following public beta is `Beta V3`.
- Compared every actionable item from the public-beta Reddit feedback thread
  against the Beta V2 gate instead of copying the whole thread into the next
  release.
- Bluetooth, baseline PictureFlow stability, data preservation, rollback, and
  Mac regression remain owned by Beta V2.
- Created `BETA_V1_3_0_GATE_FEATURE_LIST.md` for the uncovered EQ, lyrics,
  360p-theme diagnostics, expanded album-art handling, library navigation,
  update-safe installer, upstream-plan, and community-theme work, plus the
  power-lock, Wi-Fi, and boot-polish features already deferred from Beta V2.
- Beta V3 cannot begin by inheriting an incomplete Beta V2 gate and cannot ship
  unless the accepted Beta V2 behavior passes its complete regression suite.

# 2026-08-14 - Beta V2 Item 4 Overlay-Suppression v1 Physical Failure

Status: v1 rejected; v2 focused candidate and guarded launcher ready offline

- V1 booted to Rockbox, opened USB Storage, exported both volumes, and allowed
  both volumes to be safely ejected from macOS.
- Disabling USB Storage then remained indefinitely on
  `Rockbox Restoring storage...`. Menu/Back, cable removal, and sleep/wake did
  not recover the UI; a full power-off was required.
- The complete 921,905-byte SD marker is preserved with SHA-256
  `79A4C694129DBB56D4E4AD2D1C91B981357AF5CD60F93C3D2F6F10B51961F97A`.
- Evidence proves the route process committed a valid `MEDIA_MOUNTED` return,
  while Rockbox's main process retained stale `MEDIA_UNMOUNTED` state through
  Android 4.4 cross-process preferences. Both volumes were mounted/readable;
  there was no crash, ANR, filesystem error, or missing storage.
- V2 keeps the V1 fullscreen suppression but makes verified live mount and
  readability authoritative. The locked legacy build completed successfully
  with APK identity `1.0-beta2-04-overlay-v2`, version code `101`, and a clean
  ext4 system image.
- The deterministic package was reproduced at 362,365,841 bytes with SHA-256
  `C244131A6FE86E0F51ADD48C59F673ECBC7F7CB79A4B6050A34EAF1B4B630C14`.
  Only `system.img` changes from the physically accepted v6 base.
- Focused validation passes 6/6. The dedicated Python 3.10 guarded binding,
  execution wrapper, and launcher pass 9/9 with 12 exact writes, PRELOADER
  last, no whole-user erase, no auxiliary resets, and no device access.

# 2026-08-14 - Beta V2 Item 4 Overlay-Suppression v1 Ready

Status: focused candidate and guarded writer pass offline; no device accessed

- Both repositories now use the dedicated
  `beta2/04-rockbox-stock-overlay-suppression` branch based on the physically
  accepted item 3 baseline.
- Item 3 logs proved the brief Rockbox-unplug message was not a crash. The
  remaining visible fault was a short top-right SystemUI/menu artifact after
  USB return, while Stock media scanning itself remained functional.
- V1 gives RockboxActivity Android's black fullscreen no-title theme, keeps a
  black window behind its recreated Surface, and reapplies immersive fullscreen
  ownership on create, resume, and window focus.
- The Android 4.4/SDK 19 build completed in the locked legacy container. APK
  manifest and bytecode inspection confirmed version
  `1.0-beta2-04-overlay-v1`, the fullscreen theme, and all ownership hooks.
- APK SHA-256:
  `3A29A98ED55D7D0BF36CE5E8A1708E043E826A9BDD09F887B1AB896F87791DD5`.
  System SHA-256:
  `C228A3DBEF1BBEFCFA94B4F2568ABA0FDF6E3DBD63FFF8B4C0B7561ECF0E693F`.
- The deterministic focused package changes only `system.img` from accepted
  v6. Two package builds reproduced SHA-256
  `CD7FE55BCDD8DB8280D39E62664EE33ACFC44D02913335CFC19C8C15AB4AFBED`
  at 362,365,839 bytes.
- Focused validation passes 6/6. The hash-pinned guarded writer and launcher
  pass 9/9 with 12 exact writes, PRELOADER last, no whole-user erase, no
  auxiliary resets, and no device access.
- Physical acceptance must prove a clean Rockbox USB return without top-edge
  artifacts and then prove Stock media scanning still works normally.

# 2026-08-14 - Beta V2 USB Storage Lifecycle Physical Pass

Status: checklist item 3 complete; branch paused

- Work and evidence were isolated on `beta2/03-usb-storage-lifecycle` in both
  repositories, based on the accepted first-connect branch.
- Stock enabled storage and mounted `NO NAME` plus `SD_CARD` on the Mac. Both
  were safely ejected, storage disabled, and the expected media-scan prompt
  appeared. Cable removal returned to Stock without a crash, freeze, lost
  storage, or second-connection requirement.
- Rockbox enabled storage and mounted both volumes. Both were safely ejected;
  disabling storage showed `Rockbox restarting storage...` and returned to the
  Rockbox root. Cable removal left Rockbox stable.
- The SD card passed a read-only FAT32 verification: 15,393 files, no orphaned
  clusters, and exit code zero.
- The complete runtime marker has SHA-256
  `AA6FA0B6818FFDC2F86C61059D18976878A4FBE85C41593F5A61D3D0053B243`.
  It contains no fatal exception, app-process death, ANR, or crash dialog in the
  tested lifecycle. The brief self-clearing message on Rockbox unplug was not a
  crash.
- A short-lived top-edge/menu artifact is assigned to checklist item 4. The
  unwanted feedback beeps that appeared after USB activity are assigned to item
  6. Neither is silently discarded.
- No source or firmware change was required to pass item 3. Item 4, suppression
  of unwanted Stock overlays on Rockbox, is next.

# 2026-08-14 - Beta V2 USB First-Connect Physical Pass

Status: checklist item 2 complete; branch paused

- Work was isolated on `beta2/02-usb-first-connect` in both the top-level and
  Android repositories, based on the physically accepted v6 boot baseline.
- From the Rockbox root UI, the USB Storage screen appeared on the first cable
  insertion after about three seconds. The initially grey button was selectable
  and actionable. Unplugging without enabling storage returned Rockbox to the
  foreground after about 1.5 seconds.
- After a cold Volume-Up boot, Stock reached its root UI. The boot still showed
  a long black animation-to-Stock gap, which remains deferred Beta V3 boot
  presentation work.
- From the Stock root UI, the USB Storage screen appeared on the first cable
  insertion after about four seconds. `Turn on USB storage` was blue and ready
  immediately. Unplugging returned instantly to the Stock root UI without a
  hiccup.
- The prior V98 Stock first-insertion race did not recur. Item 2 passes on both
  routes and this branch is paused; item 3 USB storage lifecycle is next.

# 2026-08-14 - Boot Feedback v6 Functional Pass; Branch Paused

Status: Beta V2 item 1 function accepted; remaining presentation polish deferred

- The hash-pinned v6 guarded flash completed all 12 targets with
  `STEP:DONE`, `PROGRESS:100`, and verified MBR/EBR partition tables.
- Physical no-button boot retained the known static first image, followed by a
  long bright animation and then a dim animation, but Rockbox successfully
  reached its root UI. The v5 launch regression is resolved.
- Project-owner disposition: accept this as the Beta V2 functional pass, pause
  `beta2/01-boot-feedback-presentation`, and defer immediate-motion, duration,
  and brightness polish to Beta V3.
- The next active blocker is item 2, first-connection USB Storage UI, on its
  dedicated `beta2/02-usb-first-connect` branch. Existing evidence says
  Rockbox passed first insertion while Stock required an unplug/reconnect.

# 2026-08-14 - Boot Feedback v5 Rejected; v6 Functional Recovery Ready

Status: v5 physical fail; v6 candidate 7/7 and guarded writer 9/9 offline pass

- v5 no-button boot showed a static SPYCE frame for 6–9 seconds, then native
  animation. The screen dimmed after 20–40 seconds and Rockbox never appeared
  after more than two minutes.
- The SD card reported damage because it had previously been removed while the
  Y2 was powered. macOS found exactly one orphaned 32 KiB FAT cluster, repaired
  it, and corrected FSInfo. A subsequent filesystem verification passed and a
  complete read of all 15,045 files (about 76 GB) completed without any I/O
  error.
- The clean-card v5 retest failed identically. No new v5 application marker was
  written, proving the card was not the remaining cause and v5 is rejected.
- v6 restores v4's complete `system.img`, APK, storage gate, route script, and
  Rockbox launch implementation byte-for-byte. Only `sbin/y2v40routeguard.sh`
  changes inside `boot.img` and `recovery.img`; their kernels are unchanged.
- Presentation release is now an independent one-second watcher. UI readiness
  may end it early, but a 75-second absolute timeout or physical-route change
  always releases it. Animation can no longer decide whether Rockbox launches
  or remain indefinitely.
- Candidate:
  `build-intermediates/beta2-01-boot-feedback-v6-recovery-test.zip`
  (`362363932` bytes), SHA-256
  `B1872735240584535393BE1ADA8201213186347940EFE4F03A273AC51A3F2D4A`.
- Candidate validation passes 7/7 and guarded-writer validation passes 9/9.
  The early static frame and dimming remain open; v6 tests functional boot
  recovery before further aesthetic changes.

# 2026-08-13 - Beta V2 Boot Feedback v5 Ready for Focused Physical Test

Status: candidate 9/9 and guarded writer 9/9 offline pass; no device accessed

- v5 keeps the physically proven v2/v4 LK startup haptic, backlight, and first
  SPYCE frame byte-for-byte. The exact v4 kernel is also preserved in both
  boot images with SHA-256
  `B026B2859E9BF977ECA0B5F8506F67024143FBADB18E9C28C23F5E7B6A51118D`.
- The Rockbox coordinator starts at Android service readiness again, while its
  app-owned 100 ms gate waits for writable storage behind the still-running
  native animation. This removes the slow shell storage gate measured in v4.
- The coordinator acquires a bright-screen wake lock for Rockbox, Stock, and
  Boot Settings without setting a window brightness. Native animation remains
  the only visible Android boot surface at the existing normal brightness.
- A dedicated root release watcher polls the authenticated boot-ID-bound
  Rockbox readiness signal once per second. Unrelated broker/repair work can no
  longer delay the final animation release beyond the next watcher poll. The
  no-override wake lock remains held for a 1.2-second handoff grace after root
  readiness so the final transition cannot trigger Android's dim state.
- Candidate:
  `build-intermediates/beta2-01-boot-feedback-v5-focused-test.zip`
  (`362364093` bytes), SHA-256
  `D357F22B7C2900DE98771D8FA5B85997998A37D287BF611152A5AC4B3D620D93`.
- Two complete APK/system/package builds are byte-identical. Independent
  candidate validation passes 9/9 and dedicated guarded-writer validation
  passes 9/9 without device access or physical execution.
- The package changes only `boot.img`, `recovery.img`, and `system.img` from
  v4. Preloader, LK, logo, native bootanimation binary, route-button behavior,
  partition layout, and user-data policy remain unchanged.
- Exact kernel recovery found the MediaTek framebuffer/display symbols, but the
  image embeds no build configuration and no exact matching build tree exists.
  A compressed-kernel display hook cannot be validated to the same standard as
  the accepted recovery path. v5 therefore does not claim to remove the early
  static LK frame; physical testing targets the dim and final handoff defects.
- The hash-pinned launcher is
  `../y2-rbox-toolchains/Launch Y2 Beta2 Boot V5 Guarded Flash.command` and
  requires `FLASH BOOT V5` before any physical write.

# 2026-08-13 - Beta V2 Boot Feedback v4 Physical Result and v5 Root Cause

Status: v4 final handoff improved; issue remains open; v5 binary safety gate in progress

- The complete recovery flash of the hash-pinned v4 package finished with
  `STEP:DONE`, `PROGRESS:100`, and verified partition tables after an interrupted
  first connection was safely recovered by immediately rewriting the package.
- Physical no-button boot kept v2's immediate haptic and visible first SPYCE
  frame. The first frame remained static, native animation then ran for roughly
  30 seconds, the display dimmed, and Rockbox reached its root menu.
- The prior reported late black/glitch/restart sequence did not recur, so v4's
  native-owner/root-ready release materially improved the final handoff.
- Exact binary/timing analysis proves the static interval spans three owners:
  LK completes near 1.47 s, kernel init completes near 2.35 s, Android init
  starts near 4.12 s, and native `bootanimation` opens near 5.84 s.
- `bootanimation.zip`, a static `logo.bin` replacement, or an Android-init
  process cannot make motion begin with the first lit frame. A blocking LK loop
  would only delay the complete boot.
- The required v5 architecture is a phase-matched 20-fps chain: a non-blocking
  LK animator begins with backlight/haptic, the earliest display-safe kernel
  path continues the inherited framebuffer, and native Android animation takes
  over at the same elapsed phase until v4's Rockbox-ready release.
- The LK binary retains scheduler/timer, logo decompression, and display-update
  infrastructure. The stock kernel's kallsyms and exact `mtkfb_probe` path were
  recovered; the panel is `st7701_hvga_dsi_vdo_boe` at 480x360.
- Animation changes occupy only a 244x128 central rectangle, supporting a
  compact early implementation. The display dim is a separate coupled gate and
  must be prevented without reintroducing v3's application brightness ramp.
- No exact Y2 vendor kernel configuration was found. v5 remains analysis-only
  until exact-preimage LK/kernel hooks, deterministic builds, boot geometry,
  route/charging/fastboot preservation, and recovery safety validate offline.
- Late dmesg captures have overwritten the early framebuffer-allocation lines.
  The v5 implementation must derive the inherited framebuffer address from LK
  state/boot arguments and cross-check the kernel copy path; no address may be
  guessed.

# 2026-08-13 - Beta V2 Boot Feedback v4 Ready for Focused Physical Test

Status: candidate 11/11 and guarded writer 9/9 offline pass; no device accessed

- v4 remains on `beta2/01-boot-feedback-presentation` and preserves v2's
  physically accepted immediate LK haptic and first visible SPYCE frame.
- The native boot-animation binary now watches `y2.bootanim.rootready` instead
  of Android's generic exit property. Both names are 21 bytes, and the patched
  binary retains its exact 38,312-byte size, executable mode, owner, and SELinux
  label.
- Rockbox launches behind the native animation as soon as writable primary
  storage is ready. The generic Android boot-complete gate and v3 Java
  cold-boot overlay are removed from this handoff.
- Rockbox root readiness publishes an authenticated current-boot-ID signal and
  triggers the second haptic. The root guard releases native animation on its
  next poll; Stock and Boot Settings retain Android's normal release timing.
- A 120-cycle fail-open prevents an indefinite animation if Rockbox cannot
  reach its root menu.
- Candidate:
  `build-intermediates/beta2-01-boot-feedback-v4-focused-test.zip`
  (`362363668` bytes), SHA-256
  `E8CE2B5C7E0A4DDA6D5C773CA0318216156BEA58558C564CFA4F588D4B4FB59D`.
- Two complete APK/system/package builds are byte-identical. Independent
  candidate validation passes 11/11 and dedicated guarded-writer validation
  passes 9/9 without device access or physical execution.
- The v4 package changes only `boot.img`, `recovery.img`, and `system.img` from
  v3. Preloader, LK, logo, route-button behavior, partition layout, and user
  data policy remain unchanged.
- Known boundary: the static pre-Android first frame cannot be safely animated
  without Y2 LK/kernel display source. The v4 physical gate targets the later
  native-animation-to-Rockbox surface handoff.
- The hash-pinned launcher is
  `../y2-rbox-toolchains/Launch Y2 Beta2 Boot V4 Guarded Flash.command` and
  requires `FLASH BOOT V4` before any physical write.

# 2026-08-13 - Beta V2 Boot Feedback v3 Physical Result

Status: single Rockbox owner passed; complete boot presentation failed

- The guarded v3 flash completed with `STEP:DONE`, `PROGRESS:100`, verified
  MBR/EBR1/EBR2, and skipped the already-matching preloader.
- The no-button cold boot still showed the static first SPYCE frame before
  animation and a visible glitch during the later handoff.
- SD boot ID `6c032c9f-6a21-4573-b16f-2f7199e5c838` measures LK completion at
  1.470 s, Android init at 4.116 s, and native animation archive open at
  approximately 5.843 s. This retains the known roughly 4.4-second static
  pre-Android interval.
- Native `bootanimation` exits and destroys its SurfaceFlinger surface at
  approximately 16.35 s. Firmware Home is brought forward at 17.885 s,
  Rockbox starts at 18.152 s, and its activity is displayed at 20.586 s.
- During this handoff brightness remains at 128, then the application requests
  255 and Android ramps the hardware brightness upward. The surface gap plus
  brightness ramp explains the observed dim/glitch.
- v3's Java shield cannot appear above the native boot-animation surface. Its
  ownership model is therefore structurally unable to make that transition
  seamless.
- The previous timeout relaunch is absent: one Rockbox process launches, emits
  one root-ready haptic/signal, and releases the shield about 150 ms later.
- v4 must retain native animation ownership until Rockbox root readiness and
  make a direct fixed-brightness handoff. Issue 01 remains open.

# 2026-08-13 - Beta V2 Boot Feedback v3 Ready for Focused Physical Test

Status: candidate 9/9 and guarded writer 9/9 offline pass; no device accessed

- v3 remains on `beta2/01-boot-feedback-presentation` and preserves v2's
  physically accepted immediate LK haptic/visible-frame behavior.
- The Android route shield now starts at route-service readiness, carries all
  117 SPYCE frames at the elapsed boot phase, holds normal brightness, and
  remains visible until Rockbox reports its root menu ready.
- Rockbox launch remains gated by Android boot completion and quiet writable
  storage. The prior six-second timeout relaunch/fail-open path is removed, so
  the late handoff has one Rockbox activity and one visible shield owner.
- The destination-ready haptic remains tied to Rockbox root readiness; the
  shield is released 120 ms later, within the requested one-second handoff.
- Candidate:
  `build-intermediates/beta2-01-boot-feedback-v3-focused-test.zip`
  (`362361680` bytes), SHA-256
  `359BCABF54482B49004AF6239769F8E2FD769F3065E191A86BE7D09B5FBD374B`.
- A second package build is byte-identical. Independent artifact validation
  passes 9/9, and dedicated guarded-writer validation passes 9/9 without device
  access or physical execution.
- v3 changes only `boot.img`, `recovery.img`, and `system.img` from v2. The
  preloader, LK, logo, route-button safety, partition layout, and user-data
  policy remain unchanged.
- Known boundary: the exact pre-Android animation goal cannot yet be met safely.
  SD evidence shows Android's animator cannot submit its first frame until
  approximately 5.967 s, and this repository lacks Y2 LK/kernel display source
  for an early animator. v3 retains the immediate haptic and visible frame, but
  that frame may remain static until Android begins animation.
- The hash-pinned launcher is
  `../y2-rbox-toolchains/Launch Y2 Beta2 Boot V3 Guarded Flash.command` and
  requires `FLASH BOOT V3` before any physical write.

# 2026-08-13 - Beta V2 Boot Feedback v2 Physical Result

Status: immediate feedback passed; continuous boot presentation failed

- The guarded flash completed with `STEP:DONE`, `PROGRESS:100`, verified MBR,
  EBR1, and EBR2, and skipped the already-matching preloader.
- On the no-button cold boot, the first haptic and visible SPYCE frame appeared
  together. This removes V99's approximately four-second backlight-only period.
- The visible frame remained static for approximately four seconds before the
  Android animation started.
- After approximately 20 seconds the animation dimmed, glitched, and restarted;
  a later haptic coincided with another dim transition. Animation then ran for
  another approximately 5–10 seconds before reaching the Rockbox root UI.
- v2 therefore fails issue 01 overall. v3 must preserve immediate LK feedback
  while fixing continuous animation and the late Android-to-Rockbox handoff.
- SD boot ID `4ec32d9a-22ea-485d-914c-9d62d5d5a9a6` measures LK completion at
  1.524 s, Android init at 4.029 s, and Android's first animated frame at
  approximately 5.967 s. The early static interval cannot be observed or fixed
  by Android logging because LK still owns the display then.
- The same capture measures writable-storage readiness at 57.42 s, route
  dispatch at 60.07 s, the Rockbox shield at 63.25 s, and its frame-timeout
  relaunch at 68.31 s while the stock boot-animation surface is still active.
  This overlapping ownership explains the observed dim/glitch/restart.

# 2026-08-13 - Beta V2 Boot Feedback v2 Ready for Focused Physical Test

Status: 29/29 independent offline checks pass; no device write performed

- V99 SD evidence proves Android init begins at 4.036 seconds, so its first
  haptic could never meet the immediate-feedback requirement.
- Corrected the V98 reverse-engineering error: LK `0x07A2` configures keypad
  PMIC mode, `0x087C` renders normal logo slot 0, and `0x084E` enables the
  backlight. V99's black slot 0 caused the lit-black interval.
- Built focused v2 from the exact physically tested V99 package. It restores
  the exact decoded first Android SPYCE frame to logo slots 0 and 38, begins a
  bounded 60 ms MT6323 haptic immediately before LK enables the backlight, and
  removes V99's obsolete Android-init first haptic.
- The 70-byte LK replacement is in-place at `0x0836..0x087B`, uses no code
  cave, keeps LK size fixed, and preserves the accepted route patch at
  `0x1672..0x16A1` byte-for-byte.
- Preloader, system image, Android boot animation, boot/recovery kernels,
  charging/error logo slots, partition layout, and guarded-writer policy are
  unchanged.
- Candidate:
  `build-intermediates/beta2-01-boot-feedback-v2-focused-test.zip`
  (`362362274` bytes), SHA-256
  `1129D68507E8B3947455FEC03683511632A7DF6DE242E460581F6AB7510D44BF`.
- Dedicated guarded-writer support passes 9/9 offline safety checks and remains
  execution-disabled without explicit confirmation. The hash-pinned launcher
  is `../y2-rbox-toolchains/Launch Y2 Beta2 Boot V2 Guarded Flash.command`.
- Issue 01 remains open. Physical testing must verify coordinated feedback and
  measure any static first-frame interval during the LK-to-Android handoff.
# 2026-08-13 - Beta V2 Authoritative Checklist Established

Status: Beta V2 release blocked pending completion of every non-deferred gate

- `BETA_2_RELEASE_CHECKLIST.md` is now the authoritative work and release gate.
- Unresolved work is separated from the three explicitly deferred features.
- Beta V2 must not be shipped, published, tagged, or called complete while any
  release-blocking checkbox remains open.
- Development proceeds one checklist issue at a time using focused diagnosis,
  implementation, offline validation, and physical acceptance evidence.

# 2026-08-13 - V99 Built and Guarded; Awaiting Physical Flash

Status: complete offline candidate; Y2 not accessed; next action requires the
operator for the powered-off guarded flash

- Built V99 from the final source twice through the canonical legacy container.
  The rebuild is deterministic at the APK, system image, and full-package level.
- Corrected the V98 native/language mismatch, moved Volume Long-Press Track Skip
  into Playback Settings, and restored the main Android menu's real Bluetooth,
  FM Radio, and System Settings actions without the duplicate/mislabelled entry.
- Added the root clock broker, true zero-haptic cancellation, delayed explicit
  Bluetooth/FM launches, PictureFlow cache validation/atomic writes/visible-art
  preload, and targeted first-connect/disconnect USB recovery.
- Preserved V98 user configuration and theme selection while forcing only the
  corrected current-build resources to refresh.
- Rejected V98's LK backlight NOP experiment and restored accepted V88 LK bytes.
  V99 adds bounded route haptics at the earliest safe init/Android points, but
  truly immediate pre-kernel feedback and a perfect boot sequence still require
  physical evidence and may remain constrained by the bootloader.
- Full candidate: `build-intermediates/y2-v99-runtime-completion-innioasis-full.zip`
  (`362342141` bytes), SHA-256
  `259CFE66B178B90C405BF2408C4CEC92A90BDE8C6014E66E39139E27BE59EB81`.
- Exact changed scope from accepted V88: `boot.img`, `recovery.img`, `logo.bin`,
  and `system.img`; `lk.bin` is byte-identical to accepted V88.
- Offline gates pass: runtime/package `9/9`, guarded-writer binding `7/7`, and
  execution wrapper/launcher `7/7`. No physical execution started and no device
  was accessed.
- The exact guarded launcher is
  `../y2-rbox-toolchains/Launch Y2 V99 Guarded Flash.command`. It requires two
  confirmations, exact package/wrapper hashes, the known Y2 CID and geometry,
  extracted-payload rehash, PRELOADER-last order, no whole-user erase, and no
  protected auxiliary reset.
- Deferred scope remains exactly: Wi-Fi, public update-safe installer, and
  power-button hold/lock plus full-wheel unlock.

# 2026-08-13 - V98 Installed; Now Playing Navigation Passes

Status: V98 guarded flash passed; Rockbox route stable; boot presentation
remains rejected and is parked while higher-priority physical testing continues

- The guarded V98 flash completed with `STEP:DONE`, `PROGRESS:100`, and
  `Flash complete!`. Partition-table verification passed, protected auxiliary
  resets remained suppressed, and PRELOADER was skipped because boot1 already
  matched.
- No-button boot reached the stable Rockbox root UI. The initial black delay
  and a black/glitched animation restart remain, so active-register item 1 is
  not accepted and is parked for a later presentation repair.
- Playback started successfully from Files. From Now Playing, one short press
  of the Y2's single physical Back/Menu button returned directly to the
  Rockbox root UI; a long press returned deliberately to the prior Files album
  list. This physically passes item 11. There is no separate physical Back and
  Menu key on the Y2, so a second long-Menu context-menu path is not a distinct
  hardware acceptance requirement.
- One short power-button press put the display fully to sleep while music
  continued without interruption. This passes item 10's sleep/playback half;
  a short Centre press then woke directly back to Now Playing in just under
  one second without visible navigation or select-through. Item 10 passes
  functionally; faster wake remains optional polish for a later build.
- Short Volume Up and Volume Down both changed volume normally without
  skipping the track. This passes item 13's option-off/baseline behavior; the
  optional enabled long-press previous/next gesture remains to be tested.
- The `Volume Long-Press Track Skip` setting was not visible in the installed
  Settings menu, blocking item 13's enabled-path test. Move it into Playback
  Settings in the next build.
- FM Radio incorrectly opened Android Bluetooth Settings. The V98 SD marker
  contains no `FMRadio:` or `ExternalAppsManager:` record for this attempt,
  proving that the visible selection did not reach the dedicated FM JNI/Java
  bridge. The bridge also contains an unsafe broad-package fallback to
  `com.innioasis.y1`. Repair the menu dispatch/index path, remove that fallback,
  and fail explicitly unless a verified FM activity resolves. Item 16 fails
  V98.
- Bluetooth Settings produced a screen glitch and no usable settings screen.
  The SD marker proves Android resolved and started
  `com.android.settings.Settings$BluetoothSettingsActivity`; Rockbox paused,
  stopped, and then resumed about 3.3 seconds later. Item 7 therefore fails at
  external-activity ownership/handoff, not intent resolution, and needs a
  corrected handoff before pairing/A2DP can be tested.
- Wheel vibration intensity failed its true-off gate: the `0 ms` choice was
  accepted and returned to Settings, but scrolling the wheel immediately
  afterward still vibrated. The marker records the preview as index `0`, base
  `0 ms`, total `0 ms`, and contains no later Rockbox haptic request. The
  remaining buzz is therefore from a second/system input-feedback source, not
  Rockbox's instrumented vibrator call. Item 6 must suppress that source when
  off, cancel pending vibration, and persist the value before non-zero
  separation is retested.
- Remove the duplicate visible `Restart Rockbox` menu entry in the next build,
  retaining restart only in the intended root System page.
- The Time & Date page opened normally and allowed editing, but its baseline
  value was stale at `10:45:42` on `3 January 2022`. Item 5 remains under test:
  save, live advance, sleep, full-power-off, and both-route persistence are not
  yet qualified.
- Attempting to save `13 August 2026` at approximately `11:57` failed with
  `Time/date not saved, check debug log`. Rockbox returned to the editor and
  restored the stale default rather than retaining the input. The SD marker
  proves the native bridge and Java service received the exact request
  `20260813.115736`, then Android reported `SET_TIME` permission denied. Item 5
  fails at Android privilege/clock-write ownership; later persistence tests are
  blocked until this is repaired.
- During the database-initialization restart, the operator again described the
  V98 boot sequence as broken. Before building the next physical-test image,
  item 1 must explicitly address the delayed first visible frame, unreliable
  initial power-on response, black/glitched interruption, animation restart,
  and direct smooth handoff to the selected UI. Do not carry V98's boot path
  unchanged into the next test build.
- Final boot acceptance specified during V98 testing: the first power-on state
  must immediately produce one haptic confirmation and show the normal-brightness
  animation, eliminating the long apparently-dead delay. On a no-button boot,
  the animation may continue while Android/Rockbox starts; a second haptic must
  announce Rockbox readiness, followed directly by the Rockbox title page and
  root UI. On a held-volume boot, the same first haptic and immediate animation
  apply; the second haptic tells the operator to release Power and the held
  volume button, then the animation must hand directly to Stock (Volume Up) or
  Boot Settings (Volume Down). No static or dim logo, black interval, animation
  restart, or intermediate artifact is acceptable on any route.
- A later cold Volume-Up test confirms the failure is present on the Stock
  route as well: approximately ten seconds of an entirely lifeless black screen
  with no backlight, animation, or haptic while Power and Volume Up are held.
  Volume Up ultimately routes correctly to Stock's language-selection screen,
  and selecting a language reaches a stable Stock root UI, but the user cannot
  tell that power-on or button capture has occurred. The immediate first haptic
  and animation are functional requirements, not presentation polish.
- Cold Volume-Down testing confirmed the same defect across the final route,
  with approximately sixteen seconds of no visible or tactile sign of life
  while Power and Volume Down were held. Boot Settings ultimately appeared
  cleanly, so fixed Volume-Down routing passes. The operator confirms the
  apparently-dead startup interval occurs across all power-ups; route-dependent
  timing must not obscure the universal immediate-feedback requirement.
- The V98 Boot Settings UI appeared cleanly and contains only the title `Boot
  Settings`, subheading `Normal Boot`, two choices (`Rockbox` selected and `Y2
  Stock` unselected), and `Save & restart`. It does not expose Volume Up or
  Volume Down as editable mappings; those remain fixed route/safety behavior.
- Selecting `Y2 Stock` moved the selection indicator cleanly. One press of
  `Save & restart` then paused for approximately four seconds before the screen
  went black and reboot began. With no button held, the Y2 reached the Stock
  root UI, physically proving that the saved Normal Boot choice was written and
  consumed. Storage-changed popups appeared over Stock after the restart; item
  4 remains open. The foreground popup is `Media Scan`, with an instruction to
  press Menu so scanning can continue in the background. Behind it is `Storage
  has changed. Would you like to rescan?` with `Yes` and `No`. These are Stock
  media-management UI; suppression must remain Rockbox-route-specific and must
  not disable required Stock scanning.
- Theme qualification progressed on V98. All expected theme files were visible:
  `iClassic`, `iClassic-MOD`, `MacClassic`, `MacClassic-Dark`, `OneBitMono`,
  `PodOne`, and `SNAZZ3`. `MacClassic-Dark` applied without leaving the browser,
  remained active after Back navigation, survived a clean Rockbox restart, and
  survived a complete shutdown/cold no-button boot to the Rockbox root UI.
  After that cold boot, Files still contained the existing music folders and
  tracks. Item 9 therefore passes for theme installation, restart/cold-boot
  persistence, and preservation of existing music and configuration.
- V98 USB testing passed the first-connect and controlled-disable path on the
  Rockbox route. Connecting the powered-on Y2 opened the USB Storage screen on
  the first insertion. Enabling storage exposed both internal `NO NAME`
  (5.9 GB, File-CD Gadget) and external `SD_CARD` (127.9 GB) to macOS. After
  both volumes were safely unmounted while the cable remained connected,
  selecting `Turn off USB storage` showed the intentional black Rockbox
  `rebuilding storage...` screen for a few seconds, then returned cleanly to
  the Rockbox root UI.
- V98 fails the final Rockbox-route cable-unplug gate. After controlled USB
  disable had already returned to the Rockbox root, unplugging the cable raised
  the Android dialog `Unfortunately, Y1 has stopped`. Rockbox remained drawn
  and usable behind the dialog; pressing `OK` dismissed it and left the device
  at the Rockbox root. Item 3 therefore remains failed: diagnose and prevent
  the stock Y1 process crash during USB disconnect without destabilizing
  Rockbox or required media/storage services.
- The failure is sequence-specific. Reconnecting from the stable Rockbox root
  again opened USB Storage on the first insertion. Unplugging directly from
  that screen without enabling mass storage returned to the Rockbox root after
  about one second with no dialog. Diagnose the Y1 crash specifically after a
  prior enable, macOS unmount, Rockbox disable/rebuild, and cable disconnect.
- Stock-route USB fails its first-insertion gate on V98. With the stable Stock
  root visible after a cold Volume-Up boot, connecting USB caused charging but
  did not open the USB Storage screen or otherwise change the UI. Item 2 is
  therefore only passed for Rockbox, and item 3 remains open on Stock from the
  initial cable-detection/activity-launch stage. After unplugging, waiting five
  seconds, and reconnecting, the USB Storage screen appeared immediately on the
  second insertion. This is a Stock first-connect race/state-initialization
  defect, not missing USB mass-storage capability.
- On that second Stock insertion, enabling USB storage successfully exported
  both internal `NO NAME` (5.9 GB) and external `SD_CARD` (127.9 GB) to macOS.
  After both were safely unmounted, one press of `Turn off USB storage` disabled
  export and changed the button back to `Turn on USB storage`, while correctly
  remaining on Stock's USB Storage page. During this Stock session, audible
  selection beeps unexpectedly began occurring while scrolling and pressing
  buttons, and persisted throughout later Stock navigation until shutdown.
  Preserve this unwanted feedback regression for diagnosis alongside the
  haptic/input settings work.
- Unplugging after that Stock enable/unmount/disable sequence returned cleanly
  to the Stock root UI with no crash popup. The Stock USB lifecycle therefore
  passes after its second insertion; only first-insertion launch remains failed.
- PictureFlow video evidence (`IMG_3057.MOV`, 19.43 seconds) and photo evidence
  (`IMG_3056.JPG`) show one persistent corrupt carousel object for album
  `AVICII (01)`: a narrow column of random colored pixels with a rendered floor
  reflection. It moves left/center/right as a real slide and remains visible
  throughout the recording; it is not a temporary decode flash and does not
  transform into the following album's valid cover.
- The corrupt data is either `AVICII (01)`'s album-specific PFRAW or the shared
  missing/unreadable-art `emptyslide.pfraw`; a device cache readback is required
  to distinguish them. The bundled placeholder BMP is a healthy square grey
  `?`, and V98 packages it. PictureFlow still uses cache version `4`, while
  `read_pfraw()` trusts width, height, file length, and pixel reads without
  validation; `create_empty_slide()` also ignores the placeholder decoder
  result before saving. Either cache path can therefore admit malformed data.
- Before the next physical build, bump/invalidate the PictureFlow cache for
  the Y2 geometry, validate PFRAW header dimensions and exact file/payload
  length, reject short reads, check placeholder BMP decode success, regenerate
  invalid placeholders atomically, and render a clean in-memory fallback
  rather than uninitialized pixels. Existing music/artwork must remain intact.
- The video also confirms a separate runtime-cache defect: valid art can
  disappear during fast carousel movement, the placeholder is rendered, and
  the art returns after revisiting/settling on the album. PFRAW files are only
  the persistent disk cache; PictureFlow keeps a smaller buflib RAM cache.
  `surface()` explicitly returns `empty_slide_hid` for every nonresident slide
  while the `PRIORITY_BUFFERING` thread reloads it. At Y2's 480x360 geometry,
  scrolling can outrun this loader or evict visible-neighbor slides.
- Next-build PictureFlow work must pin the center and complete visible window,
  load the new center synchronously before committing the carousel step,
  prefetch in scroll direction, coalesce stale wake requests, and retain the
  last valid cover until its replacement is ready. The clean `?` placeholder
  should be reserved for confirmed missing/bad art, never an ordinary RAM miss.
- Item 18's launcher bookkeeping fix also passed physically: the guarded
  launcher exited cleanly after the successful flash.
- Items 12, 15, and 17 remain explicitly deferred.

Record: `00_project_docs/Y2_SESSION_HANDOFF_20260806_PROTECTED_READBACK.md`

# 2026-08-10 - V98 Focused Boot-Presentation Repair Passes Offline Gates

Status: focused V98 candidate, guarded writer, and execution wrapper are ready;
no V98 device access; Y2 remains fully off and disconnected

- Diagnosed the V97 visual failure to four owners: LK enabled the backlight
  while the normal logo slots were black; the Android route overlay appeared
  only after decoding began; it hid on Rockbox's first framebuffer update;
  and native Rockbox rendered an intermediate boot title.
- V98 suppresses both early LK backlight-enable calls, begins the Rockbox
  route before Android boot completion, decodes all 39 animation frames before
  showing the overlay, keeps that overlay through native startup, and removes
  it only after the root menu has actually drawn. Android Rockbox boot-title
  rendering is suppressed.
- The APK SHA-256 is
  `ADCE6DC18BFF0B288BE76012D6E5823111971A0D8DE8458C7C68D175DEE761C7`;
  the system image SHA-256 is
  `27248737C177634C132B02E8ED46045D9A3CABA9459687379C184316F6FF171E`.
- The deterministic full package is `362,338,595` bytes with SHA-256
  `32500A9CAA3F86FBB02B68388F8CD3A20186EF8CDD5D4A0B6ED4B50D5D1C7237`.
  Relative to accepted V88, only `lk.bin`, `boot.img`, `recovery.img`,
  `logo.bin`, and `system.img` differ. Both boot/recovery kernels remain exact.
- Focused source/package validation passed `9/9`; guarded-writer binding
  validation passed `9/9`; execution-wrapper validation passed `10/10`.
- The guarded plan remains the exact 12-entry, PRELOADER-last,
  exact-CID/geometry path with no whole-user erase and no protected auxiliary
  reset. The ordinary InnioasisUpdater remains forbidden.
- No real writer, updater, or physical device access occurred. The Y2 is fully
  off and disconnected. Physical execution requires the exact guarded V98
  launcher and explicit confirmation at each prompt.

Record: `00_project_docs/Y2_V98_BOOT_PRESENTATION_BUILD_AND_TEST.md`

# 2026-08-10 - V97 Guarded Flash Passed; No-Button Boot Visual Gate Failed

Status: V97 installed successfully; Rockbox root UI reached; boot presentation
rejected and physical sequence paused

- The exact V97 guarded writer completed with `STEP:DONE`, `PROGRESS:100`, and
  `Flash complete!`. All 12 planned entries completed in order; MBR/EBR
  readback passed and PRELOADER was skipped because boot1 already matched.
- No whole-USER erase or `PROTECT_F`, `PROTECT_S`, `SECCFG`, or `EXPDB`
  auxiliary reset occurred.
- The first no-button cold boot reached the Rockbox root UI and stopped there
  stably.
- The observed visual sequence was: lit black screen for several seconds;
  SPYCE spinning animation; animation dimmed; brief black screen; static SPYCE
  logo; Rockbox title screen; Rockbox root UI.
- This fails the required direct normal-brightness animation-to-UI handoff.
  V97 did not remove the initial lit-black interval, dimming, black transition,
  static-logo reappearance, or intermediate Rockbox title.
- Do not advance to the remaining V97 physical checklist as though this gate
  passed. Diagnose and build a focused presentation repair first, or obtain an
  explicit decision to continue gathering unrelated V97 evidence despite the
  known failure.

Record: `00_project_docs/Y2_V97_INTEGRATED_FIXES_BUILD_AND_TEST.md`

# 2026-08-07 - V97 Integrated Candidate and Guarded Path Pass Offline Gates

Status: items 12 (power lock/wheel unlock), 15 (Wi-Fi), and 17 (public
update-safe installer) deferred; V97 built for the remaining active work; no
V97 device action

- Built Android/Rockbox identity `97` / `1.0-v97` with candidate repairs for
  continuous route animation, first-connect Stock USB UI, direct Now Playing
  root navigation, optional volume long-press track skip, and FM component
  probing. Retained time/date, haptics, Bluetooth/A2DP, PictureFlow, themes,
  route suppression, and Boot Settings work for current-build qualification.
- Replaced the two normal MTK static-logo slots with black frames while
  preserving charging/error slots, and added a 39-frame 20-fps Android
  continuation overlay until Rockbox, Boot Settings, or Stock is visible.
  This is visually blank before animation, not yet proof that LCD backlight is
  physically disabled during that interval.
- Closed the animation-loader lifecycle race so a completed Stock handoff
  cannot accept or retain frames after the overlay service is destroyed.
- Binary validation passed `14/14`. APK SHA-256:
  `C3075ABC3DD1706CC507860E4DD8B75B0D47BC75A17108AA5ACB1452DCDC14A5`.
  System image SHA-256:
  `F9E374E029F9C226628152EC8F67AB1C25162D3FA2F328D72C7D32525BBF915E`.
- Deterministic package validation passed `13/13`. The package is
  `362,336,606` bytes with SHA-256
  `76519EF0042369589481B8A031AD45A843A54F6C0CBF7BAEC0A54755EDD6E50B`.
  Relative to accepted V88, only `logo.bin` and `system.img` differ.
- Bound V97 to the exact proven V88 single-process guarded writer. The binding
  passed `9/9`; the execution wrapper and launcher passed `10/10`. The
  launcher now uses `flash_status`, avoiding zsh's read-only `status` name.
- The writer remains 12-partition, PRELOADER-last, exact-device-identity
  guarded, with complete extracted-payload rehash, no whole-USER erase, and
  no `PROTECT_F`, `PROTECT_S`, `SECCFG`, or `EXPDB` auxiliary resets.
- Power lock/full-wheel unlock is deferred to future development; the known
  Android app event path does not deliver the power key.
- No updater or launcher was opened, no physical writer ran, and no Y2 was
  accessed during V97 work. Separate physical approval is still required.

Record: `00_project_docs/Y2_V97_INTEGRATED_FIXES_BUILD_AND_TEST.md`

# 2026-08-07 - V96 Physical Flash and Save-Readiness Gate Pass

Status: V96 installed by the guarded 12-partition writer; targeted save and
route tests pass; one first-connect USB anomaly and boot-visual defects remain

- Guarded flashing reached `STEP:DONE`, `PROGRESS:100`, and `Flash complete!`.
  The exact package was written in the required order with PRELOADER last; the
  preloader write was safely skipped because boot1 already matched.
- A no-button cold boot reached the root Rockbox UI. Volume Down reached Boot
  Settings. The V96 readiness gate exposed `Save & Restart` at approximately
  27.3 seconds uptime.
- Pressing Save submitted request `264656`, received the exact confirmed
  Rockbox acknowledgement about 1.7 seconds later, rebooted automatically, and
  returned to the saved no-button Rockbox route.
- Volume Up reached Stock. Its first post-flash setup required language
  selection, then reached the rooted Stock UI. A later no-button cold boot
  again reached Rockbox.
- The first powered-on Stock USB insertion configured `mass_storage,adb` and
  root ADB but did not open the USB-storage screen. After unplug/reconnect, the
  screen appeared; enabling storage mounted both the 5.9 GB internal FAT32
  volume and 127.9 GB SD card read/write on macOS. Both were safely ejected,
  storage-off remounted media, and unplug returned cleanly to Stock.
- Boot presentation is not accepted: remove the static logo before animation,
  the dim logo after animation, and the transient black/upper-menu artifact.
  The next build must animate at normal brightness directly into either UI.

Record: `00_project_docs/Y2_SESSION_HANDOFF_20260806_PROTECTED_READBACK.md`

# 2026-08-06 - V96 Execution Wrapper and Launcher Pass Offline Gate

Status: execution-capable tooling passes 10/10 offline checks; physical
execution never started; Y2 remains off and disconnected

- Added the V96 guarded execution wrapper with SHA-256
  `F79DF24647894627D17FB20432ACDE4EB7A4BB124CA1691F1734F0A48BD9D09F`.
- Added the launcher with SHA-256
  `06FDF62C5118443DA2FBBAC304B00DE2FC22BD19B3AE076388CE747468842677`.
- The wrapper pins the passed offline binding, V96 package, and exact member
  manifest. It requires the exact approval token, revalidates the full safe
  plan, then delegates only to the proven single-process writer.
- Missing/wrong tokens and a drifted plan rejected before delegation. The
  accepted-path test used a counter-only mock; the real writer was not called.
- The launcher pins wrapper/package hashes, checks for competing processes and
  pre-attached MediaTek USB, runs offline preflight first, warns about all 12
  overwritten partitions, and requires two confirmations.
- Ran the launcher through offline preflight with an automatic `N`; it stopped
  before execution and reported no device access.

Report: `build-intermediates/y2-v96-execution-wrapper/offline-preflight.json`

# 2026-08-06 - V96 Guarded Writer Binding Passes Offline Gate

Status: exact offline binding passes 10/10; execution disabled; no launcher,
updater, writer process, MediaTek USB device, or device action

- Reused the proven V88 Gate C single-process writer source by exact SHA-256
  `7AB27A426F8755090CE5AC2A024ECB2CD0198F855A52B54F95646C2550CB2486`.
- Bound it to V96 package SHA-256
  `15F818151760486F0FD80D551806334063BEF733370B28A74C39E472897CAD6B`
  and an exact 15-member manifest.
- Repeated signed-app offline preflight twice with identical output.
- Simulated the exact Y2 BROM/LEGACY/eMMC strategy, 12 writes with PRELOADER
  last, full extracted-image rehash, no whole-USER erase, and direct
  single-process MTK core.
- Verified the installed worker's original reset list remains exactly
  `PROTECT_F`, `PROTECT_S`, `SECCFG`, and `EXPDB`, then suppresses all four.
- Passed fail-closed tests for wrong package hash/path, unarmed strategy,
  changed order, wrong CID, reset-set drift, and extracted-payload tampering.
- The binding SHA-256 is
  `35CD3B93E016EA57AD8D5668A7B7DCCFEC84238F237EEC90C4FC6F3417494176`.
  It accepts only `--offline`; execution is disabled and no launcher exists.

Report: `build-intermediates/y2-v96-guarded-writer/offline-preflight.json`

# 2026-08-06 - V96 Full Package Reproduces and Passes Offline Gate

Status: complete offline package built twice identically; 12/12 package checks
pass; no updater, writer, connection, or device action

- Built `build-intermediates/y2-v96-save-readiness-innioasis-full.zip` twice
  in the locked legacy container with identical output.
- Package size: `362,343,223` bytes. SHA-256:
  `15F818151760486F0FD80D551806334063BEF733370B28A74C39E472897CAD6B`.
- Verified 15 unique CRC-valid members and the exact complete 12-partition
  stock selection.
- Verified only `system.img` differs from the physically accepted V88 base;
  every non-system firmware image and the scatter remain exact.
- Verified the packaged system image equals the already-passed V96 image and
  the manifest pins the V96 APK, broker, system, and every firmware-image hash.
- Package metadata explicitly marks it offline-only, forbids the ordinary
  InnioasisUpdater, and requires the guarded single-process writer plus
  separate approval.
- The Y2 remains off and unplugged with V95 installed and the microSD inside.

Record: `00_project_docs/Y2_V96_SAVE_READINESS_SOURCE_AND_TEST.md`

# 2026-08-06 - V96 APK and System Image Pass Binary Gate

Status: locked offline build completed; 10/10 focused source/binary checks
pass; no full firmware package and no device action

- Built the V96 APK at exact Android identity `org.rockbox`, version code
  `96`, version name `1.0-v96`, retaining native `480x360` geometry.
- APK SHA-256:
  `1864BC54F679E2E85381BF7D027D1BA22DF854690A6A4518ABEC310626DB9FFB`
  (`9,929,293` bytes).
- Built the V96 sparse system image with SHA-256
  `64988D9A18713D06E639DF6A68674F0827CBD82E4B242E9455A6BD87C82D5FF4`
  (`522,156,388` bytes).
- Verified the system-extracted APK, `libmisc.so`, `librockbox.so`, and V96
  broker byte-for-byte against their build inputs.
- Verified the compiled readiness strings, exact manifest identity, file
  modes, SELinux labels, all five `e2fsck` passes, valid Android sparse form,
  and absence of incompatible FILL chunks.
- Re-ran the gate inside the locked legacy container and on macOS; both pass
  10/10. The broker remains exactly
  `AB757062D1C79F00A3E5B8ABA33CE09ED954971E508BDD9A24D62C46CA736A17`.
- The Y2 remains off and unplugged with V95 installed and the microSD inside.
  No full firmware package, updater, device connection, or physical write was
  made.

Record: `00_project_docs/Y2_V96_SAVE_READINESS_SOURCE_AND_TEST.md`

# 2026-08-06 - V96 Save-Readiness Source Repair Passes Focused Gate

Status: V95 delay diagnosed; minimal V96 source implemented; 9/9 focused
offline checks pass; no binary built and no device action occurred

- Proved the V95 app entered its provider insertion at roughly `134.5 s`
  uptime and returned only at `243.8 s`, leaving `Saving...` disabled for
  approximately 109 seconds before response polling could start.
- Proved request `134508` then reached root receive, exact map verification,
  matching acknowledgement, and the root `reboot` command. The writer and
  reboot contract are not the failed component.
- Added a V96 current-boot readiness property published only after the real
  provider query succeeds and exact property readback matches.
- Boot Settings now displays disabled `Finishing startup...` until the
  readiness boot ID matches, without restoring the old `sys.boot_completed`
  launch gate.
- Normalizing the readiness-only broker delta produces the accepted V87
  broker exactly; Rockbox and Stock write/readback/ack/reboot behavior passes.
- Focused validation passes 9/9. Broker SHA-256:
  `AB757062D1C79F00A3E5B8ABA33CE09ED954971E508BDD9A24D62C46CA736A17`.
- The Y2 remains off and unplugged with the microSD installed. V95 remains on
  the device. No APK, system image, firmware ZIP, or physical write was made.

Record: `00_project_docs/Y2_V96_SAVE_READINESS_SOURCE_AND_TEST.md`

# 2026-08-06 - V95 Protected-Range Readback Closed Gate 0 Without Writing

Status: complete read-only evidence proves live protected data is intact; the
older recovery write is canceled; controlled V95 boot passed; Y2 is off with
microSD installed

- The original Gate B recovery failed closed on the stock-era Android-head
  sentinel, before any protected-range read or write.
- Added and fully negative-tested a V95-aware Android sentinel: 16 immutable
  ext4 identity fields must match V95 and the exact live 64-KiB head must remain
  unchanged. The three-range allowlist and single write call stayed unchanged.
- The second recovery attempt passed device identity and all sentinels, then
  failed closed because live `PROTECT_F` was neither the backup nor zero. It
  performed no write.
- Built a separate read-only diagnostic with zero write, erase, format, or
  reset calls and preserved all three live ranges privately under
  `local-inputs/device-recovery/20260806-145410-protected-range-diagnostic/`.
- Proved `PROTECT_F` and `PROTECT_S` retain exact filesystem identities and the
  same file/block counts and pre-existing check profile as the pinned backup.
  Their deltas are only 4,679 and 352 bytes respectively.
- Proved `EXPDB` differs from the backup in only two adjacent 4-KiB blocks.
- Confirmed MBR, EBR1, EBR2, SECCFG, the pre-protected boundary, and V95
  Android identity all pass.
- Closed Gate 0 without a restore: overwriting the current coherent live data
  with the older backup would be destructive. Gate 1 remains open because the
  unguarded updater still scheduled unsafe cleanup and must never be reused.
- Performed one controlled no-button V95 boot after Gate 0. Rockbox reached a
  clean, stable root UI; build 95, the healthy 20-second milestone, and exact
  480x360 geometry were confirmed in the returned marker.
- Copied the root marker and snapshot byte-for-byte into
  `local-inputs/device-recovery/20260806-v95-post-protected-readback-baseline-boot/`,
  verified hashes `7F4AFD...DDB8` and `7C4E7B...8395`, safely ejected the card,
  and reinstalled it in the powered-off Y2.

Handoff:
`00_project_docs/Y2_SESSION_HANDOFF_20260806_PROTECTED_READBACK.md`

# 2026-08-05 - Mac Gate B Passed; Gate C Safe Preflight Started

Status: exact protected ranges restored and fully read back; complete stock
regression passed; no Gate C device write started

- Restored only `PROTECT_F`, `PROTECT_S`, and `EXPDB` from their private
  pre-flash backups, 30 MiB total, with exact full-range readback hashes.
- Confirmed MBR, EBR1, EBR2, SECCFG, the Android head, and boundary sentinels
  were unchanged by recovery.
- Cold-booted official stock and physically passed the language/root UI,
  controls, microSD, playback, USB read, sleep/wake, power-off, and reboot
  checks.
- Re-verified the immutable V88 profile and packages offline: canonical
  Windows ZIP `40636D...E4DE`; Mac ROM `C315B4...558E`.
- Retired the old guarded UI launcher from all future physical use because its
  fresh writer child did not inherit the guard. Gate C preparation is limited
  to a direct, fail-closed, single-process path before any further device
  write.
- Added and repeatedly verified that direct Gate C path. It pins the immutable
  V88 ROM, signed writer code and device profile, rehashes extracted images
  before connection, permits exactly 12 partition targets, keeps PRELOADER
  last, and validates then suppresses the exact four auxiliary resets.
- Gate C offline report:
  `build-intermediates/y2-v88-gate-c/offline-preflight.json`.
- Initial both-volume connections failed to handshake; Volume Up alone reached
  the exact Y2 through normal Preloader, and the original BROM-only guard
  stopped before any erase or write. Its private log is preserved.
- Strengthened the guard to accept BROM or normal Preloader only with exact
  hardware code, LEGACY loader, eMMC type, USER/BOOT geometry, and CID.
  Repeated offline output, both-mode simulations, and wrong-CID rejection pass.

Gate record: `00_project_docs/Y2_MAC_STOCK_RECOVERY_GATE_20260804.md`

# 2026-08-05 - Gate B Stock Write Completed; Child Guard Bypassed

Status: first boot blocked; stock images completed, but the spawned child ran
the four runtime resets and three backed-up ranges require restoration

- The locked official-stock run completed all 12 images, sample verification,
  MBR/EBR verification, and final PRELOADER write.
- The physical run exposed that the qualified launcher's monkey patches applied
  only in the UI process; the spawned hardware child ran the original
  `PROTECT_F`, `PROTECT_S`, `SECCFG`, and `EXPDB` cleanup.
- Kept the Y2 from booting and captured a complete calibrated post-flash
  readback before first boot.
- Proved `PROTECT_F`, `PROTECT_S`, and `EXPDB` are now all zero; `SECCFG` is
  byte-identical to the pre-flash capture.
- Preserved the complete stock-flash log and post-flash readback privately.
- Created a standalone recovery with an exact three-range allowlist, one direct
  write call, no format/erase or updater worker, resumable zero/exact-state
  checks, BROM/MT6582/LEGACY/eMMC/CID pinning, sentinels, and full readback
  verification.
- Reproduced its offline result twice: three writes, 30 MiB total, zero
  formats, zero erases, zero other partitions, and no device access.
- Removed disposable Python caches created inside the app resources, restored
  strict signed-bundle verification, and added `-B` to Read Test.

Handoff:
`00_project_docs/Y2_MAC_GATE_B_GUARD_BYPASS_RECOVERY_HANDOFF_20260805_1035.md`

# 2026-08-05 - Mac Gate B Offline Preflight Passed

Status: qualified stock launcher produces exactly 12 approved writes and zero
auxiliary resets; physical restore remains unstarted and requires explicit
approval

- Added a separate fail-closed launcher around the installed, signed
  InnioasisUpdater 1.1.7 without modifying the application.
- Pinned the exact stock package and scatter, all completed Gate A evidence,
  the `0xB80000` calibration, MT6582 LEGACY/BROM/eMMC profile, every calibrated
  USER start, exact 12-entry order, and PRELOADER last in EMMC_BOOT_1.
- Suppressed only the exact four known protected/runtime reset operations and
  required their original set to match before returning an empty reset list.
- Passed negative tests for wrong package, unarmed worker, old address mapping,
  changed order, and changed MTK profile.
- Repeated the complete offline preflight twice; normalized reports were
  byte-identical, and neither run accessed a device.
- Physical Gate B has not started. Its official-stock restore remains a
  separate destructive action requiring explicit informed approval.

Report: `build-intermediates/y2-stock-recovery/gate-b-preflight/preflight.md`

Handoff: `00_project_docs/Y2_MAC_GATE_B_PREFLIGHT_PASS_HANDOFF_20260805_0942.md`

# 2026-08-05 - Mac Gate B Offline Preflight Blocked Protected Resets

Status: physical stock restore blocked before device connection; installed
updater adds four unapproved runtime resets outside its correct visible plan

- Reverified the locked official stock source, Windows output, Mac ROM,
  independent member hashes, CRCs, partition fit, and provenance.
- Loaded the installed InnioasisUpdater 1.1.7 worker and derived its final
  macOS LEGACY plan without a device.
- The visible plan is exactly the expected 12 entries, retains every payload,
  disables whole-user formatting, and places PRELOADER last in EMMC_BOOT_1.
- Found a hidden pre-write runtime-cleanup path caused by `safe_full_flash`.
  It schedules `PROTECT_F`, `PROTECT_S`, `SECCFG`, and `EXPDB` for formatting
  or fallback zero-fill before the 12 package writes.
- The calibrated readback proves both protected partitions contain nonzero
  device-unique data: 15,963 bytes in `PROTECT_F` and 11,305 bytes in
  `PROTECT_S`.
- Repeated the offline preflight unchanged and reproduced the exact blocker.
- Both attempts accessed no device and exited with
  `blocked-protected-runtime-reset`.

Report: `build-intermediates/y2-stock-recovery/gate-b-preflight/preflight.md`

Handoff: `00_project_docs/Y2_MAC_GATE_B_BLOCKER_HANDOFF_20260805_0931.md`

# 2026-08-05 - Mac Physical Readback Gate A Passed

Status: calibrated Mac readback and repeated BROM detection passed; first
official-stock Mac restore remains unstarted and requires explicit approval

- Completed the corrected InnioasisUpdater 1.1.7 read-only flow on the Y2.
- Derived physical EMMC_USER bias `0xB80000` live from unique `MBR`, `EBR1`,
  `SEC_RO`, and `EBR2` anchors.
- Confirmed the updater's existing `linear_start_addr - 0x880000` mapping is
  exactly equivalent and required zero partition adjustment.
- Completed all nine configured dumps and 15 calibrated covered-partition
  records with no write, flash, erase, format, or unlock operation.
- Independently verified every manifest hash, both known boot hashes, and eight
  exact V88 payload anchors.
- Preserved the private completed session under
  `local-inputs/device-recovery/20260805-085000-mac-calibrated-readback/`.
- Marked Physical Gate A passed. Gates B and C remain pending.

Handoff: `00_project_docs/Y2_MAC_GATE_A_HANDOFF_20260805_0857.md`

# 2026-08-04 - Mac Stock Recovery Made Gate 0

Status: locked official-stock Mac recovery package passes offline verification;
physical readback and repeated stock rollback still required

- Added immutable `y2-stock-3-1-7-recovery` profile from the untouched official
  `3.1.7-20260601` stock package.
- Reconfirmed every required stock member against its hash manifest and two
  independent extracts.
- Generated the unchanged Windows recovery ZIP and deterministic Mac
  `rom_y2.zip` from the same official source.
- Reconciled the installed updater plan as nine firmware payloads plus `MBR`,
  `EBR1`, and `EBR2`, for 12 downloads with preloader last.
- Added an offline verifier and a physical readback/rollback checklist.
- Blocked V93 and later physical testing until stock restore is proved twice on
  this Mac, with a V88 reinstall between restores.

See: `00_project_docs/Y2_MAC_STOCK_RECOVERY_GATE_20260804.md`

# 2026-08-04 - Mac-Hosted Cross-Platform Pipeline Established

Status: V88 and V93 immutable profiles verify on the Mac; packaging is unified;
no device write or release publication performed

- Consolidated the exact V93 parent and Rockbox revisions into the Mac-local
  `development/mac-cross-platform` branch.
- Preserved stock recovery, V88/V90-V93 inputs, Git bundles, test evidence, and
  a restorable pinned legacy Android build container locally.
- Completed a Mac-hosted V93 source build and its 21/21 offline validation.
- Added immutable profiles that separately identify untouched stock firmware,
  the qualified V88 integration base, Rockbox source, and SPYCE integration.
- Added one Mac shell entry point that copies the canonical firmware ZIP
  unchanged for Windows and derives `rom_y2.zip` from that same ZIP for Mac.
- Installed a weekly report-only upstream check. It cannot download firmware,
  change profiles, build, or flash.
- Kept V88 as the only physically accepted release firmware and V93 as an
  offline-only candidate pending hardware testing.

See: `00_project_docs/mac_support/Y2_CROSS_PLATFORM_DEVELOPMENT_ROADMAP_20260804.md`

# 2026-08-01 - V93 Runtime Fixes Built Locally

Status: local-only V93 physical-test candidate built; 21/21 focused offline
checks pass; no device write, push, or release upload performed

- Preserved V92R1 physical evidence showing working seeking and Bluetooth
  pairing, but failed time saving, Bluetooth audio routing, and haptic setting
  propagation.
- Repaired the time setter's JNI lifetime/thread handling and added stage logs
  from native entry through Android permission, request, and readback.
- Added Android A2DP state detection, media-route restoration, active
  `AudioTrack` refresh, and before/after route diagnostics.
- Repaired haptic preview JNI usage, explicitly propagated the selected index,
  and separated setting-preview markers from normal wheel markers.
- Retained V92's seek, Centre/Menu, PictureFlow, boot, USB, theme, and Stock
  behavior.
- Built the complete 12-partition Innioasis package from the accepted V88
  base. Only `system.img` differs.
- Final package SHA-256:
  `8AB054B19B9D2C3B9E4EE0E8A6C291EC7BA6DBF307C2E60B46B34EB2C3F810AF`.

Next: flash and run the focused V93 physical gate, then return the microSD
marker before any push or beta release.

See: `00_project_docs/Y2_V93_RUNTIME_FIXES_BUILD_AND_TEST.md`

# 2026-07-31 - V92 BROM Timeout Isolated; V92R1 Retry Prepared

Status: first V92 attempt wrote nothing because USB/BROM detection timed out;
rebuilt package and fresh-extraction V92R1 retry prepared locally

- Confirmed SP Flash Tool loaded the scatter and all 12 ROM entries before
  failing at `SearchUSBPortPool` with `S_TIMEOUT(1042)`.
- Confirmed no format or download operation began.
- Verified all 15 extracted members against the V92 ZIP byte-for-byte with
  zero mismatches.
- Confirmed V91 and V92 use identical transport-critical files and differ only
  in the intended V92 `system.img`.
- Rebuilt V92 from source and reran the focused validator: 21/21 checks passed.
- The rebuilt ZIP reproduced at 417,691,031 bytes and SHA-256
  `D9012A58A2E687F33C62DE36110CDEDC116F1A350AB98E6B3A64A4A97653A1C8`.
- Prepared the byte-identical local test package
  `y2-v92r1-runtime-repair-innioasis-full.zip`; its new filename forces a
  fresh extraction directory and removes stale extraction as a retry variable.
- V92R1 remains local and untested. No device write, push, or release upload
  was performed.

Handoff:
`00_project_docs/Y2_V92_RUNTIME_REPAIR_BUILD_AND_TEST.md`

# 2026-07-31 - V91 Native Packaging Failure Found; V92 Built

Status: V91 physically rejected for all requested runtime controls; local-only
V92 built and byte-for-byte reproduced; 21/21 offline checks passed; physical
gate required

- Found that V91 placed its repaired `librockbox.so` in the APK but left the
  old V88 `/system/lib/librockbox.so` in the firmware image.
- Confirmed Android 4.4 loads the separate system copy and that the V91/V92
  APK native core did not match the native core in the preliminary system
  image.
- Rebuilt the V92 system-image path to install and read back the exact APK
  `librockbox.so`, with mode 0644 and the system-file SELinux label.
- Retained the one-shot Android time/date save, complete held-seek event
  sequence, resolved Bluetooth launcher, and immediate haptic preview.
- Mapped centre press in Now Playing to play/pause instead of the Rockbox root
  menu; the dedicated Menu key now owns the WPS menu action.
- Added Wireless Settings and main Settings as final Bluetooth fallbacks.
- Expanded haptic test durations so off and non-zero choices are physically
  distinguishable and logged.
- Rebuilt and reproduced the V92 APK; SHA-256
  `D9E43F64244F6A945B340939C02B6B397114F7585C394BC9B6EC2BDBC5DEA8F4`.
- Rebuilt and reproduced the no-FILL V92 `system.img`; SHA-256
  `EDFE4DF645FB814596DC23B8C975BB39A7747BCC8275026EF4C02DE33EFACC45`.
- Built and reproduced the complete 12-partition updater package, 417,691,031
  bytes; SHA-256
  `D9012A58A2E687F33C62DE36110CDEDC116F1A350AB98E6B3A64A4A97653A1C8`.
- Focused validation passed 21/21 checks, including exact APK/system native
  core equality, filesystem checks, no sparse FILL chunks, exact package
  membership, and a system-only delta from V88.
- V92 is local only. No repository push, release upload, or device write was
  performed.

Handoff:
`00_project_docs/Y2_V92_RUNTIME_REPAIR_BUILD_AND_TEST.md`

# 2026-07-30 - V90 Evidence Preserved; V91 Runtime Repairs Built

Status: V90 rejected for four runtime features; SD evidence preserved and
ejected; local-only V91 built and reproduced; physical gate required

- Copied eight V90 marker/snapshot files (564,894 bytes) into
  `evidence/v90-physical-four-feature-failures-20260730`; all copied-file
  SHA-256 hashes matched.
- Ejected the SD media and confirmed it was offline before starting V91 work.
- Found held key markers for Previous/Next but no time, Bluetooth, or haptic
  handler markers.
- Reworked Previous/Next into a complete press/repeat/release sequence so
  Rockbox can distinguish short skip from held seek.
- Reworked time/date to save exactly once after leaving the complete editor,
  through the existing service instance, rather than when leaving each field.
- Retained the resolved Bluetooth launcher and added a V91 native-core marker
  to prove the new native bridge is the code actually running.
- Corrected the haptic default choice, made durations deterministic, added
  immediate setting preview, and added exact duration diagnostics.
- Bumped APK version code to 91 to force native-library refresh.
- Built and byte-for-byte reproduced the V91 APK:
  SHA-256
  `7A57607D2D7A8AF21EE31A2A3F2D7F17270593334A806523879CC5582EF18712`.
- Built the no-FILL V91 `system.img`; SHA-256
  `A3E40B19C45E656DB82D07E2EF5E8B753DF710513C06B18B89AE7FA44EF014DF`.
- Built and byte-for-byte reproduced the complete 12-partition Innioasis
  updater package, 417,690,659 bytes; SHA-256
  `9638B76FC8F6796E9856C76CD295D1FEF4B25424B1CBAE647C9E175ED591511B`.
- Focused offline validation passed 17/17 checks. The package differs from the
  physically accepted V88 base only at `system.img`.
- V91 is local only and requires the complete physical gate before any push or
  beta release.

Handoff:
`00_project_docs/Y2_V91_RUNTIME_FIXES_BUILD_AND_TEST.md`

# 2026-07-30 - V90 Local Feature Candidate Built and Reproduced

Status: local-only V90 full package built; 20/20 offline checks passed;
physical flash and feature gate required

- Kept the physically accepted V88 package as the exact firmware base and
  changed only `system.img`.
- Added Android `SET_TIME`/`AlarmManager` time and date saving with truthful
  UI status and microSD diagnostics.
- Added held Previous/Next seeking and stop-on-release while retaining normal
  short track changes.
- Added the Y2-specific PictureFlow centre-hold route to
  `PictureFlow Main Menu` without changing short centre selection.
- Replaced the silent Bluetooth Settings shell command with a JNI/Java
  resolved-intent launcher, vendor component fallbacks, failure UI, and
  detailed SD-card markers.
- Expanded the physical gate to cover complete `.rockbox` theme installation
  over USB Storage, theme loading, and restart persistence.
- The first expanded validation run caught that the inherited packaging
  wrapper had compiled but not packaged the new PictureFlow plugin. The wrapper
  now injects only the freshly built plugin into the APK's nested resource ZIP.
- The corrected APK, `system.img`, and complete updater ZIP reproduced
  byte-for-byte across two full build cycles.
- Final complete package:
  `build-intermediates/y2-v90-time-seek-controls-innioasis-full.zip`,
  366,777,802 bytes, SHA-256
  `E83FAA7A18FDBB94E35141F7C8EF46E05E43B63832773001C16CAE6E1A78BA28`.
- APK SHA-256:
  `18AE2F0A4806F27A2D02F5BF4B50D5C5BFAAE253D44E5681A8CBF02368F83AA6`.
- `system.img` SHA-256:
  `72D311321E04F8E06F623FBC7405D926749C6BB431A5204838924AC3250931E1`.
- V90 remains local and must not be pushed or released until the complete
  physical checklist passes.

Handoff:
`00_project_docs/Y2_V90_TIME_DATE_AND_SEEK_CONTROLS_TEST.md`

# 2026-07-29 - V88 Saved-Route Readback Physically Passed

Status: V88 defect-specific physical gate passed; full release regression and
rollback gates remain

- Copied seven V88 route sessions, the V88 root marker/snapshot, and current
  route pointers from `D: (SD_CARD)` into the ignored local evidence store.
  SHA-256 comparison covered 457 source files and 54,128,766 bytes with zero
  mismatches.
- The first post-flash no-button boot correctly used the built-in Rockbox
  default. After that, all recorded mapped routes used
  `route_map_source=saved-settings`.
- Stock request `31296` was received, derived Volume-Up Rockbox, exactly
  reread and verified, acknowledged `ok`, and rebooted. The automatic restart
  and a second no-button boot both dispatched Stock from saved settings.
- The saved-Stock map also routed Volume Up to Rockbox and kept Volume Down
  mapped to Boot Settings.
- Rockbox request `29938` was received, derived Volume-Up Stock, exactly
  reread and verified, acknowledged `ok`, and rebooted. The automatic
  no-button boot dispatched Rockbox from saved settings.
- All seven V88 `08-route-dispatch.txt` files record `Status: ok` and
  `dispatch=success`.
- The V88 application marker contains both `BootSettings:saved` events, zero
  uncaught exceptions, zero rapid Rockbox failures, zero relaunch blocks, and
  no save timeout/failure.
- Both Rockbox snapshots reached `RockboxService:healthy-20s` with internal
  and removable storage readable and writable.
- One first-post-flash route-shield readiness timeout took its designed
  bounded retry and then completed a successful Rockbox dispatch and healthy
  snapshot. Settings provider polling was transiently not ready during
  startup, then reached `provider-query-ok` before both successful saves.
- This closes the V87/V88 saved-map readback defect. Remaining release work is
  the unchanged-choice save, the final opposite Volume-Up case, fixed
  fastboot, full playback/power/USB/SD/theme regressions, official-stock
  rollback, and release/licensing preparation.

Evidence:
`Progress logs/v88-physical-route-readback-pass/evidence-summary.md`

# 2026-07-29 - V87 Save Passed; V88 Route Readback Repair Built

Status: V87 physically rejected for saved-map readback; V88 built,
byte-for-byte reproduced, and passed 24/24 offline checks; physical route
matrix required

- Copied and SHA-256-verified the returned V87 microSD evidence before source
  work: 245 files, 30,324,961 bytes, zero copy mismatches.
- Safely ejected `D: (SD_CARD)`. Windows confirmed that it was no longer
  mounted before the V88 repair and build began.
- V87 request `33249` physically passed the complete save path for Stock:
  received, derived Volume-Up Rockbox, verified the written map, acknowledged
  `ok`, synced, and rebooted.
- The immediate next boot still selected Rockbox and recorded
  `route_map_source=built-in-defaults`.
- Found the exact split repair: V87 removed the vendor-shell-incompatible
  `printf` command from the save broker, but the independent route,
  route-guard, and USB-guard `read_kv()` functions embedded in boot and
  recovery still used it.
- Because V86 already physically recorded `printf: not found`, the early
  reader emitted no `version=1` value and deliberately selected the default
  Rockbox map.
- V88 replaces that one command with the physically proven `echo` path in all
  three early readers. The map format, root-only save, default Rockbox route,
  opposite Volume-Up route, fixed Volume-Down settings route, and fixed
  both-volume fastboot route remain unchanged.
- V88 deliberately reuses the exact V87 echo-only save broker that physically
  passed.
- Built the complete 12-partition package:
  `build-intermediates/y2-v88-route-readback-repair-innioasis-full.zip`,
  366,781,486 bytes, SHA-256
  `40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE`.
- Only `boot.img`, `recovery.img`, and `system.img` differ from V87. Both
  packaged ramdisks contain the exact echo-only V88 scripts and retain the
  unchanged V87 kernels.
- The dedicated gate passed 24/24 twice. The exact repaired reader executed
  against a saved Stock map and returned all four values correctly.
- The package rebuilt byte-for-byte with the identical SHA-256.

Build and physical-test handoff:
`00_project_docs/Y2_V88_ROUTE_READBACK_REPAIR_BUILD_AND_TEST.md`

# 2026-07-29 - V85 Simple Boot Choice Built and Reproduced

Status: code complete; byte-for-byte reproduced; 16/16 offline checks passed;
physical flash and route matrix required

- Safely ejected `D: (SD_CARD)` before source inspection or edits, as
  requested. Windows confirmed that the volume was no longer mounted.
- The newest on-card debug files were therefore not copied. Diagnosis used
  the SHA-256-preserved V83 capture, V84 source, reported compatibility
  message, and preserved flash logs already on the PC.
- Rejected V84's exact firmware compatibility preflight as an overcorrection.
  It prevented the user from making the only required choice.
- Boot Settings now offers one preference: normal boot starts Rockbox or Y2
  Stock. Volume Up automatically starts the other player; Volume Down remains
  Boot Settings; both volume buttons retain fixed fastboot.
- Removed all three-way permutation editing, broker-build matching, status
  endpoint, compatibility screen, and "nothing changed" behavior.
- Saving an unchanged choice submits the same protocol-3 request and requires
  the same root write, exact reread, matching acknowledgement, and reboot.
- The root helper derives and writes a mode-0600 map atomically and remains
  bound to the current Linux boot ID and app/root caller separation.
- Built the complete InnioasisUpdater package:
  `build-intermediates/y2-v85-simple-boot-choice-innioasis-full.zip`,
  366,780,973 bytes, SHA-256
  `7BFF85B0085D270BF6A03E25E2756D50082FF2AFAA018FA5717E2D3572DF13E5`.
- The package uses the official all-12-partition scatter and changes only
  `system.img` from the validated V84R1 full base.
- APK SHA-256:
  `5730E260688DF46847999AA08B90A64FA90295C8C785E52C8F007277B874DE03`.
- Sparse `system.img` SHA-256:
  `898CA5BB8C1529C23F58E0556C87245320430122892BF19612EB7C6739CA5339`.
- APK, system image, and updater ZIP rebuilt byte-for-byte identically. The
  dedicated gate passed 16/16 twice.
- Do not call V85 released until the physical flash, both normal/Volume-Up
  mappings, unchanged-choice save, fixed routes, regressions, and official
  stock rollback pass.

Build and test handoff:
`00_project_docs/Y2_V85_SIMPLE_BOOT_CHOICE_BUILD_AND_TEST.md`

# 2026-07-28 - V84 Selective Package Formatted Device; V84R1 Full Package Built

Status: selective V84 package rejected for InnioasisUpdater; device requires
official-stock recovery; V84R1 packaging revision reproduced and passed 12/12
offline checks

- Preserved and hash-verified all 12 SP Flash Tool logs from the successful
  23:13 stock session, failed 23:17 V84 session, and failed 23:20 retry in
  `evidence/v84-targeted-format-download-failure-20260728/`.
- The installed InnioasisUpdater 1.1.2 Windows backend is hardcoded to
  `flash_tool.exe -c format-download`, despite the selective V84 package
  requiring Download Only.
- SP Flash Tool created `DLPlugFmtAll`, erased
  `0x0 + 0x1d2880000` (7.29 GiB, the complete eMMC), wrote the three V84
  images, then returned error 6104.
- The retry enumerated as raw BROM `0E8D:0003` and failed with 5054 because
  the selective package omitted the official preloader/EMI source.
- The immediately preceding official-stock full session selected the official
  preloader and complete restore image set and ended with
  `Download Succeeded`. This is the verified first recovery path.
- Built `build-intermediates/y2-v84r1-innioasis-updater-full.zip`,
  366,783,952 bytes, SHA-256
  `5E503D03E4615F14AE4EE307DBED14172A2240379CBD1AD89418F35DFE78A263`.
- V84R1 changes packaging only. It contains the reproduced V84 firmware
  images plus the complete official restore set; preloader, MBR/EBRs, secro,
  cache, and userdata are exact official-stock bytes.
- The ZIP rebuilt byte-for-byte identically, passed 12/12 dedicated checks,
  and passed the generic Y2 package validator.
- Keep the device disconnected. After explicit approval, recover official
  stock first and confirm a normal boot before deciding whether to test V84R1.

Recovery and build handoff:
`00_project_docs/Y2_V84R1_FLASH_FAILURE_RECOVERY_AND_BUILD.md`

# 2026-07-28 - V83 Mixed Install Proven; V84 Coherent Broker Built

Status: V83 rejected; V84 byte-for-byte reproduced; 23/23 dedicated offline
checks plus generic validation passed; physical gate required

- Preserved the complete returned SD capture in
  `evidence/v83-physical-mixed-partition-save-timeout-20260728/`:
  1,274 files, 223,881,449 bytes, zero SHA-256 copy mismatches.
- The V83 app submitted request `36678` and timed out 15 seconds later.
- The live root guard in the same boot identified itself as
  `y2-v81-continuous-handoff`, polled the obsolete private mailbox, received
  empty fields, and rejected them as invalid permutations.
- This proves a mixed flash: V83 `system.img`/APK with a stale V81 `boot.img`.
  V83's new provider broker was never running, so the physical session did not
  test that transport.
- V84 places only a stable helper launcher in boot/recovery. The changing root
  broker now resides in `system.img` beside the Rockbox app, so future broker
  and app updates are partition-coherent.
- The provider, app and broker require an exact protocol, build ID, and current
  Linux boot ID. Boot Settings disables Save on a mismatch and reports an
  incomplete firmware update instead of waiting 15 seconds.
- Built the recommended three-partition update:
  `build-intermediates/y2-v84-required-three-partition-update.zip`,
  366,451,605 bytes,
  SHA-256
  `224AED552B88AFEE7ACE9D426D5F08FF8EEABB2E633138192A01878F6AFC9B81`.
- Its scatter selects exactly `BOOTIMG`, `RECOVERY`, and `ANDROID`, gives each
  image a unique V84-required filename, and disables every unrelated
  partition.
- The full comparison artifact is
  `build-intermediates/y2-v84-coherent-boot-settings.zip`,
  366,784,468 bytes,
  SHA-256
  `DFE8A8E4D1D765C85383C8AC0B381681260FECCC75F92992775571AA39778BDB`.
- The APK, `system.img`, full ZIP, and targeted update ZIP each rebuilt to the
  identical SHA-256. V84 passed 23/23 dedicated checks plus the generic
  firmware validator on the second build.

Build and test handoff:
`00_project_docs/Y2_V84_COHERENT_BOOT_SETTINGS_BUILD_AND_TEST.md`

# 2026-07-28 - V83 Boot Settings IPC Built

Status: byte-for-byte reproduced; 18/18 dedicated offline checks passed;
physical release gate next

- Rechecked the mounted V82 SD capture against its preserved inventory:
  1,149 files, 188,537,074 bytes, zero SHA-256 mismatches.
- Confirmed the existing finding: V82's `run-as` bridge staged empty fields
  and could not acknowledge or reboot for a real non-empty app request.
- Replaced the private-file bridge with a single-purpose, caller-UID-gated
  Rockbox `ContentProvider` in an isolated process.
- The provider accepts requests only from Rockbox and broker operations only
  from root/system/shell, validates the six-permutation contract, and consumes
  only a matching response.
- Built `build-intermediates/y2-v83-boot-settings-ipc.zip`:
  366,782,130 bytes,
  SHA-256
  `C704816312BDC4D156B493D3ED4E319DC225D7CED2934408D28880EF8CEEB63F`.
- Dedicated validation passed 18/18 plus the generic Y2 package validator.
- The APK, Rockbox resource ZIP, `system.img`, and complete firmware ZIP each
  rebuilt to identical SHA-256 values.
- Only boot, recovery, and system differ from V82; boot/recovery are
  guard-only changes and all unrelated partitions remain byte-identical.
- The V83 physical gate, full regression, and official-stock rollback remain
  mandatory before public release.

Build and test handoff:
`00_project_docs/Y2_V83_BOOT_SETTINGS_IPC_BUILD_AND_TEST.md`

# 2026-07-26 - V82 Physical Save Failure Preserved

Status: release stopped; SD evidence hash-verified; work continues with a new
settings transport

- The complete V82 diagnostic SD namespace and eight root marker files were
  copied to
  `evidence/v82-physical-settings-save-failure-20260726/`.
- Copy verification covered 1,149 files and 188,537,074 bytes with zero
  SHA-256 mismatches. The SD was then safely ejected.
- V82 produced 409 broker receives and 409 invalid-permutation rejects, but
  zero non-empty guard request IDs, verifications, acknowledgements, or
  reboots.
- The app marker proves a non-empty request was submitted and timed out. The
  session broker was alive; the `run-as` private-mailbox transport staged no
  readable fields.
- Boot Settings remains required so users can remap the no-button, Volume Up,
  and Volume Down destinations.
- V82 is rejected. The next build must keep the validated root-owned route map
  while using a verified narrow Android framework IPC transport.

Restart handoff:
`00_project_docs/Y2_V82_PHYSICAL_FAILURE_AND_V83_PLAN.md`

# 2026-07-26 - Pre-Release Repository Hygiene

Status: Git clean; recoverable bundles verified; license and physical gate
prepared

- The parent and Rockbox submodule have zero staged, unstaged, untracked, or
  stashed changes.
- Complete parent and Rockbox Git bundles were created outside the working
  repository and verified as complete histories.
- The parent project's original code and documentation are now explicitly
  GPL-2.0-or-later. Rockbox retains its upstream license set.
- Personal workstation paths were removed from the tracked publication
  snapshot.
- The operator-ready V82 hardware procedure is
  `00_project_docs/V82_PHYSICAL_RELEASE_GATE_CHECKLIST.md`.
- Public publication remains blocked on the physical V82 pass, one official
  stock rollback, a reachable Rockbox fork, and a clean curated public history.

# 2026-07-26 - V81 Near-Release Pass; V82 Settings Commit Built

Status: V82 reproduced; 13/13 offline validation pass; physical save/reboot gate next

V81 reached the closest result yet to the release specification. The returned
microSD was copied before analysis:

```text
evidence/v81-physical-near-release-settings-save-timeout-20260726/
captured files=945
captured bytes=133,451,127
SHA-256 copy mismatches=0
```

The exact Apple SD Card Reader parent was then safely ejected. A foreground
release scorecard recorded V81 at 9.2/10 with one blocker.

The remaining failure is isolated. The app submitted request `37548` for:

```text
no_button=stock
volume_up=rockbox
volume_down=settings
```

The V81 session-long broker was alive and saw the private request every second,
but it parsed an empty request ID and empty mapping. It then failed to replace
the request with a matching rejection, so the app timed out after 15 seconds.
The root cause is direct access from the `init_shell` broker to an app-owned
private `0600` file.

V82 uses the system's existing Android `run-as` bridge for only the request
read and atomic response write under the debuggable `org.rockbox` package UID.
It does not make files world-writable, relax SELinux, or modify the app.

Artifact:

```text
build-intermediates/y2-v82-settings-commit.zip
size=366,779,768 bytes
SHA-256=BDA35D7C730F6228717626848ACA79E01CA5DDAB8F03F22F29544B77756C0073
```

Only `boot.img` and `recovery.img` differ from V81. Inside both ramdisks, only
the route guard differs. Every other partition and the complete V81 system/APK
remain byte-identical. Two complete builds produced the same ZIP SHA-256.
Dedicated validation passed 13/13 plus the generic
firmware validator.

The complete workspace was hash-verified and moved from the OneDrive path to
the authoritative local workspace:

```text
<local-workspace>\Y2 RockBox
```

Build intermediates, private evidence and local review files are consolidated
inside that one workspace and ignored by Git. The old OneDrive folder contains
zero project files; its empty directory shell remains held by the running
session and can be removed after restart.

Build and physical-test handoff:
`00_project_docs/Y2_V82_SETTINGS_COMMIT_BUILD_AND_TEST.md`

# 2026-07-25 - V81 Continuous Handoff Built and Reproduced

Status: 24/24 offline validation pass; physical test is next

V81 is built from the exact physically tested V80 ZIP. Its final artifact is:

```text
12_build_outputs/y2-v81-continuous-handoff/y2-v81-continuous-handoff.zip
size=366,778,569 bytes
SHA-256=3569C71678F772272FFB7E6036F298C80C53DAA447673A7A300322C292473C8E
```

The package rebuilt to the identical SHA-256. The workspace copy was also
hash-verified against the staged artifact.

V81 continuously repeats three exact 39-frame SPYCE cycles per animation part,
with no static/dim section. Boot Settings now launches on package/activity
readiness, while Rockbox retains the real boot-complete plus writable-storage
gate. The root save broker is route-independent and session-long; it logs
receipt, validates the complete permutation, atomically writes and rereads it,
acknowledges the app, preserves the visible success delay and reboots.

Only `boot.img`, `recovery.img` and `system.img` differ from V80. `lk.bin`,
`logo.bin`, haptic/key timing and every other firmware partition are unchanged.

Build and physical-test handoff:
`00_project_docs/Y2_V81_CONTINUOUS_HANDOFF_BUILD_AND_TEST.md`

# 2026-07-25 - V80 Physical Test Complete; V81 Root Cause Proven

Status: no-button path passed; V81 approved and starting

The complete V80 SD evidence was copied and SHA-256 verified: 323 files,
91,216,327 bytes, zero mismatches. The no-button path passed and the SPYCE
animation looks correct.

The Settings save failure is proven. Request `124428` was submitted at uptime
124.431 seconds and the app correctly timed out 15 seconds later. The root route
guard had failed to read the effective route, remained outside its request loop
for 240 seconds, and exited with an empty route. The settings broker must be
route-independent and session-long in V81.

Boot Settings itself rendered in 359 ms. The large blank interval belongs to the
handoff before its launch: V80 plays the 39-frame GIF once, holds a separate
static final frame, and delays the effective Settings dispatch until the global
boot-complete gate. V81 will continuously loop the full GIF, remove dim/static
pausing, target at least three loops, and launch Boot Settings on its narrower
package/activity readiness boundary while retaining Rockbox's proven
boot-complete plus writable-storage gate.

Full evidence and scoped plan:
`00_project_docs/Y2_V80_PHYSICAL_FINDINGS_AND_V81_PLAN_20260725.md`

# 2026-07-25 - V80 Release Gate Built and Reproduced

Status: 20/20 offline validation pass; physical release gate is next

The returned V79 SD evidence was copied and SHA-256 verified before the exact
USB reader was safely ejected. The foreground scorecard recorded release
readiness at 7.8/10. V79's remaining failures were both isolated:

- first-post-flash HOME dispatch occurred before `sys.boot_completed=1` and
  writable primary storage;
- Boot Settings submitted a valid request, but the root guard's
  `grep | head | cut` route parser returned an empty route and exited, leaving
  `Save & Exit` waiting for an acknowledgement that could never arrive.

V80 replaces critical route/config pipelines with a shell-built-in parser,
writes the effective route atomically, keeps the Stock component gate early,
and delays HOME dispatch until true boot completion. Rockbox also requires
writable primary storage. The root settings broker now writes, rereads and
verifies the complete route map before acknowledging, pausing two seconds for
the visible `Saved - restarting...` state, and rebooting.

V80 also expands OneBitMono's menu viewport from `420 x 247` to
`480 x 268`. The supplied 39-frame SPYCE GIF is converted to a stored
480 x 360 Android boot animation and to RGB565 MediaTek logo slots 0 and 38.
Logo slots 1 through 37, all charging/error assets, `lk.bin`, button latch
timing and the stock haptic remain byte-for-byte unchanged.

Artifact:
`12_build_outputs/y2-v80-release-gate/y2-v80-release-gate.zip`

SHA-256:
`C16F8D89FFDB915E5DEAE1B00CC66F653B3E81029EE3303AEDAF2F67378D1C72`

The complete package rebuilt to the same SHA-256 and passed all 20 offline
gates again after that rebuild.

# 2026-07-25 - V79 Boot Settings UI Pass; Save/Reboot Handoff Failed

Status: captured for V80 while V79 testing continues

Volume Down reached Boot Settings after a longer-than-desired black interval.
All three dropdowns now contain Rockbox, Y2 Stock and Boot Settings, and their
selections can be changed. `Save & Exit` only greyed itself: there was no
confirmation, exit or restart, so persistence was not proven.

V80 must shorten and instrument the pre-settings delay, atomically save and
reread the complete unique mapping through the root broker, show
`Saved — restarting...`, and perform an orderly automatic reboot. A failed
save must re-enable the button and show a concrete error.

# 2026-07-25 - V80 Theme and Boot Branding Requirements Captured

Status: notes only while V79 physical testing continues

OneBitMono loads and persists on V79 but appears inset instead of using the
full 480 x 360 Y2 panel. V80 must correct the theme's viewports/assets without
stretching its pixel artwork.

The supplied SPYCE file is a real 540 x 540 GIF89a animation: 39 frames at
50 ms each, 1.95 seconds per loop. V80 will convert it into the native LK/static
logo and Android boot-animation formats, replacing all visible INNIOASIS
stages. The existing stock haptic remains unchanged and will explicitly mean
that the boot route has been latched and held buttons may be released.

Full requirements:
`00_project_docs/Y2_V80_THEME_AND_BOOT_BRANDING_NOTES_20260725.md`

# 2026-07-25 - V79 First-Post-Flash Starting Loop Isolated

Status: physical V79 testing continues; first-post-flash readiness fault is
captured for V80

The first no-button boot after flashing never launched Rockbox. The route
receiver appeared only at uptime 28.60 seconds, root started the HOME router
while storage and `sys.boot_completed` were still unavailable, and
`am start -W` blocked for 28.344 seconds while Android ran first-post-flash
`PRE_BOOT_COMPLETED` work. The owned route shield then correctly waited for
boot completion, but the captured boot never published it. Every foreground
sample through uptime 104 seconds remained the router HOME.

The second no-button boot was normal: both storage volumes and
`sys.boot_completed=1` were ready by uptime 19.40 seconds, Rockbox was already
resumed in the first route-outcome sample, and V79 used one framebuffer. The
visible four-second shield was normal Rockbox startup rather than the failed
first-boot condition.

V80 must keep the exclusive Stock/HOME gate early but defer router dispatch
until real boot completion plus writable primary storage. It also needs a
bounded post-completion recovery and a fix for the root guard's effective-route
handoff timeout.

Full finding:
`00_project_docs/Y2_V79_FIRST_BOOT_STARTING_LOOP_FINDING_20260725.md`

# 2026-07-24 - V78 Physical HOME/USB Pass; V79 Release Polish Built

Status: V79 passed 22/22 focused offline checks, generic validation and byte-identical
APK/system/firmware rebuilds; physical V79 release gate is next

The V78 SD capture was copied and verified before eject: 433 files, 93,896,605 bytes,
zero SHA-256 mismatches. All configured boot targets worked, Rockbox theme state
persisted, and USB storage returned to Rockbox without Stock foreground.

The logs exposed four hidden issues: Android rendered the Boot Settings Spinner list
at zero height, app-side `su` execution prevented route-map saving, both root helpers
raced a present-but-empty effective-route file, and later Rockbox boots attached two
framebuffers. A Stock playback receiver also started a hidden Stock process during
wake and later crashed against the intentionally disabled Stock Main activity.

V79 uses explicit dropdowns, validates a complete unique route permutation, allows
unchanged saves, delegates persistence/reboot to the root settings guard, waits for a
valid route value, attaches one framebuffer, and route-gates the Stock playback
receiver.

Artifact: `12_build_outputs/y2-v79-release-polish/y2-v79-release-polish.zip`

Size: 365,499,036 bytes

SHA-256:
`B49EB6181183241162E973BC2EDC36B3D21AE78529D87D8A5DB4B6BE2147406C`

# 2026-07-24 - V77 HOME Handoff Root Cause Closed; V78 Hard Gate Built

Status: V78 passed 22/22 focused offline checks, generic validation, all nine route
transition simulations and two byte-identical full builds; physical test is next

V77 logs prove the root bootstrap could return `Status: ok` while the actual Activity
was Stock MainActivity. Volume Down correctly resolved to Boot Settings, but Stock
remained foreground for the complete three-minute capture. The Rockbox bootstrap was
not an Android HOME candidate, so Stock Splash remained the real HOME.

V78 makes the Rockbox bootstrap a persistent preferred system HOME router. Non-Stock
routes disable and force-stop both Stock Splash/Main activities before dispatch.
Dispatch now requires the exact returned Activity, and every physical route registers
an active root watchdog that repairs any later Stock foreground violation. Stock route
restores its components through the same router.

Artifact: `12_build_outputs/y2-v78-hard-home-gate/y2-v78-hard-home-gate.zip`

Size: 365,496,008 bytes

SHA-256:
`55E87D33369FD19C8CDA356B2274D9354D1CA317035BC97F554445BADA81DD98`

Logo, LK, boot animation, haptics, kernels, playback libraries, OneBitMono and the root
USB broker are unchanged.

# 2026-07-24 - Partial Test Identified as V75; V77 Release-Day Gate Built

Status: V77 passed 17/17 focused offline checks, generic validation, root-USB
diagnostic export and exact package reproducibility; physical test is next

The supplied SD card contained no V76 directory or marker. The complete V75 evidence
set—200 files, 47,964,250 bytes plus eight root markers—was copied and verified with
zero SHA-256 mismatches before the exact reader accepted a no-veto eject.

V75's later sessions confirm all three intended mappings, but also reconfirm the known
ownership bugs. Stock Splash/Main were foreground before no-button Rockbox, Stock
reclaimed Boot Settings 3.65 seconds after it launched, and the Rockbox app UID was
denied SystemUI's non-exported USB Activity. No Rockbox crash or ANR occurred.

V76's root-owned behavior had therefore never been physically tested. V77 freezes that
behavior, advances every app/root/debug identity to V77 and adds SD export of the root
USB-broker log so the next result cannot be confused or under-instrumented.

Artifact: `12_build_outputs/y2-v77-release-day-gate/y2-v77-release-day-gate.zip`

Size: 365,493,669 bytes

SHA-256:
`891985DFBF52F9018B14FB98C1DBD7EF6BD3C298FC6892336713850F014067F2`

Logo, LK, boot animation, kernels, haptics, playback libraries and OneBitMono are
unchanged.

# 2026-07-22 - V75 Physical Root Cause Closed; V76 Root Route Built

Status: V76 passed 17/17 focused offline checks, generic firmware validation and an
exact reproducibility build; physical boot/USB validation is next

The final V75 capture showed no Rockbox crash. Android rejected the early app broadcast
until boot completion, letting Stock HOME win the screen. Stock also reclaimed Boot
Settings at boot completion. The Rockbox app UID could not open SystemUI's non-exported
USB Activity, and the resulting false handoff state left Stock foreground on unplug.

V76 moves both contested operations to the proven root `init_shell` infrastructure.
Init explicitly starts a black Rockbox bootstrap Activity with authenticated physical
and effective routes, while the shield waits through vendor boot completion before
showing Rockbox or Boot Settings. A root USB broker is now present in normal, factory
and recovery paths and reads the effective Rockbox route. Cross-boot USB/settings state
is cleared at route-session start.

The package is `12_build_outputs/y2-v76-root-route/y2-v76-root-route.zip`, 365,493,538
bytes, SHA-256
`0709F663BB6911D88D894EEA9B432B393DEAB1791CE559EDE39B1C4222C08AD1`.
Logo, LK, boot animation, haptic path, kernels, playback libraries and OneBitMono are
unchanged. Boot-logo work remains deferred until this physical gate passes.

# 2026-07-22 - V74 USB Root Cause Closed; V75 Reproducible Candidate Built

Status: V75 passed 15/15 focused offline checks plus generic firmware validation and
reproduced exactly

The captured V74 logs separate two USB behaviors. Turn off USB storage legitimately
remounted storage and restarted native Rockbox in about two seconds. Cable unplug hit
a four-shot legacy relaunch and a stale cross-process USB-return latch, causing the
flashes and 10–12 second black timeout. V75 makes the route process complete its own
return, signals readiness from an existing activity, suppresses redundant USB
relaunches, and replaces the unexplained black shield with a branded restore handoff.

V75 also fixes the physical/effective boot-route split: the early button property is
immutable evidence, while the mapped destination is broadcast separately. No-button
dispatch now begins at post-fs-data and Boot Settings receives authenticated shield
ownership. This directly targets visible Stock on Rockbox boot and the failed Volume
Down Boot Settings route.

The final package is `12_build_outputs/y2-v75-route-handoff/y2-v75-route-handoff.zip`,
365,492,240 bytes, SHA-256
`C5386532B8E7A0FC20E5CB1EC347985D5FF5193643511E3A27C262D46FEA26BD`.
Logo, boot animation, haptic, playback native libraries and OneBitMono are unchanged.
The boot visual formats have been decoded and documented for a later branding-only
build after this stability gate passes physically.

# 2026-07-19 - V66 Presentation Regression; V67 Paced Recovery Built

Status: V66 retained core function but failed clean presentation; V67 passed 21/21
offline validation and reproduced three times

V66 physically retained sleep/wake, the three-second power menu, playback volume, USB
activity, and both Windows volumes. It failed because stock root UI and media/storage
dialogs displaced Rockbox after boot. USB return also showed black transitions,
Rockbox-title flashes, and top-row artifacts before Rockbox recovered.

The V66 delta contained an unpaced sixteen-second foreground/service probe loop. It also
sent `CANCEL_SCAN` and immediately stopped `DatabaseRefreshService`, even though the
service dismisses its dialog from coroutine completion. The separate storage-change
prompt is created by `BootCompletedReceiver`, so service-only handling was incomplete.

V67 restores one-second pacing, sends cooldown-limited scan cancellation without
immediately destroying the service cleanup path, and sends one cooldown-limited Back
event only to an exact focused stock window before restoring Rockbox. The behavior is
Rockbox-route-only, real-boot-completion-gated, and screen-awake-gated.

V67 is exact V66 except `recovery.img`; inside recovery only the three established
diagnostic scripts change. LK, boot, system, userdata, Rockbox APK/native payload,
theme/config behavior, USB launcher, power behavior, and recovery kernel/init remain
exact V66.

Theme persistence is not deferred: V41 implemented user-config ownership and V62
physically passed cold-boot theme persistence. The V67 physical gate now combines
SNAZZ3 selection, USB return, full power-off, and cold-boot persistence.

Artifact:
`12_build_outputs/y2-v67-paced-overlay-recovery.zip`

SHA-256:
`4D53BA76B2AB3A2FD4899BFA79A859624A766330A9C84575B58426C7456E6484`

Build and test:
`00_project_docs/Y2_V67_PACED_OVERLAY_RECOVERY_BUILD_AND_TEST.md`.

# 2026-07-19 - V65 Full Physical Pass; V66 Route Quiescence Built

Status: V65 passed both unplug paths; 49/49 evidence files verified; V66 passed 20/20
and reproduced exactly across three builds

V65 passed normal stock boot, cold Volume Down Rockbox boot, playback, both audible
volume directions, normal sleep/wake, the three-second power menu, dual-volume USB
export, safe eject/disable, physical unplug after the full storage cycle, and
unplug-before-enable. Neither unplug path visibly exposed stock root UI, and Rockbox
remained responsive.

The stock media-scan and storage-change popups remained. The evidence attributes the
foreground dialog to the preserved Innioasis `DatabaseRefreshService`, first after
real boot completion and again during USB storage remount. A stock Toast also appeared
during remount. These are separate from Android's required media provider, MountService,
SystemUI, and USB stack.

Preserved 49 files and 46,522,765 bytes with 49/49 matching source/copy hashes and byte
counts under:

```text
Progress logs/v65-physical-full-pass-stock-popups-menu-artifacts/
```

Windows safely ejected `D:` and confirmed it absent before V66 work.

V66 adds bounded Rockbox-route quiescence after real `sys.boot_completed=1`. It checks
for the exact stock database service, sends that service's own `CANCEL_SCAN` action,
stops only that service, and reasserts the existing Rockbox task if a stock overlay
takes focus. It does not force-stop/disable the package, signal the stock process,
patch the stock APK, stop Android platform media services, clear data, mutate HOME, or
forge boot completion.

Built `y2-v66-route-quiescence.zip`, size 363,894,565 bytes, SHA-256
`7569277666541C141C24515917FD7AD9FBBA86E9BBE3C5C1AD72F9810B51A7A7`.
V66 is exact V65 except `recovery.img`; inside recovery only three diagnostic scripts
change. LK, boot, system, userdata, V65's Android unplug response, all Rockbox native
libraries, stock APK, recovery kernel/init/environment, and USB launcher remain exact.

Validation passed 20/20. Three complete package builds were byte-identical.

The operator's brief upper-menu artifact is recorded as separate display/framebuffer
residue and is not mixed into V66. Centre-button wake latency remains the V67 gate.

Build and test:
`00_project_docs/Y2_V66_ROUTE_QUIESCENCE_BUILD_AND_TEST.md`.

# 2026-07-18 - V64 Final Debrief; V65 Built and Reproduced

Status: V64 core and USB workflow passed but clean physical unplug failed; 161/161
files verified; V65 passed 20/20 and reproduced exactly

V64 passed no-button stock boot, Volume Down Rockbox routing, playback, both volume
directions, normal sleep/wake, the three-second power menu, persistent USB storage,
safe storage disable, and Rockbox return. Physical cable unplug still exposed stock
`MainActivity` for about one second.

The V64 USB-session latch worked. It latched the configured cable, armed at USB
activity close, retained the session while the cable remained attached, and armed a
fresh window at physical disconnect. The failure was ordering: stock
`BaseReceiver.toHome()` started `MainActivity` from the `BATTERY_CHANGED` transition at
`00:13:15.420`; the shell guard did not complete its `am start` until `00:13:16.714`.

Preserved 161 files and 46,211,274 bytes with 161/161 matching source/copy hashes and
byte counts under:

```text
Progress logs/v64-physical-usb-disconnect-failure/
```

Windows safely ejected `D:` and confirmed it absent before V65 work.

V65 keeps the V64 shell fallback and adds a bounded in-process response to Rockbox's
existing `BatteryMonitor`. A powered-to-unplugged transition schedules route-checked,
screen-awake Rockbox task reasserts at 0, 50, 150, and 350 ms. It never kills,
force-stops, disables, clears, or modifies the stock package.

Built `y2-v65-android-unplug-reassert.zip`, size 363,893,689 bytes, SHA-256
`BE5AE3678FDE195ED6BD7396DF68F85F6A586AC1A7928DAB266BE7FC8E54D42C`.
Only `system.img` and `recovery.img` differ from V64. The system changes only the
Rockbox APK Java/Dex payload; all 42 native libraries remain exact. Recovery changes
only three diagnostic script identities.

Validation passed 20/20. A complete second package build reproduced the exact ZIP size
and hash.

The Y2 remains powered off on V64. V65 is not flashed. Tomorrow starts with official
stock and a complete stock baseline, then V65.

Handoff:
`00_project_docs/Y2_SESSION_HANDOFF_20260718_END_OF_DAY_V65_READY.md`.

# 2026-07-18 - V63 Debrief Preserved; V64 Reproduced

Status: V63 core playback/volume/USB passed; disconnect stock flash remains; 56/56
evidence files verified; V64 passed 20/20 across three identical builds

V63 passed no-button stock boot, Volume Down Rockbox routing, playback, both audible
volume directions, normal sleep/wake, the three-second power menu, and usable USB
storage. Centre wake remained conditional and visibly delayed by about three seconds.

Stock HOME was still briefly visible after a normal physical cable disconnect and
after unplug-before-enable, so V63 did not pass its clean-return gate. The V63 fast
window was tied to USB activity close; in the normal test Rockbox returned and the
cable remained connected long enough for that window to expire before unplug.

MacClassic was expected. First Rockbox startup found no `config.cfg` and no OneBit
resources, then generated the V26 MacClassic default. The custom scatter does not
download FAT directly. The destructive controlled stock baseline plus complete custom
package cannot serve as the public update flow; public updates must preserve user
storage and Android app state.

The stock media-scan and storage-change dialogs remain normal current behavior from
the preserved stock launcher/database process, but are not accepted final behavior.
Route-aware quiescence remains assigned to V65.

Preserved 56 source files with 56/56 matching SHA-256 comparisons under:

```text
Progress logs/v63-physical-playback-volume-pass-usb-disconnect-stock-flash/
```

Windows safely dismounted `D:` before V64 work.

V64 latches a Rockbox-route USB session while the cable is connected/configured,
retains V63's activity-close guard, and starts a fresh bounded eight-second guard when
the cable physically disconnects. It then returns to the existing one-second idle
cadence. Early diagnostics now run for 1200 seconds.

Built `y2-v64-usb-session-latch.zip`, size 363,892,757 bytes, SHA-256
`9AFB5AED2C61DA2871B8C5622BC6CA00509326189844D2BAB241195CD12F0443`.
V64 is exact V63 except `recovery.img`; only three recovery scripts change, and the
recovery kernel, init/environment, USB launcher, LK, boot, system, userdata, and
Rockbox payload remain exact V63.

Three complete builds were byte-identical. Validation passed 20/20, including shell
syntax, exact delta, USB-session latch, disconnect re-arm, twenty-minute diagnostics,
partition fit, official reference, generic Y2 shape, and SP Flash configuration.

Evidence and handoff:

```text
Progress logs/v63-physical-playback-volume-pass-usb-disconnect-stock-flash/evidence-summary.md
Progress logs/v64-offline-validation/v64-structural-validation.md
Progress logs/v64-offline-validation/v64-reproducibility.csv
00_project_docs/Y2_SESSION_HANDOFF_20260718_V64_USB_SESSION_LATCH.md
```

# 2026-07-18 - V62 Theme Workflow Passed; V63 Reproduced

Status: V62 passed external theme installation/persistence; 108/108 evidence files
verified; V63 passed 21/21 across three identical builds

V62 passed USB export, complete OneBit_OLED transfer to internal `.rockbox`, theme
selection, and persistence across a cold Volume Down boot. Sleep/wake and the
three-second power menu remained working.

The supplied photo was preserved with the SD evidence. OneBit intentionally defines
the large `Home`, graphical battery, and 420x210 menu on the native 480x360 screen. Its
tiny overlapping `Rockbox` and numerical percentage are not defined by the SBS and
remain a separate Rockbox skin/framebuffer-clear issue.

OneBit has no root-menu volume overlay. Its Now Playing skin exposes a three-second
volume indicator. V62 captured no volume-key events, so V63 will verify both audible
directions during playback.

The post-USB sequence is exact. Rockbox returned after the USB activity closed, stock
later focused and displayed `MainActivity`, and Rockbox returned about 0.760 seconds
after stock gained focus. The V62 steady guard's one-second sleep allowed the stock
frame to render.

V63 arms an eight-second rapid foreground guard whenever an observed Rockbox-route USB
activity disappears. It then returns to the existing one-second idle cadence. It
retains stock-process preservation, boot completion, sleep policy, USB activity
preservation, LK, boot, system, native Rockbox, recovery kernel/init/environment, and
the USB launcher.

Built `y2-v63-usb-return-hardening.zip`, size 363,892,565 bytes, SHA-256
`58185E7D80330130E684713151DFC51AF6339F03ABA4E8E50EA7195D09F20359`.
Three complete builds were identical. Validation passed 21/21, including shell syntax,
exact delta, partition fit, official reference, generic Y2 shape, and SP Flash config.

Evidence and handoff:

```text
Progress logs/v62-physical-theme-pass-stock-overlay/evidence-summary.md
Progress logs/v63-offline-validation/v63-structural-validation.md
Progress logs/v63-offline-validation/v63-reproducibility.csv
00_project_docs/Y2_SESSION_HANDOFF_20260718_V63_USB_RETURN_HARDENING.md
```

# 2026-07-18 - V61 USB Pass; V62 Theme Gate Reproduced

Status: V61 passed persistent USB activity, dual-volume export, remount, and Rockbox
return; 53/53 evidence files preserved; V62 passed 18/18 across three identical builds

V61 passed its no-key stock route and Volume Down Rockbox route. Rockbox normal
sleep/wake and the three-second power menu remained working. Centre wake also worked,
but the operator still saw about three seconds of latency. The controlled log interval
was 2.199 seconds from raw `KEY_ENTER` down to Android screen-on.

The V61 guard correctly preserved focused
`com.android.systemui/.usb.UsbStorageActivity` while USB remained configured. Windows
exposed both storage volumes as `D:` and `G:`, storage remounted after UMS was disabled,
and Rockbox returned.

After physical USB disconnect, stock `BaseReceiver.toHome()` explicitly launched stock
`MainActivity`. Stock was visible for about 1.2 seconds before Rockbox resumed. This is
accepted for the V62 theme gate and assigned to V63 return hardening.

The upper-right marks seen during startup are not intended Rockbox battery/menu
information. The active configuration sets `statusbar: off` and `sbs: -`; the marks
are recorded as transient surface-composition residue.

Preserved 53 files and 44,326,437 bytes from the removable `D:` / `SD_CARD` with 53/53
matching source/copy SHA-256 comparisons. The card was dismounted and `D:` became
inaccessible.

Built `y2-v62-usb-theme-roundtrip.zip`, size 363,892,061 bytes, SHA-256
`B71FD137477BDA7384F68D19700FF027BF379B79FBB26D3ADE31EC397393EBAE`.
V62 is exact V61 except `recovery.img`; within recovery only the route, guard, and early
diagnostic scripts change identity/debug namespace. There is no behavior change.

Three complete V62 builds were identical. Validation passed 18/18, including exact
V61 base/delta, identity-only script transformation, retained USB exemption and boot
bridge, shell parsing, partition fit, generic Y2 shape, official reference, and SP
Flash configuration.

Prepared the separate external test theme
`y2-v62-test-theme-OneBit_OLED_360p.zip`, SHA-256
`17EC3004C22D7BAAD97655295C1371D664BB4F7644C13578AB4557E2845ABEA8`.
It contains an untouched 16-file complete `.rockbox` tree and is not included in the
firmware.

Evidence and handoff:

```text
Progress logs/v61-physical-usb-pass-centre-wake-delay/evidence-summary.md
Progress logs/v62-offline-validation/v62-structural-validation.md
Progress logs/v62-offline-validation/v62-reproducibility.csv
00_project_docs/Y2_SESSION_HANDOFF_20260718_V62_USB_THEME_ROUNDTRIP.md
```

# 2026-07-18 - V60 USB Conflict Identified; V61 Reproduced

Status: V60 stock/Rockbox/power passed; centre wake works with excessive delay; USB
activity displacement identified exactly; 55/55 evidence files preserved; V61 passed
20/20 and reproduced across three builds

V60 passed its no-key stock route and Volume Down Rockbox route. Rockbox sleep/wake and
the three-second power menu remained working. Centre press also woke Rockbox, but the
operator observed roughly four seconds of visible delay. Raw input and power logs place
repeated `KEY_ENTER` events about 2.2 to 2.6 seconds before Android's wake transition.

The apparent Rockbox crash during loading was the deliberate boot-completion bridge.
The stock HOME task reclaimed foreground at bridge second four, Android completed boot,
and the same Rockbox process resumed. No Rockbox process death, fatal signal, Java
crash, ANR, force-stop, or low-memory kill occurred.

Both USB attempts successfully opened
`com.android.systemui/.usb.UsbStorageActivity`. The V60 steady guard sampled that
legitimate activity as foreground loss and brought Rockbox forward one guard cycle
later. This is the exact USB failure.

Preserved 55 files and 51,942,147 bytes from the removable `D:` / `SD_CARD` with 55/55
matching SHA-256 comparisons. The card was safely detached before the standalone
safe-removal page was displayed.

The V60 capture also confirms the battery concern is valid but separable. Rockbox and
the stock UI are apps in one Android firmware, not two firmware images. The preserved
stock process held `checkThemeDirExist` for 110,294 ms and `refreshDatabase` for
349,928 ms while scanning media. Later work will quiesce unnecessary stock UI/database
work after boot completion without killing the Android platform services Rockbox needs.

Built `y2-v61-usb-activity-handoff.zip`, size 363,891,894 bytes, SHA-256
`226F8CBAA1D0999502E4EA78B096350F34F50F343AB8A6A5A5B66DE57848C9BA`.
V61 is exact V60 except `recovery.img`; within recovery only the three established
route/guard/diagnostic scripts differ. The steady Rockbox guard now preserves focused
SystemUI USB storage while the USB gadget is `CONNECTED` or `CONFIGURED`.

Three complete builds produced identical ZIP and recovery hashes. Validation passed
20/20, including exact V60 base/delta, USB-exemption ordering and scope, shell syntax,
partition fit, generic Y2 shape, official reference, and SP Flash configuration.

Evidence and handoff:

```text
Progress logs/v60-physical-usb-screen-displaced-centre-wake-delay/evidence-summary.md
Progress logs/v61-offline-validation/v61-reproducibility.txt
Progress logs/v61-offline-validation/v61-structural-validation.md
00_project_docs/Y2_SESSION_HANDOFF_20260718_V61_USB_ACTIVITY_HANDOFF.md
```

# 2026-07-18 - V59 Physical Pass; V60 USB Gate Reproduced

Status: V59 stock gate, Rockbox route, sleep/wake, and three-second power menu passed;
53/53 V59 SD evidence files preserved; V60 USB-gate build reproducible; validation
18/18 passed

V59 is the first build in this sequence to pass the complete Rockbox sleep/wake
boundary. The operator restored and passed official stock, flashed V59, booted the
Volume Down route, and reported that Rockbox loaded safely. Stock media scan and
storage-changed popups appeared, but Rockbox remained usable. Sleep/wake now works, and
the three-second power menu works.

Preserved the complete V59 SD evidence under
`Progress logs/v59-physical-rockbox-pass-sleep-wake-pass-stock-popups/`: 53 files,
18,797,301 bytes, and 53/53 matching source/copy SHA-256 comparisons. The expected
FAT32 `D:` / `SD_CARD` was safely ejected and confirmed absent.

The V59 logs prove the boot-completion correction worked. The bridge completed with
`sys.boot_completed=1`, no explicit stock-HOME fallback, and Rockbox already foreground:
`bridge=target-return-proof result=1 probes=0 boot_completed=1`. Later snapshots show
real Android sleep with `mWakefulness=Asleep`, `mScreenOn=false`, and
`mBootCompleted=true`.

Built `y2-v60-rockbox-usb-gate.zip`, size 363,891,534 bytes, SHA-256
`004EFAEF8A2774422A30751E193776A09AAD45E89EBF5AC51B06AA2618E208B2`.
V60 starts from exact V59 and intentionally preserves the passing V59 behavior. It is
exact V59 except `recovery.img`; within recovery only the route, guard, and early
diagnostic scripts change identity/debug namespace from V59 to V60.

Three complete V60 builds produced identical ZIP and recovery hashes. The final package
passed 18/18 focused structural checks plus generic Y2 shape, official-reference, SP
Flash validation, shell syntax, and partition-fit checks.

Evidence and reports:

```text
Progress logs/v59-physical-rockbox-pass-sleep-wake-pass-stock-popups/evidence-summary.md
Progress logs/v60-offline-validation/v60-reproducibility.txt
Progress logs/v60-offline-validation/v60-structural-validation.md
Progress logs/v60-offline-validation/v60-generic-firmware-validation.md
```

Next: restore/pass official stock, flash complete V60 through manual Download Only,
pass the no-key stock gate, cold-boot Volume Down to Rockbox, confirm one sleep/wake
cycle still works, then run exactly one Rockbox USB export/return cycle before
preserving `Y2_V60_DEBUG`.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260718_V60_USB_GATE.md`.

# 2026-07-17 - V58 Rockbox Functional Pass; V59 Reproduced

Status: V58 stock and usable Rockbox passed; sleep rejected by Android's incomplete-boot
gate; 48/48 SD files preserved; V59 reproducible; validation 41/41 passed

V58 is the first build in this sequence to retain usable Rockbox foreground. The
operator navigated Rockbox and selected the SNAZZ3 theme. Rockbox attached its 480x360
framebuffer, entered native main, reached the 20-second healthy checkpoint, and remained
the resumed/focused activity. There was no Java crash, native fatal signal, ANR,
low-memory kill, persistent wake lock, or spontaneous process death.

All six short-power requests reached Window Manager and
`PowerManagerService.goToSleepNoUpdateLocked()`, but none produced a sleep transition.
Power remained `mWakefulness=Awake`, `mScreenOn=true`, and `mBootCompleted=false`.
Activity Manager remained `mBooting=true`, user 0 stayed `BOOTING`, and
`sys.boot_completed` remained empty.

V58 killed stock HOME PID 1175 before its HOME-stack activity could report idle.
Rockbox lived in a separate application task, so its healthy lifecycle could not
complete Android boot. Android 4.4 rejects sleep while `mBootCompleted` is false. This
is the exact power failure; it is not a Rockbox wake-lock or input issue.

Preserved the complete V58 SD evidence: 48 files, 11,948,973 bytes, and 48/48 matching
source/copy SHA-256 comparisons. Four root marker/snapshot files were also preserved.
The expected FAT32 `D:` / `SD_CARD` was safely ejected and confirmed absent.

Built `y2-v59-boot-completion-bridge.zip`, size 363,891,919 bytes, SHA-256
`CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB`.
V59 is exact V58 except `recovery.img`; within recovery only the route, guard, and early
diagnostic scripts change.

V59 retains the early takeover but replaces all stock-process termination with exact
process observation/preservation. It permits one bounded natural HOME-idle bridge,
uses the exact stock HOME intent once only as a bounded fallback, returns Rockbox on
real `sys.boot_completed=1`, and never forges boot completion or mutates package/HOME
state. Its steady guard requires both `mWakefulness=Awake` and `mScreenOn=true` before
reasserting a lost Rockbox target, so it cannot wake the screen during the sleep test.

Three complete builds produced identical ZIP and recovery hashes. The exact embedded
scripts parse, the ZIP CRC/member set is clean, all images fit, and the package passed
41/41 dedicated checks plus generic Y2 shape, official-reference, and SP Flash
validation.

Evidence and reports:

```text
Progress logs/v58-physical-rockbox-pass-sleep-wake-failure/
Progress logs/v59-offline-validation/v59-reproducibility.md
Progress logs/v59-offline-validation/v59-structural-validation.md
Progress logs/v59-offline-validation/v59-generic-firmware-validation.md
```

Next: pass restored official stock, reinstall the safely ejected SD, flash the complete
V59 package through manual Download Only, pass its no-key stock gate, then perform one
disconnected Volume Down cold boot. Allow the bounded bridge to finish without input,
then test three Rockbox sleep/wake cycles before USB.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260717_V59.md`.

# 2026-07-17 - V57 Inline Proof Window Found; V58 Reproduced

Status: V57 complete stock gate passed; route and immediate Rockbox focus proved; stock
won a 586 ms race; 48/48 SD files preserved; V58 reproducible; validation 38/38 passed

V57 delivered its output-validated route and created RockboxActivity. The route process
proved Rockbox focused at uptime 19.43 seconds, but stock SplashActivity requested
MainActivity 586 ms after RockboxActivity creation. RockboxActivity resumed for only
91 ms before Activity Manager paused it. The separate V57 guard noticed the dispatch
signal about 620 ms after creation, sampled only stock for all 60 probes, and correctly
performed zero process actions.

No Rockbox crash, ANR, native fatal signal, force-stop, low-memory kill, or process death
occurred. RockboxService remained alive and later reached framebuffer construction plus
a healthy native-main checkpoint. This was a foreground race.

Preserved the complete V57 SD evidence: 48 files, 54,352,390 bytes, and 48/48 matching
source/copy SHA-256 comparisons. The expected removable `D:` / `SD_CARD` was safely
ejected and confirmed absent.

Built `y2-v58-inline-focus-takeover.zip`, size 363,890,009 bytes, SHA-256
`E9EAB2FDD8945E7D5CCF4A9C63DCB51976291EB95E3CBEEC03C72A5EA67BC662`.
V58 is exact V57 except `recovery.img`; within recovery only the route, guard, and early
diagnostic scripts change.

V58 acts at the route process's already-proven foreground point. It requires the selected
target package and class in one combined Activity/Window Manager snapshot, records the
proof, kills only exact running Innioasis process names, explicitly reasserts the
selected target, and only then performs heavy capture. No proof means no cleanup. The
independent V57 guard and full bounded diagnostic set remain, with a new dedicated
inline-takeover record for proof, PID/action/result, reassert output, and post-state.

Three complete builds produced identical ZIP and recovery hashes. The exact embedded
scripts parse, the final ZIP CRC is clean, all images fit, and the package passed 38/38
dedicated checks plus generic Y2 shape, official-reference, and SP Flash validation.

Evidence and reports:

```text
Progress logs/v57-physical-volume-down-failure/
Progress logs/v58-offline-validation/v58-reproducibility.md
Progress logs/v58-offline-validation/v58-structural-validation.md
Progress logs/v58-offline-validation/v58-generic-firmware-validation.md
```

Next: pass restored official stock, reinstall the safely ejected SD, flash the complete
V58 package through manual Download Only, pass its complete no-key stock gate, then
perform one disconnected Volume Down cold boot. Do not retry a failure.

# 2026-07-17 - V56 Visible Rockbox Then Stock Reclaim; V57 Reproduced

Status: V56 complete stock gate passed; early Rockbox launch/display proved; stock
reclaimed foreground; 36/36 SD files preserved; V57 reproducible; validation 35/35
passed

V56 delivered the early route successfully. Activity Manager received the broadcast,
the receiver started RockboxActivity, Rockbox resumed, Window Manager gave it focus,
and Activity Manager reported it displayed. The stock SplashActivity then started
MainActivity 499 ms after Rockbox was reported displayed. Rockbox paused but its process
remained healthy and continued into native-main/framebuffer setup.

The guard performed no stock cleanup because every V56 focus snapshot was blank. The
snapshot pipeline used unavailable `head`, and its shorthand-only target did not match
Window Manager's expanded component. The one-second cadence could also miss the
0.68-second visible focus window. Unsupported diagnostic pipelines produced 14 `grep`
SIGPIPE events and 15 tombstone-copy events; there were zero matching Rockbox crashes,
ANRs, force-stops, low-memory kills, or process deaths.

Preserved the complete V56 SD evidence: 36 files, 4,663,114 bytes, and 36/36 matching
source/copy SHA-256 comparisons. The removable `SD_CARD` was then safely ejected and
`D:\` became inaccessible.

Built `y2-v57-focus-proof-guard.zip`, size 363,889,339 bytes, SHA-256
`BFCB33BB733A618278F8CC9CC16FEEB72EADE9A74E608E2EE7DBEAB6C694593A`.
V57 is exact V56 except `recovery.img`; within recovery only the route, guard, and early
diagnostic scripts change.

V57 uses the full boot ID, publishes a current-boot signal after output-validated route
delivery, performs a bounded rapid Activity/Window Manager proof sweep, matches package
plus activity class, records proof before exact process-only stock cleanup, and retains
target reassertion. It removes all `head`, `cut`, and `expr` invocations, starts outcome
sampling before heavy snapshots, and adds command-availability plus Activity Manager
events-buffer evidence while retaining the bounded V56 diagnostic set.

Three consecutive complete builds have the same ZIP hash. The final pair has identical
15-member names and hashes, zero member mismatches, and clean CRCs. The final artifact
passed 35/35 dedicated checks, direct shell parsing of the exact embedded scripts, and
the generic complete-package shape validation.

Evidence and reports:

```text
Progress logs/v56-physical-rockbox-brief-stock-reclaim/
Progress logs/v57-offline-validation/v57-reproducibility.md
Progress logs/v57-offline-validation/v57-structural-validation.md
Progress logs/v57-offline-validation/v57-generic-firmware-validation.md
```

Next: pass restored official stock, reinstall the SD, flash the complete V57 package
through manual Download Only, pass its complete no-key stock gate, then perform one
disconnected Volume Down cold boot. Do not retry a failure.

# 2026-07-17 - V55 BOOTCLASSPATH Failure; V56 Reproduced

Status: V55 no-key stock boot passed; Volume Down route failed before Activity Manager;
132/132 SD files preserved; V56 reproducible; validation 30/30 passed

The first V55 Volume Down boot reached stable stock UI with the media-scan and
storage-change prompts. The complete SD capture contains 132 files and 38,904,040 bytes;
all 132 source-to-copy SHA-256 comparisons match. Windows then safely ejected the
expected removable `SD_CARD`; `D:\` is inaccessible.

V55's native readiness succeeded. Package/activity Binder services were visible, the
registered `Y2FirmwareRouteReceiver` appeared at uptime 12.78 seconds, and primary
storage mounted at uptime 14.61 seconds. The failure occurred in the following `am`
client: its Dalvik boot class contained only `am.jar`, reported
`must specify non-'.' bootclasspath`, and failed `JNI_CreateJavaVM`.

The retained route window contains 72 such failures from 00:01:43.875 through
00:04:46.144, zero Activity Manager `FIRMWARE_ROUTE` broadcasts, zero route-receiver
deliveries, and zero RockboxActivity starts. The route wrapper's exit code 0 was
therefore false success. Separately, `expr` blanked the retry counter, turning the
intended five attempts into a power-off-terminated retry storm. The guard remained
safe and never killed stock.

Built `y2-v56-bootclasspath-bounded-route.zip`, size 363,888,898 bytes, SHA-256
`4A2AFE83305C48666061B57DF2FF739BFEC705293C56360CB99E0C040D4089B7`.
V56 restores the exact recovery `init.environ.rc` BOOTCLASSPATH before route/guard Java
clients, uses built-in arithmetic for all affected counters, dispatches when the native
receiver is registered, permits two bounded early attempts, and retains one bounded
boot-complete fallback. Success requires both expected broadcast output markers.

The exact V55 firmware delta is `recovery.img` only. Its exact CPIO delta is the route,
foreground-guard, and early-diagnostic scripts only. LK, normal boot, system/APK,
recovery kernel/init/environment, USB guard, and every other member/entry are exact V55.

V56 adds distinct environment, jar/executable audit, readiness, per-attempt dispatch,
foreground, activity/process/package, power/display/window, properties/storage, memory,
dmesg, input, app-marker, guard, filtered/full logcat, copy-event, and completion files.
Small checkpoints copy immediately; large growing files copy only at bounded
checkpoints. Route and early capture windows end at 300 and 600 seconds.

Both complete builds have the same ZIP hash, the same 15 member names, and all 15 member
hashes match. The reproduced archive passed 30/30 dedicated checks and the generic
complete Y2 package-shape dry run.

Evidence and reports:

```text
Progress logs/v55-physical-volume-down-stock-multisplash/
Progress logs/v56-offline-validation/v56-reproducibility.md
Progress logs/v56-offline-validation/v56-structural-validation.md
Progress logs/v56-offline-validation/v56-generic-firmware-validation.md
```

Next: finish and prove official stock, reinstall the SD, flash only the complete V56 ZIP
through manual Download Only, pass V56's complete no-key stock gate, then perform one
no-USB Volume Down cold boot. Stop and preserve V56/V55/V54 evidence at the first stock
UI, popup, loop, crash, or instability.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260717_V56.md`.

# 2026-07-17 - V54 Stock Pass; Early Java Readiness Rejected

Status: complete V54 stock gate passed; Volume Down selected the Rockbox ramdisk but
stayed in stock; evidence preserved 94/94; V55 recovery-only fix reproduced and 20/20

V54 reached the normal stock root UI and passed the complete baseline. The first
post-flash boot felt slow; its retained profile shows Package Manager work through about
21.5 seconds and boot animation completion around 63.2 seconds.

After a full power-off, the first allowed Volume Down test booted faster but never
showed Rockbox. It reached stock without the language-selection screen and displayed
the Innioasis storage-change/rescan popup. Testing stopped and the SD was returned to
the PC.

The SD preservation contains 89 `Y2_V54_DEBUG` files plus five direct markers,
20,814,250 bytes total. All 94 copied files match their D: sources by SHA-256.

Two early Rockbox sessions prove `y2.firmware.route=rockbox` and that the selected
recovery ramdisk started the dispatcher, fail-safe guard, and early logger at
`post-fs-data`. The decisive failure is later: both early logs show repeated
`JNI_CreateJavaVM failed` events at the V54 `pm path org.rockbox` retry cadence. No
Rockbox route-dispatch record exists and the app marker never records
`FirmwareRoute:received route=rockbox`.

The guard recorded only its wait-for-foreground start and performed no kill. Stock and
its popup therefore remained visible by design after the dispatcher failed.

V55 is constrained to the smallest correction: exact V54 LK, boot, system/APK, normal
stock payload, guard, early logger, USB guard, kernels, and non-recovery files. Only the
recovery ramdisk route script changes. It uses native package/activity/receiver checks,
then tight shell-built-in `/proc/mounts` polling because V54 measured only about 450 ms
from primary-storage mount to stock HOME start. It immediately records and retries the
fixed broadcast under `Y2_V55_DEBUG`.

Built `y2-v55-native-readiness-route.zip`, size 363,886,529 bytes, SHA-256
`8B9F6CCA32820A4C402FEC990BC69E0CCA81EC4B43F9CB6F0DB5A54A916A555A`.
The final build reproduced byte-for-byte: the complete ZIP matched and all 15 output
members were identical. The reproduced archive passed 20/20 dedicated checks and the
generic complete-package validation. Its only firmware delta from V54 is
`recovery.img`; its only recovery CPIO delta is `sbin/y2v36route.sh`.

Windows safely released the SD after evidence preservation; `D:\` is no longer mounted.
The tester planned to restore official stock next. After that baseline passes, V55 must
pass its complete no-button stock gate before one no-USB Volume Down test.

Evidence:
`Progress logs/v54-physical-volume-down-stock-popup/sd-capture-20260717/`.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260717_V55.md`.

# 2026-07-17 - V53 Rockbox Healthy with Stock Handoff; V54 Reproduced

Status: V53 stock passed and Rockbox became healthy; visible stock handoff rejected;
V54 APK/system/full ZIP reproduced; validation 25/25 passed

The complete V53 no-key stock gate passed. The first Volume Down boot showed Innioasis
stock UI briefly, then launched Rockbox. The SD-first design worked: 57 files totalling
17,632,007 bytes were preserved from complete early/bounded stock and Rockbox sessions.

The logs show Innioasis splash focus at 00:03:50.159 and the boot-complete Rockbox route
broadcast at 00:03:55.401. Rockbox became foreground, the V53 guard performed one
successful background-stock cleanup, and no V52-style relaunch loop followed. Rockbox
then emitted its healthy-20-second marker with zero rapid failures. V53 fixed the guard
loop but failed the no-stock-screen criterion because alternate dispatch remained late.

Built `y2-v54-prehome-route.zip`, SHA-256
`3315591077496075BE65C60428953D2235A978C8CA0787EA93D7853FE27A26FF`.
V54 moves only alternate Settings/Rockbox route dispatch and its fail-safe guard to
`post-fs-data`; the dispatcher waits for Package Manager and broadcasts the fixed route
before boot-complete HOME. Normal stock route timing stays unchanged. The guard still
cannot kill stock until the selected activity is proven foreground.

The APK, system image, and complete ZIP reproduced byte-for-byte. Final validation
passed 25/25 checks, including exact ramdisk and compiled-class deltas, unchanged
LK/kernels, zero HOME categories, all 42 native libraries exact V42, partition fit,
no-FILL sparse structure, and generic complete-package validation.

Next: use only the complete V54 ZIP through Download Only. Pass the complete no-key
stock gate, then perform one no-USB Volume Down boot. Stop and preserve `Y2_V54_DEBUG`
whether stock appears or Rockbox launches cleanly. Defer every other route and Rockbox
USB/sleep test.

Restart handoff: `00_project_docs/Y2_SESSION_HANDOFF_20260717_V54.md`.

# 2026-07-17 - V52 Failure Evidence Recovered; Full Stock ZIP Reproduced

Status: V52 evidence preserved through root ADB; failure mechanism physically confirmed;
complete official-stock ZIP reproduced; V53 remains 25/25 validated

The partition-readback workflow was consciously waived because the physical loader uses
complete archives. V52 was booted with no key, root ADB came online, and the complete
`/data/local/tmp/Y2_V52_DEBUG` tree plus the Rockbox app marker/state were pulled before
any further flash. The preserved set contains 38 files totalling 14,117,233 bytes under
`Progress logs/v52-physical-volume-down-logo-loop/adb-recovery-20260717/`.

The retained `guard-rockbox.txt` is decisive: one start record, 256
`action=kill-process` records, and 256 successful kill results. It repeatedly killed a
new exact `com.innioasis.y2` PID from uptime 15.56 through 402.57 seconds. This directly
confirms the offline V52 diagnosis: Android relaunched its only HOME owner and the early
guard killed it again, producing the visible startup/logo loop.

Built the flat complete official-stock archive
`y2-official-stock-v3.1.7-20260601-full.zip`, SHA-256
`AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306`.
All 13 required members match both independent local official extracts, ZIP CRC passed,
and a second build reproduced the same complete-ZIP hash.

V53 was revalidated after evidence recovery and still passes 25/25 checks with SHA-256
`4C09329273F2F74666275F8396CD5C475B3BE70B2A524071FC38F1A848F05F87`.

Next: flash only the complete official-stock ZIP through the proven Download Only
workflow and pass the full stock gate. Then flash only the complete V53 ZIP and repeat
the no-key stock gate. Volume Down is allowed only after that pass; stop immediately
after stable Rockbox and preserve the SD `Y2_V53_DEBUG` directory.

# 2026-07-16 - V52 Volume-Down Logo Loop; V53 Reproduced and Validated

Status: V52 rejected at its first alternate-route gate; removable SD contained no V52
capture; powered-off USRDATA readback staged; V53 reproduced; validation 25/25 passed

The official-stock prerequisite and complete V52 no-button stock gate passed. The first
allowed Volume Down cold boot then entered a repeating Innioasis power-up/logo sequence
instead of Rockbox. Testing stopped without Rockbox USB, Boot Settings, FASTBOOT, another
V52 boot, or a return-to-stock test.

The powered-off SD was inspected without modification. It contained only old V35/V36
evidence and no V52 name, directory, or marker. V52's init logger started at
`sys.boot_completed=1`, waited until 15 seconds for its first storage copy, and its Java
marker did not directly target removable `/storage/sdcard1`. Possible internal evidence
is being preserved first through a raw, read-only USRDATA capture; normal USB storage
and ADB remain deferred until that image exists.

The offline audit found an exact V52 route-ordering conflict. Removing Rockbox's HOME
registration made Innioasis the only HOME owner, while alternate-route init still
started the process-kill guard before Rockbox dispatch. The guard could therefore kill
HOME before Rockbox was foreground, Android could relaunch HOME, and the loop could
repeat.

Built `y2-v53-sd-first-route-guard.zip` with SHA-256
`4C09329273F2F74666275F8396CD5C475B3BE70B2A524071FC38F1A848F05F87`.
V53 starts the selected route before its guard and forbids stock cleanup until the
selected Rockbox/Settings activity is proven foreground. If the target never reaches
foreground, the guard exits without killing anything.

V53 diagnostics start at `post-fs-data` on every Android route, poll the removable SD
every second, copy immediately on first mount, retry from 0 seconds onward, and add
direct app-marker writes to `/storage/sdcard1` and `/mnt/external_sd`. The APK, system,
boot, recovery, and full ZIP reproduced byte-for-byte; the final package passed 25/25
structural checks, exact native/kernel checks, partition fit, no-FILL sparse validation,
and the generic complete Y2 package check.

Next: complete or consciously waive the powered-off V52 USRDATA readback. Then restore
official stock with the SD installed and pass the full stock gate before any V53 flash.
V53 remains manual full-ZIP Download Only. Never use Format All or the automatic updater.

# 2026-07-16 - V51 Passed; V52 Observable Route Build Reproduced

Status: V51 normal stock route physically passed; V52 APK/system/boot/recovery/full ZIP
reproduced; dedicated validation 34/34 and generic firmware-shape validation passed

V51 booted the normal stock UI without the prior black HOME surface. Media scan and the
language screen appeared, then the stock root UI behaved normally. Idle timeout,
sleep/wake, and the three-second power menu passed. USB storage appeared on the second
connection, and sleep/wake plus the long-power menu still worked after storage was
turned off and the cable was unplugged. The second-connect USB behavior remains an
explicit observation, not a hidden pass condition.

This physically supports the no-firmware-HOME correction: the recent stock power fault
was tied to Rockbox's Android HOME ownership, not to Rockbox audio code itself. Root and
ADB helped earlier diagnosis but could not correct that ownership/lifecycle conflict.

Built `y2-v52-observable-routes.zip` with SHA-256
`FB678C063B942F8F6EAC3A3F92D30A2A715E42E8B0DA87D87709BC17F18A1716`.
V52 preserves V51's zero-HOME stock behavior and restores exact V42/V44 firmware-owned
button-route components. It adds a bounded 20-minute internal diagnostic session,
continuous Android/input logs, 15-second power/USB/activity samples, deeper timed
snapshots, guard logs, and repeated copies to both storage roots.

The APK, sparse system, boot, recovery, and complete ZIP matched across two builds. The
final package passed exact-source/delta, kernel/container, script-syntax, HOME-manifest,
compiled-class, all-42-native-library, partition-fit, ext4, sparse no-FILL, and generic
package checks.

Next: finish the untouched-stock baseline already in progress. Then reinstall the safely
ejected SD and flash V52 only through the proven manual full-ZIP Download Only workflow.
V52 must pass the full no-button stock gate first. Only then test Volume Down Rockbox,
three sleep/wake cycles, and a no-key return to stock. Defer Rockbox USB, Boot Settings,
and FASTBOOT; stop at the first failure and preserve `Y2_V52_DEBUG`.

# 2026-07-16 - V51 No-Firmware-HOME Control Built Reproducibly

Status: V50 rejected at stock power; V51 APK/system/full ZIP each reproduced; dedicated
validation 25/25 and generic firmware-shape validation passed

V50 reached the stock root UI but first showed a black surface with upper-right artifacts
before the media-scan popup and language selection. Short-power sleep/wake remained
broken. Testing stopped before USB or another route. Keeping the priority-1000 firmware
HOME resident did not fix the V42 boot/system interaction.

Built `y2-v51-full-stock-v42-boot-no-firmware-home.zip` with SHA-256
`C9B217C45A078E0C78F5EFCCE2F6C221C4B510108AB2210684FAE89B17AD7055`.
V51 retains exact V42 boot and the V42 filesystem, restores exact compiled V42 HOME
activity code, and removes only that activity's manifest HOME intent filter. The class
remains installed but cannot own Android HOME resolution.

Compiled comparison proves that only the diagnostic `Y2Marker` class differs from V42.
All other classes, including `Y2FirmwareHomeActivity`, and all 42 native libraries are
exact V42. The APK, sparse system image, and complete ZIP matched across two independent
rebuilds. The final image passed ext4, sparse no-FILL, partition-fit, exact official
LK/recovery/scatter, injected-APK read-back, generic package-shape, and manifest checks.

Next: keep the SD installed, restore and completely re-prove official stock, then flash
V51 with the proven manual full-ZIP Download Only workflow. Run normal no-button stock
only, note whether the black/top-right intermediate surface is gone, and stop at the
first UI, timeout, sleep/wake, long-power, or USB failure. Do not run Rockbox or another
route during this isolation gate.

# 2026-07-16 - V50 Reached Stock but Sleep/Wake Still Failed

Status: V50 rejected; resident firmware HOME is not the correction

Observed:

- Black screen with artifacts in the upper-right corner appeared before stock handoff.
- Media scan and language selection then appeared, followed by the stock root UI.
- Short-power sleep/wake did not work on the stock UI.
- Testing stopped before USB, Rockbox, Boot Settings, or another route.

Conclusion: removing the V42 HOME activity's `finish()` call was insufficient. The brief
black/top-right surface links the run to V47's custom-HOME readiness failure, while the
continued power failure shows that residence alone does not resolve the boot/system
interaction. The next control removes the Rockbox HOME registration entirely without
changing V42 boot or native libraries.

# 2026-07-16 - V50 Resident Stock HOME Correction Built Reproducibly

Status: APK/system/full ZIP each reproduced; dedicated validation 26/26 and generic
firmware-shape validation passed; await official-stock baseline before flashing

Built `y2-v50-full-stock-v42-boot-resident-home.zip` with SHA-256
`8CE425C02C73E356D8B0F03BD4D840BE7F1DD6E7D6475CFD4BEB0BE74AE36EB0`.
It retains exact V42 boot and official LK/recovery/all other packaged firmware files. Its
system is the V42 filesystem with only `/app/Rockbox.apk` replaced.

V50 is an exact compiled V42 APK isolation except for `Y2FirmwareHomeActivity` and the
diagnostic-only `Y2Marker`. The functional change removes the stock-path `finish()` call,
leaving the high-priority HOME shield resident behind the launched stock task. All other
compiled classes and all 42 native libraries are exact V42.

The APK, sparse system image, and complete ZIP each matched across two independent
rebuilds. The system uses fixed ext4 timestamps, passes e2fsck, contains no sparse FILL
chunks, fits the official Android partition, and reads back the injected APK exactly.

Do not flash V50 directly over the failed V49 state. Put the SD back into the Y2, restore
official stock with the proven manual full-ZIP Download Only workflow, and pass the full
factory UI/power/USB baseline. Then flash V50 and run only the normal no-button stock gate,
stopping at the first failure. Do not test Rockbox or another route yet.

# 2026-07-16 - V49 SD Inspection Found No Fresh Session

Status: powered-off SD inspected without modification; no V49 marker was captured

`D:\Y2_V36_DEBUG` contained only pre-existing stock and alternate-route sessions. Every
stock-session file set was byte-identical to a previously archived V36, V37, or V38
capture, including sessions 1485, 1492, 1481, 1167, and 1165. No directory was copied or
renamed and the SD was left untouched.

The controlled physical V49 failure remains valid because it reproduced with the SD
installed after a complete passing official-stock baseline. What is missing is only a
fresh marker confirming the runtime sequence. The one-shot boot collector again appears
to have run before the removable volume was available.

Offline isolation and code audit now provide the leading mechanism: V42 boot publishes
the `stock` route, while the V42 system installs a priority-1000 HOME activity that starts
the stock splash and immediately finishes. Because that activity remains Android's HOME
target, it can be resolved again and repeatedly restart/wake the stock task. V46
(V42 boot only) passed, V47 (V42 system only) retained working power, and controlled V49
(their pair) failed. The next test package should change only this HOME lifecycle boundary
while preserving V42 boot and official LK/recovery.

# 2026-07-16 - Controlled V49 Repeat Confirms Boot+System Power Failure

Status: physically confirmed with SD installed after a complete passing stock baseline;
V42 boot+system is sufficient; official LK/recovery rule them out

The user installed the removable SD, restored official stock, and passed the complete
factory baseline. The identical verified V49 ZIP was then reflashed. Its normal no-button
stock route again showed the same stock-UI problem and short-power sleep/wake remained
broken. Testing stopped without USB or any alternate route.

This resolves the earlier no-SD caveat. The controlled result reproduces with the SD
installed and proves the exact V42 boot+system pair is sufficient when LK, recovery, and
every other packaged image are official. V46 boot-only passed, V47 system-only retained
working power after its UI handoff, and V48 LK-only passed. The critical fault therefore
requires the boot/system interaction and does not require V42 LK or recovery.

Do not reboot V49. Preserve any fresh removable-SD evidence, then finish the offline
interaction audit. The leading mechanism is the V42 boot-published `stock` route
activating the V42 system's high-priority firmware HOME shield, which launches the stock
splash and finishes while remaining the HOME target, allowing a relaunch cycle that can
keep restarting/waking stock.

# 2026-07-16 - V49 No-SD Failure Is Provisional; Controlled Repeat Required

Status: the V49 boot+system failure remains relevant evidence but is not yet a controlled
comparison because the removable SD was absent; repeat from stock with SD installed

Resolved: the identical V49 image later reproduced the same stock sleep/wake failure
after a passing official-stock baseline with the removable SD installed.

After the V49 failure was recorded, the user identified that the removable SD had not
been installed for that test. The passing component controls were intended to use the SD
installed. SD absence can change mount availability, storage broadcasts, USB timing, and
the behavior/timing of V42's active storage and route components. It is not expected to
make stock power fail by itself, but it is a real uncontrolled variable and prevents a
decisive boot+system causality claim from this run alone.

Do not insert the SD and simply reboot the existing V49 state. Restore official stock
with the SD installed, re-prove the complete factory UI/power/USB baseline, then reflash
the exact same verified V49 ZIP and repeat only normal no-button stock Gate A. The HOME
shield relaunch-loop finding remains the leading offline interaction hypothesis, not a
confirmed physical root cause, until that controlled repeat reproduces the failure.

# 2026-07-16 - V49 Reproduced Stock Power Failure with V42 Boot+System

Status: superseded as a decisive claim by the later discovery that the removable SD was
absent; observed failure retained as provisional evidence pending a controlled repeat

V49 took noticeably longer than expected to reach the stock UI. Once stock appeared,
short-power sleep/wake was broken. Testing stopped at that first failure before USB,
Rockbox, Boot Settings, Volume-key routes, FASTBOOT, or another reboot.

The component matrix is now decisive:

- V46, exact V42 boot only with all other images official: complete stock gate passed.
- V47, exact V42 system only: UI readiness failed, but timeout and sleep/wake worked.
- V48, exact V42 LK only: complete stock gate passed.
- V49, exact V42 boot+system with official LK/recovery: delayed stock UI and broken
  short-power sleep/wake.

The run suggests that neither V42 boot nor V42 system independently reproduces the stock
power failure while their pair may do so. Because the removable SD was absent, this is
not yet proof that V42 LK and recovery are unnecessary. A same-condition stock/V49 repeat
with SD installed is required before that boundary is accepted.

Power off only for evidence recovery. Do not power V49 back on before checking the
removable SD for a fresh capture.

# 2026-07-16 - V49 V42 Boot+System Pair Built

Status: V49 built twice byte-identically; dedicated validation 16/16 and generic Y2
validation pass; official-stock recovery baseline required before physical testing

Official stock has now been restored after V48 and the user confirmed that the complete
factory baseline passed. V49 is cleared for its normal no-button stock-only Gate A.

V49 is the first pairwise interaction package after the three individual normal-boot
component tests. It uses exact verified V42 `boot.img` and `system.img`; LK, recovery,
scatter, preloader, partition tables, cache, userdata, secro, logo, and every other
required file are exact official stock. Changed files versus official are exactly
`boot.img` and `system.img`.

Artifact:

```text
12_build_outputs/y2-v49-full-stock-v42-boot-system-pair.zip
SHA-256 0E6A6E1EF26F113BB87DE033572566604DBC30DFC662AAB59BDD1254CE818953
```

Dedicated checks passed 16/16, including exact V42 pair hashes, every other file exact
official, official LK/recovery/scatter, boot partition fit, valid V42 sparse-system
layout and ANDROID partition fit, ZIP integrity/members, and manifest/test boundaries.
The generic full-package validator passed with a complete official reference. Two
complete builds produced the same 364,131,595-byte ZIP and SHA-256.

V49 may be flashed only after official stock is restored after V48 and again passes UI
readiness, timeout, sleep/wake, long-power menu, USB, and post-USB/unplugged sleep/wake.
The V49 physical gate remains normal no-button stock only; no alternate route.

# 2026-07-16 - V48 Full Stock/V42-LK Isolation Passed

Status: exact V42 LK alone is physically cleared against official stock; normal-boot
failure now requires V42 system behavior or an interaction among V42 boot/system/LK

V48 passed all six normal no-button stock checks: stock UI appeared normally, idle
timeout worked, three short-power sleep/wake cycles passed, the three-second power menu
worked, stock USB storage on/off passed, and sleep/wake worked after USB and after
unplugging. No Rockbox, Boot Settings, Volume-key route, or FASTBOOT test was run.

V48 differs from official stock only in exact verified V42 `lk.bin`, so LK alone is not
sufficient to reproduce either the complete V42 power failure or V47's UI-readiness
failure. Alongside V46's V42-boot pass and V47's V42-system UI failure with working power,
the next useful experiment is the intended V42 boot+system pair with official LK and
recovery. This tests the most direct boot-init/system interaction before involving LK.

# 2026-07-16 - V48 Full Stock/V42-LK Isolation Built

Status: V48 built twice byte-identically; dedicated validation 13/13 and generic Y2
validation pass; do not flash until official stock is restored and fully re-proved

The user has now restored official stock after V47 and confirmed that the complete
factory baseline passed. V48 is therefore cleared for its stock-only physical Gate A.

After V47 evidence recovery found no fresh SD capture, V48 was built to isolate the last
untested V42 component involved in a normal no-button boot. It contains exact verified
V42 `lk.bin`; every other required firmware file is exact official stock. The only
changed file versus the complete official reference is `lk.bin`. V42 recovery remains
deferred because normal no-button boot does not execute it.

Artifact:

```text
12_build_outputs/y2-v48-full-stock-v42-lk-isolation.zip
SHA-256 9DB7AA190C5D433D9AB6690184DEF5C7520F469E8DBB0F360281AF30FCA1FCBD
```

Dedicated checks passed 13/13: exact source hashes, only-LK official delta, every non-LK
file exact official, LK fit within the official UBOOT partition, exact scatter, ZIP
integrity/members, and manifest safety boundary. The generic full-package validator also
passed. Two complete builds produced the same 346,807,827-byte ZIP and SHA-256.

Before V48, restore official stock and require stock UI readiness, timeout, sleep/wake,
long-power menu, USB on/off, and post-USB/unplugged sleep/wake. Only after that complete
baseline passes may V48 run the same stock-only gate. No Rockbox or alternate boot route.

# 2026-07-16 - V47 Failed Stock-UI Readiness; Power Path Passed After Handoff

Status: exact V42 system is sufficient to break clean stock-UI presentation against all
other official images; V47 rejected; preserve evidence before another boot

The powered-off removable SD was inspected read-only. No fresh `Y2_V35_DEBUG` directory
was created; D contained only the preserved `Y2_V35_DEBUG_PRE_V45_20260716` archive and
old root markers. The one-shot collector again missed the card mount, so no old session
is attributed to V47. Do not reboot V47 to manufacture a post-setup comparison.

V47's first normal no-button boot showed a logo and then a black screen with only the
top-right menu affordance visible. Idle timeout worked and short-power sleep/wake
returned to the same black screen. USB storage required a second cable insertion. After
USB storage was turned off, the language-selection screen finally appeared, followed by
the stock root UI. After unplugging, stock UI remained visible; sleep/wake, idle timeout,
and the three-second power menu all worked.

The black stock surface and USB-triggered first-run presentation were not intended and
constitute the first failed gate. V47 is rejected even though it did not reproduce the
complete V42 power failure. Because V47 differs from official stock only in exact V42
`system.img`, that image is sufficient to cause a stock UI/readiness regression. It is
not sufficient by itself to disable timeout or short-power sleep/wake once paired with
official boot/LK/recovery.

Testing stopped without Rockbox, Boot Settings, Volume-key routes, or FASTBOOT. Power
off is allowed for evidence recovery, but another device boot is deferred until any
fresh removable-SD evidence is preserved; a second boot after language selection would
not recreate the same initial userdata/UI state.

# 2026-07-16 - V47 Full Stock/V42-System Isolation Built

Status: V47 built twice byte-identically; dedicated validation 14/14 and generic Y2
validation pass; ready for stock-only physical Gate A

Following V46's complete physical pass, V47 isolates the next V42 component while
preserving the tester's full-ZIP input requirement. It contains the exact verified V42
`system.img`; every other required firmware file is exact official stock, including
boot, LK, recovery, cache, userdata, preloader, partition tables, scatter, secro, and
logo. The only changed file versus the complete official reference is `system.img`.

Artifact:

```text
12_build_outputs/y2-v47-full-stock-v42-system-isolation.zip
SHA-256 B1711DB75DC6CC94C6EBB22E52C9FCCCAAC891C0936289B4743B5568B0C0F3AF
```

The dedicated suite passed 14/14, including exact V42 source/hash, all non-system files
exact official, valid RAW/DONT_CARE sparse layout, expanded image fit within the official
ANDROID partition, exact scatter, ZIP integrity/members, and manifest boundaries. The
generic full-package validator passed with a complete official reference. Two complete
builds produced the same 363,988,767-byte ZIP and SHA-256.

Physical Gate A remains stock-only: no-button boot, 60-second timeout, three sleep/wake
cycles, long-power menu, stock USB on/off, and post-USB/unplugged sleep/wake. Stop at the
first failure and do not run Rockbox, Boot Settings, Volume-key routes, or FASTBOOT.

# 2026-07-16 - V46 Full Stock/V42-Boot Isolation Passed

Status: V42 boot image alone is physically cleared against official stock; build the
full-stock/V42-system isolation package next

V46 passed its complete no-button stock gate after the immediately preceding official
baseline: idle timeout worked; short-power sleep/wake worked; the three-second power
menu worked; stock USB storage worked; sleep/wake worked after the USB-storage cycle;
and sleep/wake remained working after unplugging. Rockbox was not run.

V46 contains the exact verified V42 `boot.img` and exact official stock for every other
required firmware file. This proves the V42 boot image is not sufficient by itself to
reproduce the complete V42 first-stock failure against the official image set. It does
not yet clear interactions between boot and another V42 image.

Next: V47 will be a complete standard ZIP with exact V42 `system.img` and every other
required file exact official stock. Apply the same no-button stock gate and stop at the
first failure without running Rockbox.

# 2026-07-16 - V46 Full Stock/V42-Boot Isolation Built

Status: full-package V46 built twice byte-identically; dedicated validation 13/13 and
generic Y2 validation pass; ready for the first no-button stock gate

The user confirmed that the post-V42 official-stock factory baseline passed again, but
their flash workflow accepts only a complete firmware ZIP rather than a single image.
V46 therefore performs the boot-image bisect as a full standard package composition:

- `boot.img`: exact member from the verified original V42 ZIP, SHA-256
  `1287BA77FE4E911CF47835032F0923E1E8623FC50369704E2F6DA955A7884940`;
- every other required file: exact official Y2 v3.1.7-20260601 stock, including scatter,
  preloader, partition tables, LK, recovery, system, cache, userdata, secro, and logo;
- changed files versus the complete official reference: `boot.img` only.

Artifact:

```text
12_build_outputs/y2-v46-full-stock-v42-boot-isolation.zip
SHA-256 68B1EC37EC149B1F57C178BBE83FC4A089C600D800F14FE6BE1CAB02FD365262
```

The ZIP was produced twice with the same hash. Its dedicated suite passed 13/13, ZIP
CRC/member checks passed, V42 source ZIP/hash checks passed, the boot image fits the
official BOOTIMG partition, and the generic full-package validator passed with a
complete official reference. No device write was performed during the build or checks.

Use only the proven manual SP Flash Tool `Download Only` path. The automatic Innioasis
updater/CLI remains forbidden because its configuration invokes `Format All`. A tool
that actually writes the complete package may overwrite official cache/userdata and
boot-chain files; the ZIP's full shape does not remove that consequence.

Physical Gate A: normal no-button boot, 60-second settle/idle timeout, three short-power
sleep/wake cycles, long-power menu, one stock USB cycle, and post-USB sleep/wake. Stop at
the first failure and do not run Rockbox. If V46 passes, the exact V42 boot image is not
sufficient to reproduce the complete V42 failure against the official image set; next
build the corresponding full-stock/V42-system isolation package.

# 2026-07-16 - Exact V42 Clean Gate A Failed; Partition Bisect Next

Status: the earlier V42 first-stock pass was not reproducible; exact V42 now fails
before Rockbox; begin a one-partition-at-a-time bisect from a re-proved official baseline

After the failed complete V42 test, official stock was restored once more and the user
confirmed that the complete factory baseline passed. This authorizes the first isolated
test: exact V42 `BOOTIMG` only over the currently passing official images. The safe
restore does not erase `userdata` or `cache`, so persisted state remains a possible
source of the historical run-to-run difference; no destructive erase is authorized.

Official stock was completely restored and again passed factory short-power sleep/wake,
idle timeout, long-power menu, USB storage, and post-USB sleep/wake. The exact original
V42 ZIP was then flashed with the controlled manual Download Only workflow. Its first
no-key boot reached the stock root UI and the three-second power hold still opened the
normal power menu, but short-power sleep/wake, idle timeout, and stock USB storage all
failed before Rockbox or any alternate route ran. Testing stopped at Gate A.

This supersedes the working assumption that V42 reliably passed its initial stock gate.
The earlier V42 run did physically pass initial stock sleep/wake, cold Rockbox boot,
Rockbox sleep/wake, and one Rockbox USB-return cycle, then failed stock sleep/wake after
the Rockbox transition and after a full power-off. The new clean reproduction shows that
those initial passes are real historical observations but are not reproducible evidence
that the V42 image set is safe on first stock boot.

No fresh V42 SD capture was created. Drive D contained only the preserved
`Y2_V35_DEBUG_PRE_V45_20260716` archive; no new `Y2_V35_DEBUG` directory appeared. The
one-shot collector again ran before the removable SD mount and did not retry. The old
sessions remain untouched and are not relabelled as V42 evidence.

Next: restore and completely re-prove official stock before each experiment. First flash
only V42 `BOOTIMG`; if that passes the full no-key stock gate, restore/re-prove official
stock and flash only V42 `ANDROID`. Recovery cannot affect a normal no-key boot and LK is
deferred unless both boot-only and system-only tests pass.

# 2026-07-16 - V45 Clean Stock Failed; Exact V42 A/B Next

Status: V45 rejected at Gate A after a complete passing official-stock baseline; no
alternate route ran; exact original V42 Gate-A comparison is next

Immediately before V45, restored official stock behaved fully as expected from the
factory: short-power sleep/wake, idle timeout, long-power menu, USB storage, and
post-USB sleep/wake all passed. V45's first no-key boot reached the stock root UI, but
short-power sleep/wake still failed. The three-second power menu remained functional.
Testing stopped before Rockbox or USB.

V45 used exact V42 `system.img` and differed from V42 only in `boot.img` and
`recovery.img`, where V44 replaced the alternate-route force-stop script. Normal no-key
init never starts that script. The V43 system rollback is therefore rejected as the
immediate repair, but the unexplained V42-versus-V45 boot-image boundary remains.

No fresh V45 SD capture was created. After the old fixed-name sessions were preserved
and renamed on-card, a controlled repeat still produced no new shared folder. The
collector's one-shot copy occurred before the external SD mount was available and has
no retry, so earlier evidence is not relabelled as V45.

Next: restore/re-prove official stock, then flash the exact original V42 package and run
only its no-key Gate A. If exact V42 passes, the V42/V45 boot-recovery delta is causal or
correlated; if it fails, the earlier V42 first-stock pass was not reproducible and the
prototype must be bisected from official stock.

# 2026-07-16 - V44 Clean Stock Failed; V45 Built

Status: V44 rejected at Gate A; SD evidence preserved; V45 built reproducibly; 18/18
dedicated checks and generic package validation passed; official-stock recovery required

Official stock was restored and passed sleep/wake, long-power menu, idle timeout, USB
storage, and post-USB sleep/wake. V44 was then flashed with manual Download Only. Its
first no-key boot reached the normal stock root UI, but short-power sleep/wake, idle
timeout, and USB-storage enable all failed before any alternate route ran. A three-second
power hold still opened the normal power menu. Testing stopped without running Rockbox,
Settings, FASTBOOT, or Rockbox USB.

The current built-in diagnostic session was recovered from the removable SD card. It
confirms the stock route, system-UID Innioasis process, 30-second timeout, root ADB, and
`mass_storage,adb` configuration. The snapshot ends before the physical failure actions,
so its normal boot-time wake locks are not assigned as the cause.

The clean boundary makes V43's system image the leading immediate regression. V42's
first stock gate physically passed; V43 changed only `system.img`; and V44 inherited
that exact image while its normal stock init never starts the changed route guard.

V45 is therefore a narrow byte-level composition:

- exact V42 `system.img`;
- exact V44 `boot.img` and `recovery.img` with the non-stopping guard; and
- every other firmware file exact V42 and byte-identical between V42/V44.

Artifact:

```text
12_build_outputs/y2-v45-v42-system-nonstopping-guard.zip
SHA-256 F4E5D532DC08AA72296472681BEA4294DDC0CC3A4B720906564186ED3D61778B
```

Validation:

- V45-specific composition/structure checks: 18/18 pass.
- Generic Y2 package shape: pass with a complete official-stock comparison reference.
- Expected official differences: `lk.bin`, `boot.img`, `recovery.img`, `system.img`.
- Consecutive complete builds: byte-identical.
- Changed from V42: `boot.img`, `recovery.img` only.
- Changed from V44: `system.img` only.

Restore and re-prove official stock before V45. Full evidence and staged gates:
`00_project_docs/Y2_V44_PHYSICAL_CLEAN_STOCK_FAILURE_AND_V45_BUILD.md`.

# 2026-07-16 - V43 Initial Stock Failure; V44 Built

Status: V43 failed its first physical gate; V44 built reproducibly; 24/24 dedicated
structural checks passed; official-stock recovery baseline required before testing

V43's first no-button boot completed normal stock operations and reached the stock root
UI, but sleep and wake did not work before Rockbox or USB ran. Testing stopped at the
first gate. Because V43 was flashed over the already-failed V42 state, the observation
does not separate a new V43 defect from persistent V42 state, but it proves V43's Java
wake-flag and service-isolation changes did not recover stock power behavior.

The cross-version audit moved the primary hypothesis back to V40. Its alternate-route
root guard repeatedly runs `am force-stop com.innioasis.y2`. Android 4.4.2 implements
that operation by setting the package's per-user stopped state and scheduling package
restrictions to disk. The Innioasis package is a system-UID app with boot/shutdown
receivers and device-power/wake permissions, so force-stopping it can leave later stock
initialization incomplete even when its activity is explicitly opened.

V44 retains the route guard but replaces `am force-stop` with direct PID termination
limited to the exact Innioasis process name and colon-suffixed children. It never
changes package stopped/enabled state. Only `sbin/y2v40routeguard.sh` changes inside
each boot image; the V43 system/APK, kernels, init hooks, routes, and all other firmware
files are exact copies.

Artifact:

```text
12_build_outputs/y2-v44-nonstopping-route-guard.zip
SHA-256 335EA54E0E90B14C0597924D9C01046C2BA494267ABD3672A51D9EEC8545987D
```

Validation:

- V44-specific structural checks: 24/24 pass; extracted guard shell syntax also passes.
- Generic Y2 package shape: pass; MT6582/eastaeon82; no Y1 markers.
- Consecutive deterministic package builds: byte-identical.
- Changed from V43: `boot.img` and `recovery.img` only.
- Changed CPIO entry in each: `sbin/y2v40routeguard.sh` only.
- V43 `system.img` remains exact:
  `8967CBD7BDA627F2B23CAE4A58E737AD277C516E8AF2DBF62E22CEDA25BC6AA7`.

V44 must not be flashed over the current failed state. First restore official stock and
prove short-power sleep/wake, power hold, idle timeout, and stock USB. Full analysis and
staged gates: `00_project_docs/Y2_V43_PHYSICAL_INITIAL_STOCK_FAILURE_AND_V44_BUILD.md`.

# 2026-07-16 - V42 Stock Power Failure; V43 Built

Status: V42 failed physical acceptance; V43 built reproducibly; 31/31 dedicated
structural checks passed; staged physical test pending

V42 fixed the preceding cold Rockbox storage failure. Its first no-key stock boot,
Volume Down Rockbox boot, Rockbox sleep/wake, and first USB return all worked. After the
Rockbox transition and restart into stock, however, short power no longer slept or woke
the display. A later full power-off and no-key stock boot loaded the stock UI but still
failed sleep/wake. Testing stopped before SNAZZ3, a second USB cycle, Volume Up, or
FASTBOOT.

The V43 audit found no Java wake lock, global display-timeout write, or Java power-key
handler. It did find all remaining app wake/restoration risks:

- RockboxActivity acquired `SHOW_WHEN_LOCKED` and `TURN_SCREEN_ON` at create and resume,
  did not clear them, and did not recheck the route on resume;
- the firmware HOME shield could acquire the same flags before route dispatch; and
- RockboxService was sticky and eligible for implicit Android restoration.

V43 removes window-wake acquisition, clears all wake/keep-screen flags throughout the
two activity lifecycles, rechecks route authority on every Rockbox re-entry, makes the
service non-sticky, and explicitly blocks/cancels/stops Rockbox when dispatching stock.
The stock activity is started before stopping a surviving Rockbox service because the
legacy native-unload path exits the Rockbox app process.

Artifact:

```text
12_build_outputs/y2-v43-stock-power-isolation.zip
SHA-256 D24D9887397A822BDD1616DB565DA8D4F9346C46BE11DC261A59BC71F0DD131E
```

Validation:

- V43-specific structural checks: 31/31 pass.
- Generic Y2 package shape: pass; MT6582/eastaeon82; no Y1 markers.
- Consecutive deterministic package builds: byte-identical.
- Changed from V42: `system.img` only.
- Boot/recovery route guards and every other V42 firmware file are exact copies.
- All 42 native Rockbox libraries are byte-identical to V42.
- APK SHA-256:
  `9968266FE855059531EA31D868C96BB073DBACD9DCF53AD057482B486B8FCC06`.

Physical result, audit, V43 design, and staged test:
`00_project_docs/Y2_V42_PHYSICAL_STOCK_POWER_FAILURE_AND_V43_BUILD.md`.

# 2026-07-16 - V41 Cold-Boot/Stock Regression; V42 Built

Status: V41 failed physical acceptance; V42 built reproducibly; 22/22 dedicated
structural checks passed; staged physical recovery test pending

V41's first no-key boot reached the stock root UI normally. The following cold Volume
Down boot showed a black screen after the Innioasis splash and eventually displayed
`Storage is not ready for Rockbox.` Rockbox never started. After rebooting stock, the
short power press no longer slept the screen and the normal USB-storage control failed
to appear reliably. Host inspection found neither ADB nor mounted storage volumes. The
test stopped and the user restored official stock with the proven recovery workflow.

The exact V41 Rockbox error is explained by its new persistent USB-return state:

- the storage receiver mutated Rockbox return state on every firmware route;
- normal media unmount/eject/shared broadcasts could arm `usbReturnPending` even before
  a Rockbox session existed;
- that state was not cleared at the next fixed-route cold boot; and
- RockboxActivity therefore applied the USB quiet-return gate to an ordinary Volume
  Down startup and timed out after 20 attempts.

V42 makes that state both boot-scoped and route-scoped:

- every new fixed firmware-route session clears stale USB-return state exactly once;
- the kernel boot ID is the primary boundary, with a boot-time signature fallback;
- stock and Boot Settings storage broadcasts return before changing Rockbox state or
  starting the USB-return service;
- a Rockbox session must reach native main before media export can arm a return;
- mounted/scanner broadcasts are ignored unless a genuine Rockbox USB return is pending;
- `UMS_DISCONNECTED` is neutral and cannot cancel a valid mounted return candidate; and
- the firmware HOME shield no longer requests `TURN_SCREEN_ON` on the stock route.

Artifact:

```text
12_build_outputs/y2-v42-boot-scoped-usb.zip
SHA-256 EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A
```

Validation:

- V42-specific structural checks: 22/22 pass.
- Generic Y2 package shape: pass; MT6582/eastaeon82; no Y1 markers.
- Consecutive deterministic package builds: byte-identical.
- Changed from V41: `system.img` only.
- All other V41 firmware files and all 42 native Rockbox libraries are unchanged.
- APK SHA-256:
  `4CA3BFA799449CB5A30D7DC652DD269A9723CE47868E74C779C2736A352B36BD`.

Physical result and V42 build/test details:
`00_project_docs/Y2_V41_PHYSICAL_COLD_BOOT_FAILURE_AND_V42_BUILD.md`.

# 2026-07-16 - V40 USB Failure Diagnosed; V41 USB Stability Built

Status: V41 built reproducibly; 19/19 dedicated structural checks passed; ready for
the focused physical USB/theme test and, if that passes, the remaining route matrix

V40 passed the no-key stock route, the clean Volume Down Rockbox route, and USB
volume export. It failed after USB storage was turned off: Rockbox overwrote a
user-selected SNAZZ3 config with MacClassic, then the second USB cycle entered a
Rockbox/database recovery relaunch loop. Testing stopped before Volume Up and
both-volume routes. Read-only evidence and diagnosis are recorded in
`00_project_docs/Y2_V40_PHYSICAL_USB_FAILURE_AND_V41_PLAN.md`.

V41 addresses the two confirmed faults and limits the effect of any remaining native
process loss:

- only an outdated Y2-generated config is upgraded; a user-managed Rockbox config is
  never replaced by the Y2 MacClassic default;
- automatic tagcache updates are off in new/upgraded Y2 defaults;
- an empty 12-byte-or-smaller `database_tmp.tcd` is removed, while a larger temp file
  containing recoverable data is preserved;
- storage events are coalesced behind a five-second quiet/readiness gate, internal
  storage must be mounted/readable/writable, and a previously present microSD is given
  time to return;
- `UMS_DISCONNECTED` alone cannot relaunch Rockbox;
- two rapid unexpected unhealthy Rockbox process replacements hold the black route
  shield until reboot instead of producing an endless visible loop; and
- V41 markers include storage-gate, process-health, database-cleanup, and relaunch-guard
  decisions.

Artifact:

```text
12_build_outputs/y2-v41-usb-stability.zip
SHA-256 83D5DB334C569290DA2FF2EEEE13149E6094402352976A1E2FFDC2011B3790E2
```

Validation:

- V41-specific structural checks: 19/19 pass.
- Generic Y2 package shape: pass; MT6582/eastaeon82; no Y1 markers.
- Consecutive deterministic package builds: byte-identical.
- Changed from V40: `system.img` only.
- V40 `lk.bin`, boot, recovery, route guards, kernels, logo, boot animation,
  partition data, cache, userdata, and all 42 native Rockbox libraries are unchanged.
- The APK compiled and signed with the proven Android 4.4/NDK toolchain; its SHA-256 is
  `4B928E272A9EFE80BB9D58E309F84CFD34439A23687A7C168B1A9DA003117DA3`.
- The rebuilt sparse system image contains no FILL chunks and the injected APK/native
  library dumps exactly match the staged inputs.

Build details and the ordered physical test contract:
`00_project_docs/Y2_V41_USB_STABILITY_BUILD_AND_TEST.md`.

# 2026-07-16 - V39 Route Matrix Passed; V40 Route Isolation Built

Status: V40 built reproducibly; 32/32 structural checks passed; ready for an explicitly
approved physical flash/test

V39 physically proved all four firmware-owned routes:

```text
No volume key -> stock Y2 UI
Volume Down   -> Rockbox
Volume Up     -> Rockbox Boot Settings
Both          -> LK FASTBOOT mode
```

V39's remaining problems were isolated to Innioasis task ownership, not LK route
selection. The stock package could still show scan/rescan dialogs and a status strip on
the Rockbox and Settings routes. After USB storage returned, Rockbox stayed alive but
paused behind the stock task; the launch service incorrectly skipped foregrounding it as
`already-active`.

V40 adds a root `y2v40routeguard` only to the fixed Rockbox and Settings init paths. It
force-stops `com.innioasis.y2` without disabling any package. Normal stock `init.rc` is
byte-identical to V39. The Rockbox storage-return path now always starts the single-task
Rockbox activity with `NEW_TASK | CLEAR_TOP | SINGLE_TOP`, so an existing runtime is
brought forward.

Artifact:

```text
12_build_outputs/y2-v40-route-isolation.zip
SHA-256 B232D654E0A6AF28671F3926426678B05BD43C91623BC0A2E8DB36D377B9729B
```

Validation:

- V40-specific checks: 32/32 pass.
- Generic Y2 package shape: pass; MT6582/eastaeon82; no Y1 markers.
- Consecutive package builds: byte-identical.
- Changed from V39: `boot.img`, `recovery.img`, and `system.img` only.
- Normal stock init, LK/key matrix, kernels, logo, boot animation, V39 USB guard, and all
  42 native Rockbox libraries are unchanged.

The Innioasis logo/Android boot animation are intentionally unchanged in V40. A
route-specific Rockbox logo/custom GIF remains deferred until this route-isolation build
passes physically.

Full results and ordered test contract:
`00_project_docs/Y2_V39_PHYSICAL_RESULTS_AND_V40_ROUTE_ISOLATION.md`.

# 2026-07-15 - V36 Firmware-Owned Stock/Rockbox/Settings Build Ready

Status: built twice reproducibly; 32/32 structural checks passed; not yet flashed

V35's final optional chord test also passed:

```text
Both Volume Up and Volume Down held before power -> FASTBOOT mode
```

This confirms all four two-bit matrix states and preserves a physical fastboot escape route.
Evidence: `Progress logs/v35-physical-both-volume-fastboot-pass/`.

V36 is the first package that attaches the proven early LK inputs to the three requested payloads:

```text
No volume key -> normal boot.img -> stock Y2 UI
Volume Down   -> RECOVERY_BOOT=2 -> recovery.img -> Rockbox
Volume Up     -> FACTORY_BOOT=4 -> boot.img factory_init.rc -> Boot Settings
Both          -> FASTBOOT=99 -> stock LK fastboot
```

The decision owner is LK. The V29 Android `BOOT_COMPLETED` selector is disabled, Rockbox is no longer registered as a HOME activity, and no Android component samples held power-on buttons. Android only receives a fixed route from the init file already selected by LK.

Artifact:

```text
12_build_outputs/y2-v36-firmware-routes.zip
SHA-256 FFEE50A1EC7EE34987C890D4CFAF25CDD63C9A571C9F4BF4724FDE516D157E5D
```

Intentional changes: `lk.bin`, `boot.img`, `recovery.img`, and `system.img`. Preloader, MBR/EBR, secro, logo, cache, and userdata remain stock.

Validation:

- Package reproduced with the same SHA-256 on two consecutive builds.
- Generic Y2 package shape: pass.
- V36-specific structural checks: 32/32 pass.
- LK remains 242,440 bytes; all 48 differences are exactly `0x1672..0x16a1`; no code cave.
- Both route images preserve the V33 kernel, root-ADB properties, and patched root `adbd`.
- Normal `init.rc` contains only the stock route.
- Factory `factory_init.rc` contains only the Settings route and uses the full normal Android init/project configuration.
- Recovery `init.rc` contains only the Rockbox route.
- `system.img` remains Y2-compatible no-fill sparse and contains the exact V36 APK.
- V36 APK native library inventory remains 42 files and byte-identical to V29.
- APK manifest inspection confirms the old boot receiver is disabled and the HOME key-capture filter is gone.

Evidence: `Progress logs/v36-offline-validation/`.

Flash with SP Flash Tool `Download Only`, selecting exactly `UBOOT`, `BOOTIMG`, `RECOVERY`, and `ANDROID`. Never use `Format All`.

Run physical tests one route at a time. Start with no key, then Volume Down, then Volume Up, then both keys. Collect the route-specific `Y2_V36_DEBUG` folder after each Android route before moving to the next.

Current boundary: V36 has fixed mappings. The Boot Settings activity is reachable, but saved mappings are not yet consumed by LK. The front-wheel controls are still behind the APT32F I2C controller and are not sampled by this build. Logo work remains deferred.

# 2026-07-15 - V35 Volume-Down Fastboot Route Passed

Status: Test C passed; all three primary V35 routes physically proven; no next build started

Physical result:

```text
Volume Down held before power -> on-screen FASTBOOT mode
```

Read-only host confirmation:

- USB identity: `USB\VID_0BB4&PID_0C01\MT6582_PHONE`.
- ADB list is empty, as expected in LK fastboot.
- SDK fastboot is version `37.0.0-14910828`.
- Fastboot client cannot list the device because Windows reports `CM_PROB_FAILED_INSTALL` for PID `0C01`.
- This is the same stock fastboot USB identity proven before V34 and does not invalidate the route.
- Evidence: `Progress logs/v35-physical-volume-down-fastboot-pass/`.

V35 primary route matrix is fully passed: no key to stock Android, Volume Up to stock recovery, and Volume Down to stock fastboot. The later both-volume-key check also passed and reached fastboot as designed.

# 2026-07-15 - V35 Volume-Up Recovery Route Passed

Status: Test B passed from supplied video/image; no next build started

Physical result:

```text
Volume Up held before power -> stock Android recovery
```

Video analysis:

- Duration: 40.875 seconds, 980 frames, 576x1024, approximately 23.976 fps.
- Innioasis logo is visible at `0.00 s`.
- Stock recovery red-triangle Android is visible by `2.73 s`.
- Recovery remains stable through the final sampled frame at `38.15 s`.
- A later long Power hold revealed the red `Android system recovery <` header.
- That header is the recovery text overlay/hidden-menu state, not a bootloader crash.

This proves active-low keypad matrix bit 1, held Volume Up, independently sets `g_boot_mode=2` and reaches stock `recovery.img`.

Evidence: `Progress logs/v35-physical-volume-up-recovery-video/`.

Next isolated test: use the pinhole reset to leave recovery, fully power off, then hold Volume Down before power. Expected result is stock fastboot / USB `VID_0BB4&PID_0C01`. Do not navigate recovery or select wipe/factory reset.

# 2026-07-15 - V35 No-Key Physical Test Passed

Status: Test A passed; diagnostic files captured; live LK/BOOTIMG match V35; waiting for isolated Volume Up test; no next build started

Physical result:

```text
no button held -> smooth stock Y2 UI boot
```

Evidence:

- Root ADB remained online as `uid=0(root)` in `u:r:init_shell:s0`; SELinux enforcing.
- V35 collector created all 19 session text files under `/data/local/tmp`.
- Both internal storage and SD card received all 19 mirrored files and the root marker.
- Files `01` through `18` are byte-identical across the persistent, internal, and SD copies.
- Summary differences are expected append-order evidence for successful storage copies.
- No diagnostic command failures or SELinux denials were found.
- Live LK prefix exactly matches V35 SHA-256 `E139FE31B37F102C3C3994F9A39E174679BD7123C7E0EBDE41E39AF0CD9CD641`.
- Live BOOTIMG prefix exactly matches V35 SHA-256 `9EFBB4671523E4C1046F3488DD949BF0B5B3E036B4B4AED3670F9F791D916CAC`.
- Remaining bytes in both partition slots are zero padding.
- Both exposed USB-storage volumes were unmounted after capture; root ADB remained online.
- Capture: `Progress logs/v35-physical-no-key-pass/`.

Next isolated test: cold boot with Volume Up held before power. Do not select any recovery wipe/factory-reset action. Report the exact screen/result before testing Volume Down again.

# 2026-07-15 - V34 Physical Route Passed; V35 Dual-Key Diagnostic Build Ready

Status: V34 physically proven; V35 built, structurally validated, and diagnostic collector dry-run on device

V34 physical result:

```text
no button held -> stock Y2 Android UI
Volume Down held before power -> stock LK fastboot
```

This proves the requested pre-Android primitive: LK reads a held power-on key and selects a different boot destination before Android runs.

Connected V34 inspection:

- Root ADB remains online on the normal route: `uid=0(root) gid=0(root) context=u:r:init_shell:s0`.
- SELinux remains enforcing.
- The live LK slot prefix exactly matches the V34 `lk.bin` SHA-256 `F52FBB107A54804FBC0D7D8A72DA6C3A16A71B7D72FCF4693370965E4C643856`.
- The remainder of the 384 KiB LK slot is zero padding.
- No V34/Rockbox marker files were present on either exposed storage volume.
- The marker absence is expected: the current system is stock `com.innioasis.y2`, no Rockbox/probe package is installed, and V34 had no marker writer.
- Both exposed storage volumes were unmounted after capture; ADB stayed online.
- Evidence: `Progress logs/v34-physical-pass/`.

V35 build:

- Builder: `00_tools/build_y2_v35_lk_dualkey_bootdiag.py`
- Artifact: `12_build_outputs/y2-v35-lk-dualkey-bootdiag.zip`
- SHA-256: `4F3041CAC00BEA08B3D98683F613F51F2CD1D2E94E0A82067B635391775E87DE`
- Validation: `12_build_outputs/y2-v35-lk-dualkey-bootdiag-validation.md`
- Detailed findings/test instructions: `00_project_docs/Y2_V34_PHYSICAL_PASS_AND_V35_TEST.md`

V35 LK route contract:

```text
no key      -> stock Android
Volume Down -> g_boot_mode=99 -> stock fastboot
Volume Up   -> g_boot_mode=2  -> stock recovery
both        -> Volume Down priority -> stock fastboot
```

The V35 LK patch is exactly 38 bytes at `0x1672..0x1697`, uses no code cave, and leaves LK size unchanged.

V35 also adds an init-level, no-APK diagnostic collector to the V33 root boot ramdisk. It writes 19 text files under `/data/local/tmp/Y2_V35_DEBUG/<session>/` and mirrors them to mounted internal/SD storage. The exact collector passed a physical dry run as root under SELinux enforcing.

V35 does not yet map the three outcomes to Rockbox, stock, and Boot Settings. It validates Volume Up and the second LK route before real payload integration. Boot-logo changes remain deferred; `logo.bin` is stock.

Flash constraint:

- SP Flash Tool `Download Only`.
- Select only `UBOOT`/`lk.bin` and `BOOTIMG`.
- Never use `Format All`.

# 2026-07-15 - V33 Root ADB Proven; V34 LK Volume-Down Route Built

Status: V33 physically proven; live boot chain backed up; stock fastboot route proven; V34 built and validated but not yet flashed

V33 physical result:

```text
adb devices -l
0123456789ABCDEF       device

adb shell id
uid=0(root) gid=0(root) context=u:r:init_shell:s0

adb root
adbd is already running as root

getenforce
Enforcing
```

The root daemon has uid/gid 0, the full capability mask, and SELinux remains enforcing. `kptr_restrict` was restored to its stock value of `2` after addressed symbol capture.

Live boot-chain backups:

- `Progress logs/v33-root-adb-online/live-bootchain/v33-bootimg-slot.bin`
  - 16 MiB partition slot
  - SHA-256 `C49FDA0A42869614FEDD467FC426B9B1495C08616CAE6531790635E2CC001A99`
- `Progress logs/v33-root-adb-online/live-bootchain/v33-lk-slot.bin`
  - 384 KiB partition slot
  - SHA-256 `F90386D286F98D447B5B0EA7E02CAFC3A76121C3818246F932949AB48F33BDB5`
- `Progress logs/v33-root-adb-online/live-bootchain/v33-mmcblk0boot0.bin`
  - 4 MiB eMMC boot region
  - SHA-256 `81764D412B2FEE5C409FEA82E4E36B5266534F6F06A519AFA20CB012949BDE8A`
- `Progress logs/v33-root-adb-online/live-bootchain/v33-mmcblk0boot1.bin`
  - 4 MiB eMMC boot region
  - SHA-256 `BB9F8DF61474D25E71FA00722318CD387396CA1736605E1248821CC0DE3D3AF8`

Comparison proved:

- The live `BOOTIMG` slot begins with the exact V33 `boot.img`; the remainder is zero padding.
- The live `LK` slot begins with the exact stock `lk.bin`; the remainder is zero padding.
- The exact stock preloader appears in eMMC boot0 at offset `0x800`.
- V33's BOOTIMG-only flash did not alter LK or preloader.

Button architecture:

- MTK matrix keypad exposes Volume Down at hardware slot 0 and Volume Up at slot 1.
- PMIC power is a separate key path.
- The eight front buttons are generated by an APT32F/SPT511x I2C touch-key controller at bus 0 address `0x51`, not by the MTK keypad matrix.
- The front-key Linux mapping is UP, ENTER, DOWN, PAGEDOWN, PLAYPAUSE, RIGHT, BACK, LEFT.
- LK support for front keys will require an APT32F I2C read/init port; it cannot be obtained by scanning extra MTK keypad bits.

Exact preloader key routine:

- `mtk_detect_key` starts at preloader file offset `0x5ebc`.
- It reads the halfword matrix bank beginning at physical address `0x10011004`.
- Matrix bits are active low.
- Its download-key helper checks hardware key IDs 1, 0, and 8.

Exact LK finding:

- Stock `boot_mode_select` starts near file offset `0x1620`.
- `MT65XX_FACTORY_KEY` and `MT65XX_BOOT_MENU_KEY` both print as zero.
- The stock `0x168e..0x1696` loop only calls `get_timer`; it never calls a key detector.
- LK strings for `mtk detect key function...` and `key %d is pressed` have zero executable xrefs.
- The corresponding LK key routine was optimized out or not linked. Extending the 50 ms loop could never make stock LK detect a held key.
- Analyzer output: `04_theme_analysis/v34_bootchain_key_analysis/`.

Non-flashing stock fastboot route test:

- `adb reboot bootloader` entered stock LK fastboot mode.
- The Y2 changed from normal composite `VID_0BB4&PID_0C03` to bootloader `VID_0BB4&PID_0C01`.
- Windows reported problem code 28 because no installed driver matches that PID.
- Repo `fastboot.exe` is current (`37.0.0-14910828`), but cannot claim the device until a matching WinUSB driver is installed.
- The distinct USB identity is sufficient as the first held-key route signal.

V34 build:

- Builder: `00_tools/build_y2_v34_lk_voldown_fastboot_probe.py`
- Artifact: `12_build_outputs/y2-v34-lk-voldown-fastboot-probe.zip`
- SHA-256: `68800DA945C3E6B02A8C3BC0B59756CFFD9C2675D047C1360094716EF01E818B`
- Validation: `12_build_outputs/y2-v34-lk-voldown-fastboot-probe-validation.md`
- Valid Y2 package shape: `True`
- Changed files: `lk.bin`, `boot.img`
- `boot.img` is the physically proven V33 root-ADB image.
- LK changes are confined to file offsets `0x1672..0x168d`; image size is unchanged.
- No code cave is used.
- Stock preloader is unchanged.

V34 route contract:

```text
no button -> untouched stock wait/charging path -> current Android/system payload
Volume Down held before power -> LK g_boot_mode=99 -> stock FASTBOOT path
```

V34 flash constraint:

- SP Flash Tool mode: `Download Only`.
- Select only `UBOOT`/`lk.bin` and `BOOTIMG`.
- Never use `Format All` or the Innioasis full-restore XML for this probe.
- Do not select system, recovery, preloader, partition tables, cache, or userdata.

Detailed findings: `00_project_docs/Y2_V33_ROOT_AND_V34_LK_FINDINGS.md`

# 2026-07-15 - V29 Firmware Debug Root Build

Status: built and package-shape validated

Artifacts:

- Flash package: `12_build_outputs/y2-rockbox-v29-firmware-debug-root.zip`
- SHA-256: `19E2CBF9163E5652DD924F382D1E0CDE3B860EEF9E0FEF5B5012069E10CE63F4`
- Build script: `00_tools/build_y2_v29_firmware_debug_root.py`
- Build note: `00_project_docs/Y2_ROCKBOX_V29_FIRMWARE_DEBUG_ROOT_BUILD.md`
- Reverse-engineering findings: `00_project_docs/Y2_V29_BOOTCHAIN_REVERSE_ENGINEERING_FINDINGS.md`
- Innioasis support request draft: `00_project_docs/INNIOASIS_SUPPORT_SOURCE_REQUEST_20260715.md`
- Validation report: `12_build_outputs/y2-rockbox-v29-firmware-debug-root-validation.md`

Intentional stock differences:

- `boot.img`
- `system.img`

Stock and unchanged:

- `preloader_eastaeon82_wet_kk.bin`
- `lk.bin`
- `MBR`, `EBR1`, `EBR2`
- `recovery.img`, `secro.img`, `logo.bin`
- `cache.img`, `userdata.img`
- `MT6582_Android_scatter.txt`

Boot image findings:

- Stock `boot.img` is standard Android boot image format.
- Ramdisk is wrapped in a 512-byte MediaTek `ROOTFS` header.
- The wrapped payload is gzip-compressed cpio.
- V29 firmware debug root patches `default.prop`:
  - `ro.secure=0`
  - `ro.debuggable=1`
  - `ro.adb.secure=0`
  - `persist.sys.usb.config=mass_storage,adb`

Validation:

- Package-shape validation passed.
- `--fail-on-critical-diff` fails because `boot.img` intentionally differs from stock. This is expected for this firmware-level debug build.

Reason:

- User clarified that the target is not Android-level boot capture.
- The desired architecture is `preloader or LK -> read held button -> choose Rockbox/stock/settings`.
- V28 rejected the code-cave/raw-MMIO strategy because it failed to power on normally.
- V29 firmware debug root keeps preloader and LK stock while trying to gain ADB/root-style diagnostics for the next selector build.

Next selector rule:

- Use V27's proven inline LK patch style or stock boot-mode routines.
- Do not use LK code caves.
- Do not read raw keypad MMIO from LK until the stock routine is mapped.
- Prefer consuming preloader-provided boot-mode state in LK before considering a preloader patch.

# 2026-07-15 - V26 Preloader/LK Static Key Analysis

Status: static analysis documented; no boot-chain binary patched or flashed

Artifacts:

- Analysis note: `00_project_docs/Y2_V26_PRELOADER_LK_KEY_ANALYSIS.md`
- Static report: `04_theme_analysis/v26_bootchain_key_analysis/y2_v26_bootchain_key_analysis.md`
- Static JSON: `04_theme_analysis/v26_bootchain_key_analysis/y2_v26_bootchain_key_analysis.json`
- Analyzer: `00_tools/y2_bootchain_key_analysis.py`

Findings:

- The first string-xref attempt was noisy because it decoded ASCII string tables as Thumb instructions.
- The analyzer now masks printable data and treats PC-relative `ldr` correctly by reading the loaded literal-pool word.
- Corrected scan found no clean direct literal-pool xrefs for the selected preloader keypad strings or LK boot-key strings.
- LK has real boot/profile code directly before the boot-mode strings, especially `0x27f2c` to `0x282a8`; `0x28260` is a small boot-mode selector candidate.

Decision:

- Next build should be a narrow LK marker/key-path probe.
- Keep stock preloader unchanged.
- Do not implement final Unlaunch-style routing until LK visibility for MENU/Centre/Left/Right/Play is proven.
- Preloader patching remains blocked until LK is disproven and restore is proven.

# 2026-07-15 - V26 Pre-Android Boot-Chain Probe Started

Status: preloader-level probe bundle built; physical USB-mode button matrix captured; no modified preloader flashed

Artifacts:

- Probe bundle: `12_build_outputs/y2-v26-preandroid-bootchain-probe/`
- Probe archive: `12_build_outputs/y2-v26-preandroid-bootchain-probe.zip`
- Probe archive SHA-256: `0F27C6561FA40DAAB136A9B4748E9FBC7BCA6C02770D92B102B6808567E64574`
- Build notes: `00_project_docs/Y2_ROCKBOX_V26_PREANDROID_BOOTCHAIN_BUILD.md`

Why:

- V25 proved Android-level boot-key capture is too late for held-at-power MENU/Centre detection.
- The next test must start at the pre-Android boot chain.

Findings from the V26 bundle:

- Stock preloader contains keypad/download-mode strings including `Enter mtk_kpd_gpio_set!`, `key %d is pressed`, and `download keys are pressed`.
- Stock LK contains `MT65XX_FACTORY_KEY`, `MT65XX_BOOT_MENU_KEY`, and boot-mode-selection strings.

Physical test focus:

1. With the Y2 powered off, hold each candidate button before connecting USB.
2. Record USB identity, COM port, screen behavior, whether Android boots, and whether storage mounts.
3. Compare MENU/Centre/Left/Right/Play against the known Volume Down BROM behavior.
4. Use the result to decide whether the first real patch target should be LK or preloader.

Physical results captured:

- Brief normal PreLoader VCOM `VID_0E8D&PID_2000`: no button, MENU, Left, Volume Down, Volume Up+Down, Centre+Volume Down, Centre+Volume Up, MENU+Volume Down, MENU+Centre, pinhole release after 2 seconds.
- No visible Y2 USB event: Centre, Right, Play, Volume Up, Pinhole, Pinhole+Volume Down.
- No current-session test reproduced BROM `VID_0E8D&PID_0003`, DA VCOM, recovery, or storage mounting.
- Pinhole appears to keep the Y2 off/reset while held; the screen lights only after release.

Interpretation:

- Early boot is affected by held button state before Android.
- Behaviour is keypad-matrix dependent rather than a simple one-button boot mode table.
- Move next to preloader/LK key analysis. Prefer LK if it can read the needed keys; treat preloader modification as higher risk and blocked until restore is proven.

# 2026-07-14 - V23 Boot Authority Build Completed

Status: built and offline-validated; ready for physical flash test

Artifacts:

- Flash package: `12_build_outputs/y2-rockbox-system-prototype-rom-v23-boot-authority.zip`
- Flash package SHA-256: `DBE7E7FB9BE24BC68C294CBB571F683882FBD2CF759791F4083E4A7F2BDBE09E`
- APK: `12_build_outputs/rockbox-android-y2-v23/rockbox-y2-v23-boot-authority.apk`
- APK SHA-256: `12F31F2AB3C2A29DDED98FB6DD3A6ED4304232B72A4CDA4E57222F524CD40230`
- Resource zip SHA-256: `47994B7606CAC4DF59E400604E2A7201EFBE20E50412B6303EB0927D62F219B1`
- Build notes: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V23_BOOT_AUTHORITY_BUILD.md`
- Validation report: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V23_BOOT_AUTHORITY_VALIDATION.md`

Docs:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V23_BOOT_AUTHORITY_PLAN.md`
- `00_project_docs/Y2_TARGET_BOOT_FLOW_SEQUENCE.md`

Validation passed:

- Y2 package shape valid.
- Resource zip contains MacClassic, MacClassic-Dark, iClassic, iClassic-MOD, PodOne, SNAZZ3, and PictureFlow.
- Injected `/app/Rockbox.apk` matches the V23 APK.
- 42 injected native libraries match the APK-extracted source libraries.
- `e2fsck` passed.
- Sparse `system.img` has `has_fill_chunks: false`.

Implemented:

- Boot Settings is the source of truth for boot routing.
- Replace `None` with `Default`, where `Default` resolves to the no-button action.
- Initial mapping is No button Rockbox, MENU Stock, Center Boot Settings, Left/Right/Play Default.
- Explicit Rockbox selection clears stale Stock block/lockout state.
- Stock selection blocks Rockbox until a later explicit Rockbox route, not for a fixed timer.
- Boot Settings `Save & Exit` saves and requests a reboot.
- Back with unsaved changes prompts for `Save & Exit` or `Cancel`.
- Rockbox-selected route aggressively reasserts Rockbox foreground after storage/USB/media interruptions.
- Use root/system-level control conservatively for Rockbox foregrounding only.
- Do not disable stock apps/services in V23.

Physical test focus:

1. No-button boot should reach Rockbox without a visible Y2 countdown screen.
2. MENU-held boot should stay in Stock and not reassert Rockbox.
3. Center-held boot should open Boot Settings.
4. Left/Right/Play should act as Default, matching no-button.
5. Boot Settings `Save & Exit` should save and reboot.
6. Back with unsaved Boot Settings changes should show a `Save & Exit` / `Cancel` prompt.
7. Rockbox-selected route should reassert foreground after USB/storage/media interruptions.
8. Stock-selected route should block Rockbox until a later explicit Rockbox route.

# 2026-07-14 - Target Boot Flow Clarified From User Answers

Status: target behavior documented; not yet implemented

Added:

- `00_project_docs/Y2_TARGET_BOOT_FLOW_SEQUENCE.md`

User intent captured:

- Boot Settings is the authority for all power-up routing.
- No normal boot-choice/countdown screen should appear in the final flow.
- Held buttons should be inferred as early as possible, ideally before Android visibly starts.
- Default mapping is No button Rockbox, MENU Stock, Center Boot Settings, Left/Right/Play Default.
- `Default` means "act like no button", not a fourth destination.
- Boot Settings is only reachable during power-up with the configured button hold.
- `Save & Exit` in Boot Settings saves changes and forces a restart.
- Rockbox-selected boots must keep Rockbox foregrounded after USB/storage/media interruptions.
- Stock-selected boots block Rockbox until the user manually selects Rockbox again, not for a fixed timer.
- Explicit Rockbox selection must clear any stale Stock lockout from a previous boot path.
- Root/system-level control should be used conservatively: launch and foreground Rockbox reliably, but do not disable stock services unless marker logs prove a specific stock process is the cause.

# 2026-07-14 - V22 Boot Reliability Build Completed

Status: built and offline-validated; ready for physical flash test

Artifacts:

- Flash package: `12_build_outputs/y2-rockbox-system-prototype-rom-v22-boot-reliability.zip`
- Flash package SHA-256: `01ED57C89309BD672133A3054D1895B10A25A77FEAD978F0FD21D20FB99EF7E0`
- APK: `12_build_outputs/rockbox-android-y2-v22/rockbox-y2-v22-boot-reliability.apk`
- APK SHA-256: `3650A50A0BF1A3B9D3373CC509C40E11BAE9462785FF72A738B3EAAD408857AA`
- Resource zip SHA-256: `C31A0896A148910F8E235EEE905E937409466CB53877A3400FADC18311A04B75`
- Build notes: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V22_BOOT_RELIABILITY_BUILD.md`
- Validation report: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V22_BOOT_RELIABILITY_VALIDATION.md`

Validation passed:

- Y2 package shape valid.
- Resource zip contains MacClassic, MacClassic-Dark, iClassic, iClassic-MOD, PodOne, SNAZZ3, and PictureFlow.
- Injected `/app/Rockbox.apk` matches the V22 APK.
- 42 injected native libraries match the APK-extracted source libraries.
- `e2fsck` passed.
- Sparse `system.img` has `has_fill_chunks: false`.

Implemented:

- Marker renamed to `y2_rockbox_v22_boot_reliability_marker.txt`.
- Config/resource version bumped to `22`.
- Added centralized `RockboxLaunchGuard`.
- Added `rockboxLaunchAllowed` and `stockLockoutUntilMs`.
- Stock, Boot Settings, and None actions now block Rockbox launch/reassert.
- Storage reassert, `RockboxActivity`, and `RockboxService` all check the guard.
- Boot Settings now edits No button, MENU, Center, Left, Right, and Play/Pause actions.
- Boot Settings Save/Cancel no longer launches Rockbox.
- `Y2 Switch To Stock` uses the same stock lockout.
- Generated default config selects the MacClassic WPS/backdrop/font/color set.
- Community themes remain packaged/selectable.

Physical test focus:

1. No-button boots Rockbox and lands at root/Shortcuts without a database prompt.
2. MENU/Stock remains stock for at least two minutes; Rockbox must not foreground.
3. Center opens Boot Settings; Save/Cancel must not launch Rockbox.
4. Boot Settings mappings are editable and persisted.
5. `Y2 Switch To Stock` from Rockbox stays stock and does not reassert Rockbox.

# 2026-07-14 - V21 Physical Video Review And V22 Boot Branch Planned

Status: V21 physically tested; V22 planning only

Added:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_PHYSICAL_FINDINGS_AND_V22_BOOT_PLAN.md`

Preserved V21 marker files:

- `Progress logs/y2_rockbox_v21_rollback_stability_marker_physical_root.txt`
- `Progress logs/y2_rockbox_v21_rollback_stability_marker_physical_app.txt`

Generated video review sheets:

- `12_build_outputs/v21_video_review/`

V21 physical result:

- Theme/resource packaging is fixed. The device has `MacClassic`, `MacClassic-Dark`, `iClassic`, `iClassic-MOD`, `SNAZZ3`, and `PodOne`.
- Resource extraction now skips correctly once V21 resources are current.
- Boot-key countdown is visible and marker-logged at about 10 seconds.
- Center-held opens Boot Settings.
- Database can complete after manual update.
- PictureFlow launches, but adjacent album art does not preload well.

V21 boot failures:

- MENU/Stock selection does not stay stock. Marker logs `action=stock`, but Rockbox still foregrounds later.
- Boot Settings Save & Exit returns to Rockbox and can trigger the database prompt.
- Stock media-scanner dialogs appear over the Y2 boot UI.
- Database prompt still appears when Rockbox is wrongly foregrounded during stock/settings paths.

V22 branch decision:

- Treat boot sequence, FM radio, and Bluetooth as separate branches.
- V22 should be boot-sequence/reliability only.
- Do not add new FM radio or Bluetooth behavior in V22.
- Use MacClassic or stock default as the default theme, while keeping community themes selectable.
- Centralize Rockbox launch ownership: Stock, Boot Settings, and None actions must block every Rockbox launch/reassert path.
- Keep Database/PictureFlow from auto-opening during boot.

# 2026-07-14 - V21 Rollback Stability Build Completed

Status: built and offline-validated; ready for physical flash test

Artifacts:

- Flash package: `12_build_outputs/y2-rockbox-system-prototype-rom-v21-rollback-stability.zip`
- Flash package SHA-256: `482DFB8D407F9D0BB726C14AC58FB6A145A9EA6B20DDAEE54F97BA2AD9702096`
- APK: `12_build_outputs/rockbox-android-y2-v21/rockbox-y2-v21-rollback-stability.apk`
- APK SHA-256: `72C3062342E195582368BDC72AA437F3E8DE11CC66EC6A59F622B91266663C91`
- Resource zip SHA-256: `A0ADB3B7B3F9DC06C58E62E848C826FC9E34B40A23DBDC40DFD8C6E1FDC5AD09`
- Build notes: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_BUILD.md`
- Validation report: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_VALIDATION.md`

Validation passed:

- Y2 package shape valid.
- Resource zip contains `iClassic-MOD`, `iClassic`, `PodOne`, `SNAZZ3`, and PictureFlow.
- Injected `/app/Rockbox.apk` matches the V21 APK.
- 42 injected native libraries match the APK-extracted source libraries.
- `e2fsck` passed.
- Sparse `system.img` has `has_fill_chunks: false`.

Physical test focus:

1. First boot should reach Rockbox without the database prompt taking over.
2. Default theme should be `iClassic-MOD`, not fallback/plain UI.
3. Theme browser should list `iClassic`, `iClassic-MOD`, `PodOne`, and `SNAZZ3`.
4. Boot-key screen should remain readable for about 10 seconds and show countdown.
5. MENU during boot-key screen should stay on stock.
6. Center during boot-key screen should open Boot Settings.
7. Rockbox should not reassert over boot-key capture or Boot Settings.
8. Resources should not re-extract every reboot once current.

# 2026-07-14 - V21 Rollback Stability Build Plan Ready

Status: planned only; do not build until user resumes

Added:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_BUILD_PLAN.md`

Use this as the starting point for the next build session. It defines:

- V21 marker/artifact/script names.
- Theme overlay requirements for `iClassic`, `iClassic-MOD`, `SNAZZ3`, and `PodOne`.
- Conservative default theme: `iClassic-MOD`.
- Boot-key behavior: no button Rockbox, MENU Stock, Center Boot Settings.
- Longer boot-key timeout: `8000-10000 ms`.
- Reassert guard while boot-key capture or Boot Settings is visible.
- Resource-cache fix using explicit required files.
- Required marker/debug log events for video correlation.
- Validation gates and physical test checklist.

Next work when resuming:

1. Read the V21 build plan and V20 physical findings doc.
2. Inspect current dirty worktree before editing.
3. Patch source for V21 versioning, theme defaults, boot-key timing, reassert guard, resource cache, shortcuts, and marker logging.
4. Create V21 build scripts from V20 scripts.
5. Build, validate, and document artifacts.

# 2026-07-14 - V21 Boot Flow And Logging Requirements Clarified

Status: planning only; do not build V21 yet

Updated:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_PHYSICAL_FINDINGS_AND_V21_PLAN.md`
- `00_project_docs/Y2_ROCKBOX_PATCH_PLAN.md`

Clarified desired V21 boot order:

- Android boot starts `Y2BootLaunchService`.
- Launch service opens a readable boot-key capture screen.
- No button boots Rockbox.
- MENU boots/returns to stock.
- Center opens Boot Settings.
- Storage/media reassert must not foreground Rockbox while boot-key capture or Boot Settings is visible.

Clarified firmware switching:

- Stock -> Rockbox: reboot with no button, or choose Rockbox on first-run chooser.
- Rockbox -> Stock: use `Y2 Switch To Stock`, or reboot and hold MENU during boot-key screen.
- Change defaults: reboot and hold Center during boot-key screen, or open `Y2 Boot Settings` from Rockbox.

Added V21 marker requirements:

- boot session IDs and elapsed timestamps
- boot-key countdown/key down/key up/action logs
- resource extraction skip/extract decision logs
- theme presence and active config logs
- database state and guard decision logs

User will film V21 boot so logs should be detailed enough to correlate with frames.

# 2026-07-14 - V20 Physical Test Failed; V21 Plan Added

Status: V20 physically tested; V21 planning only

User physically tested V20 and provided screenshots.

Preserved V20 marker files:

- `Progress logs/y2_rockbox_v20_fm_bt_boot_theme_marker_physical_root.txt`
- `Progress logs/y2_rockbox_v20_fm_bt_boot_theme_marker_physical_app.txt`

Added physical debrief and V21 plan:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_PHYSICAL_FINDINGS_AND_V21_PLAN.md`

V20 result:

- First boot reached Rockbox.
- First boot did not show the automatic database-not-ready prompt.
- Default Rockbox UI/theme was wrong: plain fallback styling, not PodOne/SNAZZ3/iClassic.
- `Settings -> Theme Settings -> Browse Themes` only showed stock/default themes.
- Reboot briefly showed the V20 boot-key screen, but it timed out to Rockbox too quickly to use.
- Reboot path still showed `Database is not ready, Update Now?`.
- Database later reached commit/update progress.

Marker interpretation:

- V20 only packaged `MacClassic.cfg` and `MacClassic-Dark.cfg`; `iClassic-MOD.cfg`, `iClassic.cfg`, `PodOne.cfg`, and `SNAZZ3.cfg` were absent.
- Generated V20 config did not set `wps`, `sbs`, `font`, `iconset`, or `backdrop`.
- Boot-key capture showed `no-button-timeout` with no keypress captured.
- Resource extraction still runs when `resourcesCurrent=true` because the arbitrary extraction sentinel is missing.

V21 direction:

- Re-package community themes instead of relying on manual USB drag/drop.
- Use `iClassic-MOD` as the conservative default, with `PodOne` and `SNAZZ3` selectable, unless V21 is explicitly a visual test.
- Increase boot-key timeout to around `8000-10000 ms`.
- Ignore storage reassert while the boot-key screen is active.
- Fix the resource-cache sentinel.
- Keep root/Shortcuts-first startup and avoid database-dependent auto-entry while tagcache is incomplete.

# 2026-07-14 - V20 FM Bluetooth Boot Theme Build Completed

Status: built and offline-validated; ready for physical flash test

Artifacts:

- Flash package: `12_build_outputs/y2-rockbox-system-prototype-rom-v20-fm-bt-boot-theme.zip`
- Flash package SHA-256: `A0AC33EBC3B1A53C12625649C9A4AD62ADBF1306F83556ECA54F6DA896A3807D`
- APK: `12_build_outputs/rockbox-android-y2-v20/rockbox-y2-v20-fm-bt-boot-theme.apk`
- APK SHA-256: `701CAD78DD5CF8EF2B1E010481C6CF08F6215F4901FA0DFF174CC0E9F7C2BC30`
- Build notes: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_FM_BT_BOOT_THEME_BUILD.md`
- Validation report: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_FM_BT_BOOT_THEME_VALIDATION.md`

Implemented:

- Preserved physical V19 marker files under `Progress logs`.
- Added Android-level V20 boot-key capture before applying the saved default.
- Default boot mapping is now: no button Rockbox, MENU stock, Centre Boot Settings, Left/Right/Play None.
- Added Rockbox external entries for Y2 Bluetooth Settings, Y2 FM Radio Probe, Y2 Boot Settings, and Y2 Switch To Stock.
- FM probe targets stock `com.innioasis.y1.fm.FMMainActivity` first, then MediaTek/Android fallbacks.
- Stock firmware evidence for FM exists: `fmradio.driver.enable=1`, stock FM activity/service, and FM classes/native references.
- V20 no longer embeds extra community themes; packaged resources contain only default `MacClassic` and `MacClassic-Dark`.
- Confirmed stock USB storage exposes `F:\.rockbox\themes`, so public theme installation can use drag/drop into `.rockbox`.

Validation:

- Rockbox Android build completed.
- Flash package generated successfully.
- Firmware validator reports valid Y2 package shape.
- `e2fsck -n -f` completed all five passes for `system.raw.img`.
- Sparse `system.img` has `has_fill_chunks: false`.
- Injected `/app/Rockbox.apk` dump matches the V20 APK.
- All 42 injected `/system/lib/*.so` dumps match the APK libraries.
- Resource zip has no `iClassic`, `PodOne`, or `SNAZZ3` extra theme hits.

Physical test request:

- Flash V20.
- Confirm no-button, MENU, and Centre boot behavior.
- Confirm Centre still reopens Boot Settings after Save & Exit.
- Test Bluetooth Settings launch and actual Bluetooth audio pairing/playback.
- Test FM Radio Probe launch and whether FM reception works.
- Test copying a theme into `F:\.rockbox` over stock USB storage and loading it after Rockbox reboot.
- Copy both V20 marker files after testing:
  - `F:\y2_rockbox_v20_fm_bt_boot_theme_marker.txt`
  - `F:\Android\data\org.rockbox\files\y2_rockbox_v20_fm_bt_boot_theme_marker.txt`

# 2026-07-14 - V19 Stability Build Completed

Status: built and offline-validated; ready for physical flash test

Artifacts:

- Flash package: `12_build_outputs/y2-rockbox-system-prototype-rom-v19-stability.zip`
- Flash package SHA-256: `8450ACFA66428EDB724C3F3BD21D10866104D93FD5C053C35B5952C762ECE8D0`
- APK: `12_build_outputs/rockbox-android-y2-v19/rockbox-y2-v19-stability.apk`
- APK SHA-256: `56AAEF54D4FE6EC03C55F7A3A78B273FDB0F95FA96AFE4405A9A4130F71BBE83`
- Build notes: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V19_STABILITY_BUILD.md`
- Validation report: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V19_STABILITY_VALIDATION.md`

Implemented:

- Marker renamed to `y2_rockbox_v19_stability_marker.txt`.
- Generated config version is now V19.
- V19 upgrades V18 Y2-generated configs but leaves non-generated user configs alone.
- Root menu order is now Shortcuts first, then Database, Now Playing, Files, Settings, Playlists, and System.
- Startup screen is now root instead of Database to avoid auto-triggering Rockbox's database-not-ready prompt.
- `iClassic-MOD` remains default because it fixed Now Playing artwork skew on V18.
- Generated shortcuts version is now V19 and upgrades only Y2-generated shortcuts.
- Generated shortcuts include PictureFlow, SD/Internal Music, playlist-menu entries, and Shuffle.
- Database and Shuffle Songs are not generated as shortcuts because Rockbox shortcuts cannot enter Database nodes.
- Storage reassert launches are skipped when Rockbox is already running with an attached activity.
- Duplicate reassert/launch requests inside 5 seconds are skipped and logged.
- Added `/.rockbox/y2_resource_version.txt` so resource extraction can be skipped after first V19 extraction.

Validation:

- Rockbox Android build completed.
- Flash package generated successfully.
- Firmware validator reports valid Y2 package shape.
- Changed files vs official stock: `system.img`.
- Changed critical files vs official stock: none.
- `e2fsck -n -f` passed for `system.raw.img`.
- Sparse `system.img` has `has_fill_chunks: false`.
- Injected `/app/Rockbox.apk` dump matches the V19 APK.
- All 42 injected `/system/lib/*.so` dumps match the APK libraries.
- `rockbox-full.zip` contains `iClassic-MOD`, original `iClassic`, and `pictureflow.rock`.

Physical test request:

- Flash V19.
- Confirm the Y2 chooser remains suppressed when Rockbox is default.
- Confirm startup no longer prompts `Database is not ready, update now?`.
- Confirm boot lands on root/Shortcuts rather than Database.
- Confirm PictureFlow and Now Playing art still work.
- Test manual Database initialization/use.
- Test center-click wake latency.
- Copy both V19 marker files after testing:
  - `F:\y2_rockbox_v19_stability_marker.txt`
  - `F:\Android\data\org.rockbox\files\y2_rockbox_v19_stability_marker.txt`

# 2026-07-14 - V20 Theme Candidates Captured

Status: planning only; no V20 build started

Added V20 theme planning doc:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_THEME_CANDIDATES.md`

User requested SNAZZ3 for build V20 reference:

- `https://github.com/y1-community/themes/tree/main/SNAZZ3_360p`
- Local path: `13_external_tools/y1-community-themes/SNAZZ3_360p/.rockbox`

SNAZZ3 is already present in the same local y1-community theme checkout used by earlier theme packaging. It should be packaged as a selectable V20 theme.

Found a better match for the requested iPod Video/5th gen-style full-width menu:

- Theme: `PodOne_360p`
- Remote: `https://github.com/y1-community/themes/tree/main/PodOne_360p`
- Local path: `13_external_tools/y1-community-themes/PodOne_360p/.rockbox`

Reasoning:

- `PodOne.sbs` uses full-width menu viewport `%Vi(-,0,43,480,313,-)`.
- `PodOne.wps` does not use album-art draw tags, so the default Now Playing screen is text/progress based.
- It avoids the iClassic-MOD split menu/right-art panel that resembles later iPod Classic firmware.
- SNAZZ3 remains useful as a selectable theme, but its SBS menu viewport is centered/narrower and its WPS uses album art.

V20 packaging direction:

- Package original `iClassic`, `iClassic-MOD`, requested `SNAZZ3`, and recommended `PodOne`.
- Use `PodOne` as the first V20 default theme candidate for the full-width/no-current-art layout test.

# 2026-07-14 - V18 Physical Test Debrief And V19 Plan Captured

Status: V18 physically tested; V19 planning only; do not build V19 yet

User physically tested V18:

- Boot behavior now works: remembered/default Rockbox boot suppresses the repeated chooser.
- Startup now shows an annoying `Database is not ready, update now?` prompt.
- PictureFlow works after external album art was fixed/provided.
- Some album art is still corrupt/malformed in the library and will be fixed separately.
- `iClassic-MOD` fixed the skewed Now Playing album art.
- Database can pause/fail and force a reboot when first started.
- Declining the boot-time database prompt, entering PictureFlow, then returning to Database can make Database work.
- Database album sorting still shows current Now Playing art on the right rather than highlighted-album art.
- Now Playing from the main menu, then Back, returns to the root of Database.
- PictureFlow works but user would prefer it under Database if practical.
- Center-click wake still works but takes several seconds.

Copied V18 marker files into repo:

- `Progress logs/y2_rockbox_v18_database_boot_marker_physical_root.txt`
- `Progress logs/y2_rockbox_v18_database_boot_marker_physical_app.txt`

Marker interpretation:

- V18 persisted `default=rockbox selected=rockbox` and later skipped the chooser correctly.
- V18 config, shortcuts, PictureFlow assets, `iClassic-MOD`, and original iClassic assets are present.
- Database initially showed missing `database_idx.tcd` with growing `database_tmp.tcd`.
- Later marker lines show `database_idx.tcd` and most `database_*.tcd` files present, with `database_tmp.tcd` reduced to 12 bytes.
- The marker shows repeated storage/boot reassert launches and repeated resource extraction, which should be reduced in V19.

V19 plan document:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_PHYSICAL_FINDINGS_AND_V19_PLAN.md`

V19 should focus on startup/database stability, launch debounce, resource-extraction caching, Shortcuts-first layout, and wake timing diagnostics. Do not start the build until this plan is reviewed.

# 2026-07-14 - V18 Database Boot Build Completed

Status: built and offline-validated

Artifacts:

- Flash package: `12_build_outputs/y2-rockbox-system-prototype-rom-v18-database-boot.zip`
- Flash package SHA-256: `A45AC2BD9EF6C359BF54751F1B44D743C7DBE212DA9A2A197C3D83C64DAC5D7F`
- APK: `12_build_outputs/rockbox-android-y2-v18/rockbox-y2-v18-database-boot.apk`
- APK SHA-256: `fbeee6c00e4871261bc5199897c5b154c4143c2b928d9f25a0a0c5f3debdd2f8`
- Build notes: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_DATABASE_BOOT_BUILD.md`
- Validation report: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_DATABASE_BOOT_VALIDATION.md`

Implemented:

- Marker renamed to `y2_rockbox_v18_database_boot_marker.txt`.
- Normal reboot no longer resets the selected UI to `unset`.
- Selecting Rockbox or Stock now persists that choice as the boot default.
- V17 selected state is migrated into the persistent default when possible.
- Boot chooser is suppressed on normal remembered/default boot.
- Boot dispatch delay reduced to about 2 seconds.
- User-facing `Ask every boot` option removed from Boot Settings.
- Generated config is now V18, Database-first, Shortcuts-visible, and uses `iClassic-MOD` by default.
- V18 writes generated shortcuts only if `/.rockbox/shortcuts.txt` does not already exist.
- Square Reworked iClassic and original iClassic are both packaged.
- Marker diagnostics now log storage, database files, PictureFlow files, and theme files before native startup.

Validation:

- Rockbox Android build completed.
- Flash package generated successfully.
- `e2fsck -n -f` passed for `system.raw.img`.
- Sparse `system.img` has `has_fill_chunks: false`.
- Firmware validator reports valid Y2 package shape.
- Injected `/app/Rockbox.apk` and all injected `/system/lib/*.so` dumps match source hashes.
- Direct comparison against the proven no-fill base package shows preloader, MBR/EBR, LK, boot, recovery, secro, logo, cache, and userdata are unchanged; only `system.img` is intentionally modified.

Important boundary:

- V18 does not implement true held-button-at-power-on chooser behavior. It is still Android-level boot management. It suppresses the Y2 boot screen during normal remembered/default boot, but a real held-button-only selector remains a later boot/input-layer task.

Physical test request:

- After flashing, copy both V18 marker files:
  - `F:\y2_rockbox_v18_database_boot_marker.txt`
  - `F:\Android\data\org.rockbox\files\y2_rockbox_v18_database_boot_marker.txt`
- Confirm first selection is remembered across reboot.
- Confirm whether Database completes, whether `database_tmp.tcd` remains, and whether `iClassic-MOD` fixes Now Playing artwork skew.

# 2026-07-14 - Square Reworked iClassic Theme Reviewed For V18

Status: planning only; no build started

User suggested:

- `https://github.com/y1-community/themes/tree/main/iClassic_Square_Reworked_360p`

The theme already exists in the local y1-community themes checkout:

- `13_external_tools/y1-community-themes/iClassic_Square_Reworked_360p/.rockbox`

Findings:

- Theme config is `iClassic-MOD.cfg`, with WPS/SBS/FMS files named `iClassic-MOD.*`.
- The Now Playing WPS album-art viewport is square: `%Cl(4,6,207,207,c,c)`.
- The current V17 iClassic WPS also uses a square `207x207` album-art viewport, so this is not a guaranteed fix by dimensions alone.
- The reworked WPS draws `%Cd` without the current conditional frame overlay, and the SBS includes a larger square-art treatment `%Cl(0,0,360,360,c,c)`.
- V18 should package this theme as an additional selectable theme and use it as the default test theme to see whether it fixes the skewed artwork on-device.
- Keep the original iClassic theme packaged so the user can switch back.

# 2026-07-14 - V17 Marker Files Read And V18 Scope Updated

Status: planning only; do not build V18 yet

Connected Y2 storage exposed the V17 marker files:

- `F:\y2_rockbox_v17_playback_menu_marker.txt`
- `F:\Android\data\org.rockbox\files\y2_rockbox_v17_playback_menu_marker.txt`

Copied into repo:

- `Progress logs/y2_rockbox_v17_playback_menu_marker_physical_root.txt`
- `Progress logs/y2_rockbox_v17_playback_menu_marker_physical_app.txt`

Marker interpretation:

- V17 successfully loads Rockbox libraries, extracts resources, enters native main, and creates a correct 480x360 framebuffer.
- No Java uncaught exception or codec/library failure appears in the marker.
- Storage reassert works while `selected=rockbox`.
- The annoying reboot behavior is explained: `BOOT_COMPLETED` resets the session to `selected=unset`, then `default=ask` launches the boot chooser over already-running Rockbox about 5 seconds later.
- V18 should persist the user's UI choice and suppress the chooser during normal remembered/default boot.
- The desired held-button-at-power-on chooser remains a boot-layer goal; V18 should stay Android-level and stop showing the chooser unless explicitly needed.

Device storage findings:

- Database files exist under `F:\.rockbox`, including `database_idx.tcd`.
- `database_tmp.tcd` also remains, so database completion/failure needs better diagnostics in V18.
- V17 config already set Database-first behavior and scan paths.
- PictureFlow is already packaged on-device at `F:\.rockbox\rocks\demos\pictureflow.rock`.
- No external `folder.jpg`, `cover.jpg`, JPEG, or BMP cover files were found outside `.rockbox` on the exposed volumes, so PictureFlow needs an album-art extraction/conversion path for embedded-art-only libraries.

Updated planning doc:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V17_PHYSICAL_FINDINGS_AND_NEXT_PLAN.md`

# 2026-07-14 - V17 Physical Findings Captured And Next Build Plan Drafted

Status: planning only; do not build until V17 marker files and manual database-rescan result are available

User physically tested V17:

- V17 flashed and booted.
- Stock UI is still visible before the Y2/Rockbox boot screen.
- Music plays from Files.
- File-browser navigation is frustrating because Back/Menu walks up to SD root and storage selection while trying to browse artists/albums.
- Database appears not to load properly while initializing; user is manually scanning from settings.
- Now Playing opens the current track, but Back returns through the previous file-tree context rather than the menu that launched Now Playing.
- Center click wakes the device, but slowly.
- Now Playing album art is skewed.
- There is no cover-flow/artwork-flow album browser yet.
- The all-songs / shuffle-all path is not obvious.

Research and planning doc added:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V17_PHYSICAL_FINDINGS_AND_NEXT_PLAN.md`

Key findings:

- Rockbox already has a cover-flow-like plugin named PictureFlow.
- PictureFlow depends on a working Database and external album-art files; it does not support embedded album art.
- Rockbox has a documented Database-menu `Shuffle Songs` shortcut for all-track shuffle once the database is usable.
- The next build should prioritize Database reliability, a visible Shuffle Songs route, PictureFlow packaging/shortcutting, WPS album-art geometry, and Now Playing Back behavior.

# 2026-07-14 - V16 iClassic Sticky Prototype Built

Status: V16 built and validated offline; not physically flashed yet

User requested V16 build after V15 physical test.

New V16 requirements captured:

- Rockbox should look and feel closer to iPod Classic/Y1 Rockbox, using the downloaded `iClassic_v1.2_360p` theme.
- The user must still be able to select themes inside Rockbox.
- Rockbox should be the only visible firmware after the user selects Rockbox, until power-off or restart.
- The no-button boot default should become configurable: ask every boot, Rockbox by default, or stock by default.
- Later goal: hold center at power-on to open boot settings and configure held-button boot mappings.
- User reported music playback fails by skipping through songs.
- User reported the current UI feels like a file manager/settings surface rather than a DAP music interface.

Research findings added to the V16 plan:

- Rockbox's iPod-style main menu is Recent Bookmarks, Files, Database, Now Playing/Resume Playback, Settings, Recording, Playlist, Plugins, System, and Quick Screen.
- The Rockbox Database browser is the closest built-in DAP-like music UI; Files is intentionally a filesystem browser.
- Themes are managed by installed `.cfg` files under `/.rockbox/themes` and selected through Settings -> Theme Settings -> Browse Themes.
- Rockbox Utility has a theme installation/browser path, but V16 packages the theme into the firmware resource payload for first boot.

Code/build changes now in progress:

- Marker renamed to `y2_rockbox_v16_iclassic_sticky_marker.txt`.
- Added `Y2BootState`, `Y2BootSettingsActivity`, and `Y2StorageReceiver`.
- Boot dispatch reduced from 60 seconds to 5 seconds.
- Boot chooser now has Rockbox, Stock, and Boot Settings.
- USB storage remount/scanner events reassert Rockbox when the current boot session selected Rockbox.
- Default generated config now targets iClassic and Database-first behavior.
- V16 APK build script overlays the downloaded iClassic `.rockbox` subtree into `rockbox-full.zip`.
- V16 system-image build script extracts all APK `lib/armeabi/*.so` files into `/system/lib`, which should address the playback skip caused by missing codec shared libraries.

Artifacts:

- Flash package:
  - `12_build_outputs/y2-rockbox-system-prototype-rom-v16-iclassic-sticky.zip`
  - SHA-256: `C50F76A84C2A886AA061665A6290810BFCFFBA5F48D6BA4C307A943CEC5DBD46`
- APK:
  - `12_build_outputs/rockbox-android-y2-v16/rockbox-y2-v16-iclassic-sticky.apk`
  - SHA-256: `F0A2B2A253B538E5D02CDA4FBB2CEAA591FCEA17A1AD228CA7083E1E2B1838E8`
- Rockbox resource zip:
  - `12_build_outputs/rockbox-android-y2-v16/rockbox-y2-v16-iclassic-sticky-full.zip`
  - SHA-256: `D99A47894BEA6DEA5527A6C758B1F34538425E27F3AADBE7B28DBA25814ED574`

Validation:

- Added build note:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V16_ICLASSIC_STICKY_BUILD.md`
- Added validation report:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V16_ICLASSIC_STICKY_VALIDATION.md`
- Validator result:
  - valid Y2 package shape: true
  - Y2 SP Flash config matches expected full-restore plan: true
  - changed files vs official: `system.img`
  - changed critical files vs official: none
- V16 `system.img` SHA-256:
  - `FC9647D4AAD7CFCB2AB8B7A0AEEE587D4F02D99F863855CC0DEB82E0BA93E250`
- Sparse check reported `has_fill_chunks: false`.
- `e2fsck -n -f` passed on the modified raw system image.
- Dumped `/app/Rockbox.apk` and all 43 Rockbox `/system/lib/*.so` files from the raw system image matched the source APK/library hashes.

Important limitation:

- V16 is still Android-level boot management from `system.img`. True power-on held-button mapping requires earlier boot-stage work and remains a later, riskier phase after playback and stock/Rockbox defaults are stable.

# 2026-07-14 - V15 Physical Findings Captured And V16 Plan Added

Status: V16 is planned only; do not build until user explicitly asks

Theme update after initial V16 plan:

- Downloaded the requested 360p Rockbox theme from:
  - `https://github.com/y1-community/themes/tree/main/iClassic_v1.2_360p/.rockbox`
- Local checkout:
  - `13_external_tools/y1-community-themes`
- Theme path:
  - `13_external_tools/y1-community-themes/iClassic_v1.2_360p/.rockbox`
- Source commit:
  - `b026e4e55889800bd742dbae85f298698ab702f1`
- V16 plan now says to wrap Rockbox in this iClassic theme by packaging the complete theme `.rockbox` subtree into the Rockbox resource payload and setting `iClassic.cfg`/WPS/SBS/assets as the default first-launch config.
- Theme header says it is CC-BY-SA 3.0 and requires attribution if modified/derived:
  - `Modified/Derived from iClassic theme for iPod Video (CC-BY-SA 3.0) by Humberto Santana`

User physically tested V15:

- V15 flashed successfully.
- Device booted into Rockbox.
- Android-level dual boot choice worked.
- Readability was much improved with the V15 high-contrast/32-point-font config.
- After disconnecting USB storage mode, the visible UI returned to stock firmware/launcher.
- User expects that after choosing Rockbox, only Rockbox should be visible until power-off/restart.
- User noted Rockbox did not show stock-style categories such as Music, Videos, Audiobooks, and Podcasts; it looked more like settings/file-manager surfaces.

Mounted-media findings:

- Found V15 marker files on internal storage:
  - `F:\y2_rockbox_v15_readable_dualboot_marker.txt`
  - `F:\Android\data\org.rockbox\files\y2_rockbox_v15_readable_dualboot_marker.txt`
- Searched internal storage and SD card for screenshots.
- No user screenshots were found in visible storage; only bundled theme/Rockbox assets were present.

V15 marker result:

- `Y2BootReceiver` received `BOOT_COMPLETED`.
- `Y2BootLaunchService` waited about 60 seconds and launched `Y2BootChoiceActivity`.
- User selected Rockbox from the dialog.
- `RockboxService:System.loadLibrary rockbox success`.
- `RockboxService:extract complete`.
- `RockboxService:native main begin`.
- `RockboxFramebuffer:firstUpdate mode=full native=480x360 surface=480x360 bitmap=480x360 dst=0,0-480,360`.
- Later marker lines show `RockboxActivity:onPause` and `RockboxActivity:onStop`.
- No uncaught Java exception was recorded.

Interpretation:

- V15 successfully runs native Rockbox with a readable 480x360 framebuffer.
- Returning to stock after USB disconnect looks like Android Activity/task lifecycle behavior, not a native crash.
- V15 does not persist "Rockbox selected for this boot session", so no code reasserts Rockbox after USB/storage mode interrupts it.
- Rockbox's default menu model is not the Y2 stock launcher category model. A stock-style category UI would require explicit Rockbox UI/menu work; V16 should focus on stickiness and useful startup/browser defaults first.

Added planning doc:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V16_PLAN.md`

V16 plan summary:

- Shorten `Y2BootLaunchService.LAUNCH_DELAY_MS` from `60000L` to about `5000L`.
- Add a boot-session Rockbox/Stock selection state.
- When Rockbox was selected, relaunch/foreground `RockboxActivity` after USB storage remount/disconnect instead of leaving stock visible.
- Add marker logging for storage broadcasts, selected firmware state, service existence, and Rockbox Activity pause/stop/resume.
- Preserve V15 readability defaults.
- Consider starting Rockbox in a useful Files/Music location or adjusting root menu order, but do not promise stock-style categories in V16.

# 2026-07-14 - V15 Readable Dual-Boot Prototype Built And Validated

Status: V15 is the next flash candidate

V14 physical result:

- User flashed `12_build_outputs/y2-rockbox-system-prototype-rom-v14-landscape.zip`.
- Rockbox launched and looked stable enough to browse, but text/theme readability was poor.
- Browsing to the `Music` folder showed the extraction/loading bar behavior and later returned to stock/launcher flow.
- Marker files were preserved:
  - `Progress logs/y2_rockbox_v14_landscape_marker_physical_root.txt`
  - `Progress logs/y2_rockbox_v14_landscape_marker_physical_app.txt`

V14 marker result:

- `System.loadLibrary rockbox success`
- `extract complete`
- `native main begin`
- `RockboxFramebuffer:constructed displayMetrics=480x360 densityDpi=160 density=1.0`
- `RockboxFramebuffer:surfaceChanged format=4 surface=480x360 native=480x360 dst=0,0-480,360`
- `RockboxFramebuffer:firstUpdate mode=rect 0,0-480,360 native=480x360 surface=480x360 bitmap=480x360 dst=0,0-480,360`
- No uncaught Java exception was recorded.

Interpretation:

- V14 fixed the V13 display geometry/orientation problem.
- The unreadable UI came from the default 24-point MacClassic config, not from the framebuffer path.
- The loading bar was Rockbox resource extraction/progress, made worse by marker spam and by using the smaller resource set/config.
- True pre-Android dual boot is not available from a `system.img`-only change. V15 implements an Android-level choice screen after stock boot instead.

V15 changes:

- Added `Y2BootChoiceActivity`, launched after the existing boot delay.
- Choice screen launches Rockbox on button/dialog selection or returns to stock on timeout/cancel/back.
- Rebuilt resources with `make fullzip` so the larger font is included.
- Changed default config to a high-contrast, no-backdrop, 32-point-font layout.
- Suppressed repetitive extraction progress marker lines.
- Preserved the 480x360 landscape framebuffer path.

Artifacts:

- Flash-ready package:
  - `12_build_outputs/y2-rockbox-system-prototype-rom-v15-readable-dualboot.zip`
  - SHA-256: `7D471D67A85C5A89AD7758F3DD88804D30AB5D0605D1EF8B5B8FEEAD559CB021`
- APK:
  - `12_build_outputs/rockbox-android-y2-v15/rockbox-y2-v15-readable-dualboot.apk`
  - SHA-256: `0DD977A4DA902F7AA1EC3A5595C9AF99D382940BF448A513B8AD8BD8E33F9499`
- Rockbox resource zip:
  - `12_build_outputs/rockbox-android-y2-v15/rockbox-y2-v15-readable-dualboot.zip`
  - SHA-256: `358C3A5CD8C7DED3F3260CFC90BE6056F35427F8BCA74D2AD05D9883DFE378F3`

Validation:

- Added build note:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V15_READABLE_DUALBOOT_BUILD.md`
- Added validation report:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V15_READABLE_DUALBOOT_VALIDATION.md`
- Validator result:
  - valid Y2 package shape: true
  - Y2 SP Flash config matches expected full-restore plan: true
  - changed files vs official: `system.img`
  - changed critical files vs official: none
- V15 `system.img` SHA-256:
  - `E4FB90A722D2FEEDED8798D065BC2DEEF209907B9B92826FA196A9973873D78E`
- Sparse check reported `has_fill_chunks: false`.
- `e2fsck -n -f` passed on the modified raw system image.
- Dumped `/app/Rockbox.apk`, `/lib/librockbox.so`, and `/lib/libmisc.so` from the raw system image matched the source APK/library hashes.

Next physical test:

- Flash V15.
- Let the boot choice timeout once and confirm stock UI remains usable.
- Reboot, choose Rockbox, and check readability.
- Browse into `Music` and note whether Rockbox stays open, returns to stock, or shows an Android crash.
- Preserve:
  - `F:\y2_rockbox_v15_readable_dualboot_marker.txt`
  - `F:\Android\data\org.rockbox\files\y2_rockbox_v15_readable_dualboot_marker.txt`

# 2026-07-14 - V14 Landscape Stability Prototype Built And Validated

Status: V14 is the next flash candidate

V13 physical result:

- User flashed `12_build_outputs/y2-rockbox-system-prototype-rom-v13-display.zip`.
- Device booted to stock UI, then Rockbox auto-launched.
- Rockbox forced the display sideways; after Rockbox crashed, the stock UI also remained sideways.
- Android reported `Unfortunately, Rockbox has stopped`.
- Marker files were preserved:
  - `Progress logs/y2_rockbox_v13_display_marker_physical_root.txt`
  - `Progress logs/y2_rockbox_v13_display_marker_physical_app.txt`

V13 marker result:

- External storage was mounted, but `.rockbox` did not exist before extraction.
- Rockbox started anyway after the old 10-second `.rockbox` wait.
- `System.loadLibrary rockbox success`
- `extract complete`
- `native main begin`
- `RockboxFramebuffer:constructed displayMetrics=360x480 densityDpi=160 density=1.0`
- `RockboxFramebuffer:surfaceChanged format=4 surface=360x480 native=320x480 dst=20,0-340,480`
- No `RockboxFramebuffer:firstUpdate` line was captured before process death.

Interpretation:

- V13's forced portrait orientation caused the device-wide sideways display state.
- V13's 320x480 native framebuffer conflicted with the existing default config viewport `468x354`, which is too wide for a 320-pixel framebuffer and is a credible native-start crash cause.
- The `.rockbox` pre-check was misleading because resources can be extracted into `.rockbox`; its absence before extraction should not force a failure or long delay.

V14 changes:

- Restored Android activity orientation to landscape.
- Rebuilt Rockbox Android target 201 as 480x360.
- Updated `RockboxFramebuffer` constants to 480x360 while keeping the V13 scale/center draw path.
- Changed marker filename to `y2_rockbox_v14_landscape_marker.txt`.
- Replaced the `.rockbox` startup wait with a mounted/readable/writable external-storage gate.
- If storage is unavailable after the wait, V14 logs and exits instead of starting native code.

Artifacts:

- Flash-ready package:
  - `12_build_outputs/y2-rockbox-system-prototype-rom-v14-landscape.zip`
  - SHA-256: `FEAFC0A013402EE9F6B8B4131FE4DD7C5A286AFCFDB699F11F71DA900BA055EC`
- APK:
  - `12_build_outputs/rockbox-android-y2-v14/rockbox-y2-v14-landscape.apk`
  - SHA-256: `57513449A2B9B884D0E1551097E97C9D36D486966DC4627A787F4A0D99D9F273`
- Rockbox resource zip:
  - `12_build_outputs/rockbox-android-y2-v14/rockbox-y2-v14-landscape.zip`
  - SHA-256: `42E8DADF0ABBE6DC3FE37B9A8A9A11E3A60E9ED032CB1F0EFCF3E5C87BFFD474`

Validation:

- Added build note:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V14_LANDSCAPE_BUILD.md`
- Added validation report:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V14_LANDSCAPE_VALIDATION.md`
- Validator result:
  - valid Y2 package shape: true
  - Y2 SP Flash config matches expected full-restore plan: true
  - changed files vs official: `system.img`
  - changed critical files vs official: none
- V14 `system.img` SHA-256:
  - `FB176E566846310B9F1CA46960B3D91B3C963E2F70456FFE68E33A8F32FF3423`
- Sparse check reported `has_fill_chunks: false`.
- `e2fsck -n -f` passed on the modified raw system image.
- Dumped `/app/Rockbox.apk`, `/lib/librockbox.so`, and `/lib/libmisc.so` from the raw system image matched the source APK/library hashes.
- `aapt dump xmltree` reports `screenOrientation=0`, Android's landscape constant.

Next physical test:

- Flash V14, then after launch connect USB storage and preserve:
  - `F:\y2_rockbox_v14_landscape_marker.txt`
  - `F:\Android\data\org.rockbox\files\y2_rockbox_v14_landscape_marker.txt`
- Expected first pass condition: stock UI is not left sideways after Rockbox launch/crash.
- If readable, begin key/storage/audio testing.

# 2026-07-14 - V13 Display Prototype Built And Validated

Status: physically failed; superseded by V14 landscape build

V12 physical result:

- User flashed `12_build_outputs/y2-rockbox-system-prototype-rom-v12-system-libs.zip`.
- Rockbox auto-launched and drew visible output, but the display showed a repeated striped/grid pattern rather than a readable UI.
- Marker files were preserved:
  - `Progress logs/y2_rockbox_v12_launch_marker_physical_display_corrupt_root.txt`
  - `Progress logs/y2_rockbox_v12_launch_marker_physical_display_corrupt_app.txt`

V12 marker result:

- `RockboxService:System.loadLibrary rockbox success`
- `RockboxService:extract complete`
- `RockboxService:writing default config path=/storage/sdcard0/.rockbox/config.cfg`
- `RockboxService:native main begin`
- `RockboxActivity:framebuffer attached before native main display`

Interpretation:

- The V11 native-library blocker is fixed.
- The next blocker is display integration, most likely a native framebuffer size/orientation mismatch with the Android surface.

V13 changes:

- Rebuilt Rockbox Android target 201 as 320x480 portrait.
- Changed marker filename to `y2_rockbox_v13_display_marker.txt`.
- Updated `RockboxFramebuffer` to use a fixed 320x480 RGB565 source bitmap and scale/center it into the Android surface.
- Added marker logging for display metrics, surface size, destination rectangle, and first framebuffer update.

Artifacts:

- Flash-ready package:
  - `12_build_outputs/y2-rockbox-system-prototype-rom-v13-display.zip`
  - SHA-256: `80C88C1FF7772AC604C33F7F3D637D595FB67D4A13CE0322A54DC4E2BC11F32B`
- APK:
  - `12_build_outputs/rockbox-android-y2-v13/rockbox-y2-v13-display.apk`
  - SHA-256: `7C52CA81037E85264ACFDA4D9F9DF6A6D09B1D14D1371E02ACE56A91580428D2`
- Rockbox resource zip:
  - `12_build_outputs/rockbox-android-y2-v13/rockbox-y2-v13-display.zip`
  - SHA-256: `CE338ED3ECB1B5028C459D594BB4A376CAA83BD444D6F69AC2AD0223DCEC6817`

Validation:

- Added build note:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V13_DISPLAY_BUILD.md`
- Added validation report:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V13_DISPLAY_VALIDATION.md`
- Validator result:
  - valid Y2 package shape: true
  - Y2 SP Flash config matches expected full-restore plan: true
  - changed files vs official: `system.img`
  - changed critical files vs official: none
- V13 `system.img` SHA-256:
  - `80F266928042C7A77B59FAA261ABFBF9B8F41BAB668C08FF746DBFAB6A87E0CD`
- Sparse check reported `has_fill_chunks: false`.
- `e2fsck -n -f` passed on the modified raw system image.
- Dumped `/app/Rockbox.apk`, `/lib/librockbox.so`, and `/lib/libmisc.so` from the raw system image matched the source APK/library hashes.

Next physical test:

- Flash V13, then after launch connect USB storage and preserve:
  - `F:\y2_rockbox_v13_display_marker.txt`
  - `F:\Android\data\org.rockbox\files\y2_rockbox_v13_display_marker.txt`
- Expected first pass condition: readable Rockbox UI.
- If readable, begin key/storage/audio testing.

# 2026-07-14 - V12 System-Library Rockbox Package Built And Validated

Status: physically passed native-library load; superseded by V13 display build

Purpose:

- Fix the V11 blocker where Android launched Rockbox but `System.loadLibrary("rockbox")` failed because `/system/app/Rockbox.apk` did not make `librockbox.so` visible to the Android 4.4 system-app loader.

V12 changes:

- Rebuilt the Rockbox APK with V12 marker naming:
  - `y2_rockbox_v12_launch_marker.txt`
- Preserved V11 marker instrumentation.
- Patched `RockboxService` to fall back to `/system/lib/libmisc.so` for Rockbox resource extraction when `/data/data/org.rockbox/lib/libmisc.so` is absent.
- Built a new firmware package that injects:
  - `/app/Rockbox.apk`
  - `/lib/librockbox.so`
  - `/lib/libmisc.so`
- Did not copy all APK native libraries, keeping the system change surface narrow.

Artifacts:

- Flash-ready package:
  - `12_build_outputs/y2-rockbox-system-prototype-rom-v12-system-libs.zip`
  - SHA-256: `F23A1578015375911F58C3DD789F93E79A6AC68D364632D6F9417746AA11B3CE`
- APK:
  - `12_build_outputs/rockbox-android-y2-v12/rockbox-y2-v12-system-libs.apk`
  - SHA-256: `1DA438BBD74ED36132B99C8465130D642EFC89042ACC55B6BB292022F0E0C9CC`
- Rockbox resource zip:
  - `12_build_outputs/rockbox-android-y2-v12/rockbox-y2-v12-system-libs.zip`
  - SHA-256: `E32FED89920D7077869B439F4D0235F79D2AAEDD51E5947261E5F7FE63672FDF`

Validation:

- Added build note:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V12_SYSTEM_LIBS_BUILD.md`
- Added validation report:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V12_SYSTEM_LIBS_VALIDATION.md`
- Validator result:
  - valid Y2 package shape: true
  - Y2 SP Flash config matches expected full-restore plan: true
  - changed files vs official: `system.img`
  - changed critical files vs official: none
- V12 `system.img` SHA-256:
  - `BCB4A27D7797DE14BE9AC6CFEECD4578800C56C9AC3C61CE64A322EFA6F94895`
- Sparse check reported `has_fill_chunks: false`.
- `e2fsck -n -f` passed on the modified raw system image.
- Dumped `/app/Rockbox.apk`, `/lib/librockbox.so`, and `/lib/libmisc.so` from the raw system image matched the source APK/library hashes.

Next physical test:

- Flash V12, then after the launch/crash or successful launch connect USB storage and preserve:
  - `F:\y2_rockbox_v12_launch_marker.txt`
  - `F:\Android\data\org.rockbox\files\y2_rockbox_v12_launch_marker.txt`
- Expected first pass condition: marker reaches `RockboxService:System.loadLibrary rockbox success`.

# 2026-07-14 - V11 Marker Found Native Library Load Failure

Status: V11 physical test failed after launch; root cause identified

Physical observation:

- User flashed `12_build_outputs/y2-rockbox-system-prototype-rom-v11-launch-marker.zip`.
- Rockbox appeared to launch, then the screen dimmed and appeared to time out/screen off.
- Pressing power woke the device back to the stock language selection screen.

Marker files found on mounted storage:

- `F:\y2_rockbox_v11_launch_marker.txt`
- `F:\Android\data\org.rockbox\files\y2_rockbox_v11_launch_marker.txt`

Preserved marker:

- `Progress logs/y2_rockbox_v11_launch_marker_physical_fail.txt`

Marker result:

- `BOOT_COMPLETED` receiver ran.
- `Y2BootLaunchService` started and launched `RockboxActivity` after roughly 60 seconds.
- `RockboxActivity` reached `onCreate`, `onResume`, and started `RockboxService`.
- `/sdcard/.rockbox` was not present/readable during the activity pre-check, but the service still attempted startup.
- `RockboxService` reached `System.loadLibrary rockbox begin`.
- The Rockbox thread then threw:

```text
java.lang.UnsatisfiedLinkError: Couldn't load rockbox ... nativeLibraryDirectories=[/vendor/lib, /system/lib]]: findLibrary returned null
```

Interpretation:

- V11 confirms the Android launch path works through activity/service startup.
- The crash is not the framebuffer/native-main bug suspected after V10.
- The immediate failure is native library visibility for a `/system/app/Rockbox.apk` install on Android 4.4: the APK contains `lib/armeabi/librockbox.so`, but the loader searched `/vendor/lib` and `/system/lib` and did not find it.

Useful debugging/build tools confirmed:

- APK contents can be inspected with `tar -tf`; V11 APK contains `lib/armeabi/librockbox.so` and codec `.so` files.
- Firmware packaging scripts use WSL-side `debugfs` for ext4 edits.
- Local sparse image tools exist at `13_external_tools/android-sdk-libsparse-utils/local/bin/`.
- Updater-bundled `adb.exe` exists at `13_external_tools/Innioasis-Updater/assets/adb.exe`, but ADB has not been exposed by the Y2 in tested states.

Next:

- Build V12 by installing Rockbox native libraries from the APK into `/system/lib` in the modified `system.img`, at minimum `librockbox.so` and likely all APK `lib/armeabi/*.so` codec/support libraries.
- Keep the V11 marker instrumentation.
- Add marker checks around `System.loadLibrary` for `misc`/codec library visibility if the next build moves past `librockbox.so`.
- Preserve stock `MyLauncher.apk`; do not move to input/audio validation until the native library load passes.

# 2026-07-14 - V11 Rockbox Launch Marker Built

Status: V11 diagnostic package built; physically tested later and superseded by native-library-load finding above

User physically tested V10. The device booted normally to stock UI, showed the stock file-scan dialog in front of the language selection screen, then Rockbox auto-launched. The screen went black while the scan dialog remained visible. Android then returned to stock UI and showed `Unfortunately, Rockbox has stopped`.

Interpretation:

- V10 proved the Rockbox-owned boot receiver, delayed launch service, and activity launch path worked on-device.
- The crash is after launch begins, likely around framebuffer/native startup.
- There was no V10 Rockbox marker file intentionally built into that package.

V11 changes:

- Added `org.rockbox.Y2Marker`.
- Marker file name:
  - `y2_rockbox_v11_launch_marker.txt`
- Marker write locations include:
  - `/storage/sdcard0/y2_rockbox_v11_launch_marker.txt`
  - `/sdcard/y2_rockbox_v11_launch_marker.txt`
  - app external files
  - app internal files
- Added marker events around boot receiver, delayed launch service, activity lifecycle, Rockbox service startup, library load, extraction, config generation, framebuffer callback, native `main()` entry/return, and uncaught Java exceptions.

Build outputs:

- Rockbox APK:
  - `12_build_outputs/rockbox-android-y2-v11/rockbox-y2-v11-launch-marker.apk`
- Rockbox resource zip:
  - `12_build_outputs/rockbox-android-y2-v11/rockbox-y2-v11-launch-marker.zip`
- Flash-ready V11 firmware package:
  - `12_build_outputs/y2-rockbox-system-prototype-rom-v11-launch-marker.zip`

Hashes:

- V11 package SHA-256:
  - `D73C607DB71EA051AC856A6D02FE9FC8163CB30AA037493F7BBD99AA460FF863`
- V11 APK SHA-256:
  - `43CFBDF1C70554F91319D196FA2EF091363721DE3DE10D5E3D7E0FCA2E4AEE80`
- V11 resource zip SHA-256:
  - `7622AD64E78854B4548241D1C3F887AF93702A91888C298DCAAE331D7951D674`
- V11 `system.img` SHA-256:
  - `04BDEA6F5D377DBB8F23DD9EA9CA733A79C0640C4298AD659AA0527339CA91FE`

Validation:

- Valid Y2 package shape: true
- Y2 SP Flash config matches expected full-restore plan: true
- Changed files vs official: `system.img`
- Changed critical files vs official: none
- Sparse `system.img` has fill chunks: false
- Dumped `/app/Rockbox.apk` matched the built V11 APK.
- Dumped stock `MyLauncher.apk` remained unchanged.

Docs:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V11_LAUNCH_MARKER_BUILD.md`
- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V11_LAUNCH_MARKER_VALIDATION.md`

Physical test instruction:

- Flash V11 the same way as V10.
- After the crash or successful launch, connect USB storage and look for:
  - `F:\y2_rockbox_v11_launch_marker.txt`
  - `F:\Android\data\org.rockbox\files\y2_rockbox_v11_launch_marker.txt`
- Preserve the marker text before changing builds.

## 2026-07-13 - V10 Rockbox Baseline Built And Validated

Status: V10 Rockbox-bearing firmware package is ready for physical flash test

Build result:
- Patched the Android Rockbox fork for the first Y2 baseline package.
- Added Rockbox-owned delayed boot auto-launch:
  - `org.rockbox.Y2BootReceiver`
  - `org.rockbox.Y2BootLaunchService`
- Built Rockbox Android target 201 as `800x480`, producing Android landscape orientation.
- Manifest dump confirmed:
  - package `org.rockbox`
  - `screenOrientation=0` / landscape
  - normal `LAUNCHER` category
  - `BOOT_COMPLETED` receiver
  - `RECEIVE_BOOT_COMPLETED` permission
  - no HOME category hit
  - no `ACCESS_SUPERUSER` hit
- Patched WPS keymap so V9-confirmed `DPAD_LEFT`/`DPAD_RIGHT` handle previous/next track actions in playback.
- Checked Rockbox Java source for unsafe Y1 command patterns; no `Shell.SU`, `input keyevent POWER`, `reboot -p`, `date -s`, or `/proc/tpd_keys_enable` hits were found.

Artifacts:
- APK:
  - `12_build_outputs/rockbox-android-y2-v10/rockbox-y2-v10-baseline.apk`
  - SHA-256: `0FD101D8C35C6F198E6039B13CB6AF95D8C6BEFB70F54B82BAE9991C1C6DB162`
- Rockbox resource zip:
  - `12_build_outputs/rockbox-android-y2-v10/rockbox-y2-v10-baseline.zip`
  - SHA-256: `8A8EC4E8FA489CA4FE7099CB89C4F400A61C749C8BECDC0DFEA3B74017CEAC97`
- Flash-ready V10 firmware package:
  - `12_build_outputs/y2-rockbox-system-prototype-rom-v10-baseline.zip`
  - SHA-256: `9DE1A35EBAF67673BC6FF34CA603B77936DF945D87B15262B9706DFF9F7C6B0B`

Validation:
- Added build note:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V10_BASELINE_BUILD.md`
- Added validation report:
  - `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V10_BASELINE_VALIDATION.md`
- Validator result:
  - valid Y2 package shape: true
  - Y2 SP Flash config matches expected full-restore plan: true
  - changed files vs official: `system.img`
  - changed critical files vs official: none
- V10 `system.img` SHA-256:
  - `AEFC80FAAF1AAA0B4DFF666BDC634892DDA53F34F21485BA6C7CB9A9BE6EAF25`
- Dumped `/app/Rockbox.apk` matched the built APK.
- Dumped `/priv-app/MyLauncher.apk` still matched stock:
  - `AD39091E24CB0542FFEBF0D2E922860B3A51EA13B5A2F95233FED159F62CB1BD`
- Sparse check reported `has_fill_chunks: false`.
- `e2fsck -n -f` passed on the modified raw system image.

Important interpretation:
- This is the first Rockbox-bearing package ready for a Y2 physical test.
- It still preserves stock `MyLauncher.apk`; dual-launch/settings behavior is intentionally deferred.
- The next physical test should verify boot, orientation, key handling, storage browsing, and audio playback before any future feature work.

## 2026-07-13 - V9 Input-Capture Probe Physically Passed

Status: input-capture blocker cleared; Rockbox key mapping can proceed

Physical V9 result:
- User flashed `12_build_outputs/y2-probe-system-prototype-rom-v9-input.zip`.
- Device booted into stock UI, scanned files, showed the language selection flow, then auto-launched the V9 probe.
- Hardware keys were visibly logged in the focused probe UI.
- The only tested button that did not update the app key logger was lock/power.
- Windows exposed:
  - `F:\` as internal/shared storage
  - `G:\` as the microSD card labeled `SD_CARD`
- Found marker files:
  - `F:\y2_probe_v9_input_marker.txt`
  - `F:\Android\data\org.y2rockbox.probe\files\y2_probe_v9_input_marker.txt`
- Preserved the root marker as:
  - `Progress logs/y2_probe_v9_input_marker_physical_pass.txt`
- Added dedicated result note:
  - `00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V9_PHYSICAL_RESULT.md`

Marker contents confirmed app-level `dispatchKeyEvent` delivery for:
- `4 BACK`
- `19 DPAD_UP/wheel-up`
- `20 DPAD_DOWN/wheel-down`
- `21 DPAD_LEFT/previous`
- `22 DPAD_RIGHT/next`
- `24 VOLUME_UP`
- `25 VOLUME_DOWN`
- `66 ENTER/center`
- `85 MEDIA_PLAY_PAUSE`

Important interpretation:
- V9 proves the Y2 buttons and wheel can be captured outside the stock launcher by a foreground Android activity.
- Long presses produce repeated `ACTION_DOWN` events with increasing `repeat=` values.
- Rockbox is no longer blocked on basic app-level hardware key visibility.
- Power/lock should be treated separately as a system power path unless a lower-level route is later required.

## 2026-07-13 - V9 Input-Capture Probe Started

Status: V9 firmware package built and validated; ready for physical flash test

Summary:
- Committed the remaining V8 probe source changes in a separate code commit.
- Tidied the project root by removing duplicate tracked handoff/inventory files after confirming byte-identical copies already exist under:
  - `00_project_docs/handoff/Y2_Rockbox_Codex_Handoff.md`
  - `00_project_docs/inventory/rockbox_y2_confirmed_project_info.md`
- Updated `00_project_docs/REPO_LAYOUT.md` to make `README.md` and `CODEX.md` the only intentional top-level Markdown files.
- Started V9 probe source changes in `11_rockbox_android/y2_key_storage_probe`.
- Bumped probe manifest version to `0.3`.
- Changed the marker file to:
  - `y2_probe_v9_input_marker.txt`
- Added storage-backed input logging for:
  - `dispatchKeyEvent`
  - `onKeyDown`
  - `onKeyUp`
  - `dispatchGenericMotionEvent`
  - `onGenericMotionEvent`
  - `dispatchTouchEvent`
  - `onTouchEvent`
  - `onTrackballEvent`
  - `ACTION_MEDIA_BUTTON` through `MediaButtonReceiver`
- Added media-button receiver registration through `AudioManager.registerMediaButtonEventReceiver`.
- Added a top-of-screen last-input summary so physical testing does not depend on scrolling.
- Added `FLAG_KEEP_SCREEN_ON` for the V9 probe activity.

Build result:
- Built `12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk`.
- APK size: 16792 bytes.
- SHA-256: `81403A8BFFCC7F3C2FEAA475512F6B2F4238CCE9CE426C20A4D21A76B10AE4C9`
- APK signature verification passed.

Firmware package result:
- Built `12_build_outputs/y2-probe-system-prototype-rom-v9-input.zip`.
- Package SHA-256: `F9EDE166419A557DD8CDECCA4A108A7A811FC3247AAEB3E51356B3C9D5E58F0A`
- V9 `system.img` SHA-256: `3676AF3337F6C57A1B1C96B56D0445F790BB5B06A5CF62E6199B704887616F0B`
- Dumped `/app/Y2Probe.apk` SHA-256 matched the V9 APK:
  - `81403A8BFFCC7F3C2FEAA475512F6B2F4238CCE9CE426C20A4D21A76B10AE4C9`
- Dumped `/priv-app/MyLauncher.apk` still matched stock:
  - `AD39091E24CB0542FFEBF0D2E922860B3A51EA13B5A2F95233FED159F62CB1BD`
- Sparse check reported `has_fill_chunks: false`.
- `e2fsck -n -f` passed on the modified raw system image.
- Validator report:
  - `00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V9_INPUT_VALIDATION.md`
- Validation result:
  - valid Y2 package shape: true
  - Y2 SP Flash config matches expected full-restore plan: true
  - changed files vs official: `system.img`
  - changed critical files vs official: none

Important interpretation:
- V9 is ready for a physical probe flash test using the same stock-preserving path as V7/V8.
- Rockbox remains blocked until V9 proves how Y2 buttons and wheel events can be captured outside the stock launcher.

## 2026-07-13 - V8 Auto-Launch Probe Physically Passed

Status: major physical validation passed; next blocker is input capture

Physical V8 result:
- User flashed `12_build_outputs/y2-probe-system-prototype-rom-v8-autolaunch.zip`.
- Device showed normal startup animation, bright Innioasis logo, dim logo, then booted into the stock UI.
- Device performed the normal file scan after boot.
- After the delayed boot service path, the probe activity opened automatically.
- The visible activity title was `Y2 V8 Launch / Key / Storage Probe`.
- The activity was sideways/rotated relative to the Y2 screen, but readable.
- The stock UI and storage behavior remained intact.
- The probe screen reported:
  - `Environment external: /storage/sdcard0`
  - `/storage/sdcard0 exists=true directory=true canRead=true canWriteReported=true`
  - root entries included `LOST.DIR`, `Music`, `Podcasts`, and `Ringtones`
- USB mass storage exposed:
  - `F:\` as the internal/shared storage containing `y2_probe_v8_launch_marker.txt`
  - `G:\` as the microSD volume containing the earlier `probe.apk`
- `F:\y2_probe_v8_launch_marker.txt` was present, length 2324 bytes.

Marker contents confirmed:
- `BOOT_COMPLETED:start`
- `BOOT_COMPLETED:15s`
- `BOOT_COMPLETED:60s`
- `BootLogService:launchActivity`
- `MainActivity:onCreate`
- package `org.y2rockbox.probe`
- Android SDK `19`
- `externalState=mounted`

Important interpretation:
- V8 proves a stock-preserving Y2 firmware package can install a harmless system app, receive `BOOT_COMPLETED`, write shared-storage markers, and auto-launch its own foreground UI after boot.
- This is the first confirmed user-visible launch path for a firmware-installed Y2 app without replacing stock `MyLauncher.apk`.
- This materially advances the Rockbox path: the project now has a proven app launch mechanism to build on.
- Hardware key capture is not solved yet. Pressing buttons and rotating the wheel while the probe was focused did not visibly update the key log, and the screen could not be scrolled by buttons or touch.
- The power/lock button still turned the display off and woke it, so stock display power behavior survived the V8 prototype.

Next work item:
- Build a V9 input-capture probe rather than jumping straight to Rockbox.
- V9 should avoid requiring scroll/touch, keep all useful results visible near the top of the screen, and write key/input observations to storage.
- Investigate whether Y2 hardware controls require stock-style activity integration, media-button receiver handling, focus/window flag changes, key-layout changes, or a lower-level event read path.
- Keep Rockbox flashing blocked until the input path is proven.

## 2026-07-13 - V8 Auto-Launch Probe Built and Validated Offline

Status: ready for optional next physical flash test after stock restore readiness

V8 summary:
- Updated the Y2 probe APK to write `y2_probe_v8_launch_marker.txt`.
- The boot service still logs boot start, 15 seconds, and 60 seconds.
- After the 60-second marker, the service attempts to start `org.y2rockbox.probe.MainActivity` with `FLAG_ACTIVITY_NEW_TASK`.
- V8 does not replace stock `MyLauncher.apk`.
- V8 injects only `/app/Y2Probe.apk` into `system.img`.
- Built `12_build_outputs/y2-probe-system-prototype-rom-v8-autolaunch.zip`.
- Revalidated the final V8 flash zip:
  - valid Y2 package shape: true
  - changed files vs official: `system.img`
  - changed critical files vs official: none
  - package SHA-256: `ED54CD2FA05BFDC394666E0734ED9FAD6660834EE5C73BDD387F5DA107FCEB81`
  - system.img SHA-256: `2CA1C59D10DB0287D89C85BCA2C4163FDE708504E732181C6B21AE15922EA6F7`
- Verified dumped V8 `Y2Probe.apk` matches the rebuilt probe APK:
  - `47DE2B1D550DC0BF6B0A8477D5D15F8C0FF8B7D17F9F5F8445C2BEA3AB9C5024`
- Verified dumped V8 `MyLauncher.apk` matches stock:
  - `AD39091E24CB0542FFEBF0D2E922860B3A51EA13B5A2F95233FED159F62CB1BD`

Next physical check:
- Restore stock first if there is any doubt about current state.
- Flash V8 only after stock boot/recovery confidence is confirmed.
- Expected result: stock UI boots, then the probe UI opens automatically after roughly 60 seconds.
- After USB mass storage reconnect, look for `y2_probe_v8_launch_marker.txt` at the root of the exposed storage.
- Do not expect `E-book` to open the probe in V8; launcher exposure is intentionally not changed.

## 2026-07-13 - V7 Boot-Log Probe Firmware Built and Validated

Status: physical boot-log validation passed after stock restore

Physical V7 result:
- User flashed V7 after stock restore.
- Device showed the Innioasis logo/startup animation, paused on the logo with the screen dimmed, then booted into the normal stock UI.
- USB mass storage exposed two volumes as `F:\` and `G:\` on Windows.
- `F:\y2_probe_v7_boot_marker.txt` was present at the root of the exposed internal/shared storage.
- Marker contents confirmed `org.y2rockbox.probe` received `BOOT_COMPLETED` and wrote entries at boot start, 15 seconds, and 60 seconds with `externalState=mounted`.

Interpretation:
- V7 confirms a probe-only system APK can be injected into the Y2 firmware, survive flashing, boot with stock UI intact, receive `BOOT_COMPLETED`, and write to shared storage.
- This is the first successful firmware-level prototype validation. Do not jump directly to a Rockbox flash; the next step should be a narrowly scoped launcher/app invocation experiment or another probe that preserves stock launcher behavior.

Physical V6 result:
- User reported V6 completed flashing, showed the Innioasis logo, then did not reach the normal UI.
- Power button only lit the backlight briefly, and pinhole reset returned to the logo/startup sequence before sticking on the logo.
- ADB checks with both local `adb.exe` copies returned no attached devices.
- Passive Windows PnP check did not show a useful ADB/mass-storage/MediaTek interface while the device was in that state.

Interpretation:
- V6 should be treated as failed/superseded and should not be reflashed.
- Because V6 replaced stock `MyLauncher.apk`, the likely failure area is Android userspace/package startup around the patched launcher/e-book APK, not the MediaTek boot chain.

V7 summary:
- Added a `BOOT_COMPLETED` receiver and short-lived boot-log service to the Y2 probe APK.
- The probe now writes `y2_probe_v7_boot_marker.txt` to likely shared-storage paths when boot completes and when `MainActivity` opens.
- Built `12_build_outputs/y2-probe-system-prototype-rom-v7-bootlog.zip`.
- V7 does not replace stock `MyLauncher.apk`.
- V7 injects only `/app/Y2Probe.apk` into `system.img`.
- Verified dumped V7 `Y2Probe.apk` matches the rebuilt probe APK:
  - `3332CEA117CDA42CF9AD874774D754FADAECEF618D64747041E9F6CA2AFE5E7A`
- Verified dumped V7 `MyLauncher.apk` matches stock:
  - `AD39091E24CB0542FFEBF0D2E922860B3A51EA13B5A2F95233FED159F62CB1BD`
- Revalidated the final V7 flash zip:
  - valid Y2 package shape: true
  - changed files vs official: `system.img`
  - changed critical files vs official: none
  - package SHA-256: `EABDB7ED893FD78090F2DE403BFAACE01FD595DD8A51C78590D0D2D871558430`
  - system.img SHA-256: `0AA60D1F060CE241F3230712C6B0476B3901B493FAF01A65E2CEC9CA5B6DD623`
  - sparse `system.img` has no FILL chunks.

Next physical check:
- Restore stock first.
- Flash V7 only after stock boot is confirmed.
- After V7 boot and media scan, connect USB mass storage and look for `y2_probe_v7_boot_marker.txt` at the root of the exposed storage.
- Do not expect `E-book` to open the probe in V7; launcher exposure is intentionally not changed.

## 2026-07-13 - V6 E-book Activity Probe Firmware Built and Validated

Status: failed physical boot; superseded by V7

Summary:
- Investigated why V5 did not launch the probe from `E-book`.
- Confirmed the V5 smali patch existed in `com.innioasis.y1.activity.MainActivity`, but the physical device still reached `com.innioasis.y1.ebook.ui.main.MainActivity`.
- Found the V5 package build script used `00_tools/y2_sparse_compat.py` with the wrong argument order for rewrite mode.
- Because the output directory copied a base `system.img` before conversion, V5 inspected the stale sparse image instead of replacing it.
- This explains the physical V5 result: the device flashed a bootable package, but not the intended patched-launcher `system.img`.
- Built `12_build_outputs/y2-probe-system-prototype-rom-v6-ebook-activity-probe.zip`.
- V6 keeps the V5 main-menu patch and also hooks `com.innioasis.y1.ebook.ui.main.MainActivity.onResume()` to start `org.y2rockbox.probe.MainActivity` and finish the stock e-book activity.
- Corrected the V6 local build script to remove stale sparse outputs and call:
  - `python3 y2_sparse_compat.py system.fill.img --rewrite-no-fill system.img`
- Verified the V6 launcher APK signs and verifies for Android API 19 using the same debug certificate as the probe APK.
- Verified dumped APKs from the V6 raw image match the intended inputs:
  - `MyLauncher.apk`: `36982C0D35261D8AB2C7C4AB7D4C3191ADA638EA879F75182E37AB905218CBFB`
  - `Y2Probe.apk`: `964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56`
- Verified final V6 sparse `system.img` has no FILL chunks.
- Revalidated the final V6 flash zip:
  - valid Y2 package shape: true
  - changed files vs official: `system.img`
  - changed critical files vs official: none
  - package SHA-256: `52252350743E9599845B39BAA1D89E58BBC46748A328B4FF0B464655FFAE137D`
  - system.img SHA-256: `3E811FEF52DF0C1031D7760D465A27C6732B88D9F9514A3E3365F3AF30D9ABD2`

Important interpretation:
- V5 should be treated as superseded and not reflashed.
- V6 was probe-only, not Rockbox.
- Physical V6 later hung at the Innioasis logo and is superseded by V7.

Next work item:
- Do not flash V6 again.
- Use the V7 boot-log probe package documented at the top of this file.

## 2026-07-13 - V5 E-book Probe Flash Booted But E-book Still Opens Stock Reader

Status: v5 physical flash succeeded; launcher patch did not expose probe

Summary:
- Flashed `12_build_outputs/y2-probe-system-prototype-rom-v5-ebook-probe.zip`.
- Device booted through logo, reached language setup, then media/file scan.
- Main menu still reached the stock UI.
- Selecting `E-book` opened the stock e-book screen, not the Y2 key/storage probe.
- The stock e-book screen showed:
  - `continue reading`
  - `local file`
  - `libary`
  - bottom panel text: `nothing`
- Selecting `local file` showed the expected text files:
  - `avicii.txt`
  - `coldplay.txt`
  - `eric prydz.txt`
  - `inxs.txt`
- The `libary` item could not be selected/scroll-targeted in this state.
- `Settings -> About` still reports system firmware `3.1.7`.
- Selecting `continue reading` shows popup text: `last read not found`.
- USB after full boot still exposes only mass storage:
  - `adb devices -l` returned no attached devices.
  - Windows PnP showed `USB Mass Storage Device`, `USB\VID_0BB4&PID_0001\0123456789ABCDEF`.

Important interpretation:
- V5 confirms the modified firmware package can still flash and boot, but the intended `E-book` launcher hook did not execute.
- The observed screen is the original stock e-book app flow, so the failure is likely in the launcher patch target/path, APK replacement, or code path used by the visible `E-book` entry.
- Offline follow-up superseded this initial interpretation: V5's build script left a stale sparse `system.img` in the flash zip, so the intended patched launcher was not actually flashed.
- Do not flash Rockbox yet.

Next work item:
- Keep the device-side checks minimal: confirm About/version, optionally check whether ADB appears over USB after this modified boot, then stop.
- Work offline on why the patched `MyLauncher.apk` did not control the visible `E-book` route before any further firmware package is considered.

## 2026-07-13 - V5 E-book Probe Firmware Built and Validated

Status: superseded by V6; do not flash V5 again

Summary:
- Built `12_build_outputs/y2-probe-system-prototype-rom-v5-ebook-probe.zip`.
- Rebuilt `system.img` from the full stock raw image `09_vendor_firmware_extracted/system_raw.img`, not from the v4 sparse output.
- Injected `Y2Probe.apk` at `/app/Y2Probe.apk`.
- Patched stock `MyLauncher.apk` so the existing `E-book` main-menu item starts `org.y2rockbox.probe.MainActivity`.
- Verified dumped APKs from the modified raw image match the intended input APK hashes.
- Verified the final sparse `system.img` has no FILL chunks.
- Revalidated the final flash zip after cleanup:
  - valid Y2 package shape: true
  - changed files vs official: `system.img`
  - changed critical files vs official: none
  - package SHA-256: `7A609293E8D8E23D9A6164DE0CC21E28AAD717E5803652EAF3452AC2E3B3BA20`

Important interpretation:
- Superseded by later offline audit: the V5 flash zip retained a stale sparse `system.img` and did not contain the intended patched launcher image.
- V4 proved the no-FILL package format can flash and boot but did not expose normal launcher apps.
- V5 tests a controlled launcher entrypoint without adding new menu entries.
- The visual main menu is expected to look unchanged; `E-book` should open the probe.
- The earlier v4-derived raw image was not suitable as a v5 source because it lacked `/priv-app/MyLauncher.apk`; v5 uses the complete stock raw extraction instead.

Next work item:
- Flash V5 using the existing Y2 firmware flash runbook.
- After boot and media scan, select `E-book` and record whether the probe opens, launcher returns/crashes, or the original e-book UI appears.

## 2026-07-13 - Firmware Path Confirmed As Active Workstream

Summary:
- User confirmed the project should press on with firmware flashing for now.
- ADB/PackageInstaller remains documented as a possible future lower-risk route if discovered later.
- Updated the install decision and roadmap to make the current priority explicit.

Important interpretation:
- Firmware-package work is now the active path, but not a license to flash Rockbox immediately.
- The immediate blocker is still probe exposure/launch from stock UI or another controlled entrypoint.

Next work item:
- Continue offline analysis of the stock launcher/entrypoints and build the next probe exposure strategy before another physical flash.

## 2026-07-13 - Innioasis Support Denied App Install Route

Summary:
- Sent Innioasis support a direct ADB/APK install route request on 2026-07-13 at 16:17.
- Asked specifically about Developer Options, USB debugging, ADB, PackageInstaller, opening APK files from stock File Manager, hidden settings/key combinations, and official test APK sideloading.
- Received support response on 2026-07-13 at 19:31:
  - `Currently, we can only provide firmware for flashing. The Y Player does not support the installation of other applications.`
- Follow-up support response:
  - `Y2 does not support downloading third-party apps in APK format.`
- Recorded the exchange in `00_project_docs/INNIOASIS_SUPPORT_ADB_INSTALL_EMAIL.md`.

Important interpretation:
- A vendor-supported Android app install route is now unlikely.
- Innioasis has now explicitly denied third-party APK install support.
- ADB/PackageInstaller should remain parked unless independent evidence appears.
- This supports the current pivot toward a Y2-specific firmware-package/probe strategy, but does not remove the need for careful validation and restore confidence.

Next work item:
- Keep the first firmware-package target probe-only.
- Do not flash Rockbox until the probe launch/exposure problem is solved.

## 2026-07-13 - V4 Probe Firmware Flashed; Stock UI Boots; Probe Not Exposed

Status: v4 physical flash succeeded; launcher exposure blocked

Summary:
- Flashed `12_build_outputs/y2-probe-system-prototype-rom-v4-nofill-0644.zip`.
- The device took some time to boot, then reached the normal stock UI.
- The device began scanning media/files after first boot.
- Main menu still shows only the stock entries:
  - Now playing
  - music
  - videos
  - audiobook
  - e-book
  - photos
  - file manager
  - settings
- No new `Y2 Key Storage Probe`, `Y2Probe`, or similar launcher item appeared.
- File Manager did not show the flashed system app; it only showed the existing `probe.apk` on SD card from earlier copy/open tests.
- Settings contains only:
  - bluetooth
  - language
  - date & time
  - file extensions
  - timed shutdown
  - theme
  - wallpaper
  - screen time
  - brightness
  - dislay battery
  - key tone
  - key vibration
  - screen-off key
  - factory reset
  - clear cache
  - about
- No Apps, Applications, Manage Applications, App Info, or package list surface was visible.

Important interpretation:
- The v4 package appears flash-compatible enough to boot stock after the modified `system.img`.
- The first probe package did not prove app launch/key/storage behavior because the stock Innioasis launcher/settings UI does not expose the added normal `MAIN` + `LAUNCHER` system app.
- This is now likely a launcher/entrypoint exposure problem, not a sparse image/package-shape problem.
- Do not flash Rockbox yet.

Next work item:
- Work offline on a second probe exposure strategy before any further flash.
- Candidate directions:
  - inspect stock launcher code for exactly how the eight main menu entries are hardcoded
  - add/replace a low-risk entrypoint that can launch the probe
  - investigate whether any stock file extension/action route can invoke an added app
  - if ADB becomes visible, use `pm list packages` and `monkey` to verify/launch `org.y2rockbox.probe`

## 2026-07-13 - Failed Flash Analyzed; No-FILL 0644 Prototype Built Offline

Status: offline package compatibility fix built; do not flash again until reviewed

Summary:
- The Y2 was restored to stock successfully after the failed v2 prototype flash.
- The working recovery/detection sequence observed by the user was: start the flasher, plug in the Y2, then press the pinhole reset while connected.
- The failed v2 prototype reached BROM/DA, ran `FormatAll`, wrote the bootloader, then failed during image download with `S_DA_SDMMC_WRITE_FAILED (3154)`.
- Compared the failed v2 package against official stock: every required file matched stock byte-for-byte except `system.img`.
- Compared sparse image structure:
  - stock `system.img`: RAW chunks `1672`, DONT_CARE chunks `13`, FILL chunks `0`
  - failed v2 `system.img`: RAW chunks `97`, FILL chunks `103`, DONT_CARE chunks `0`
- Added `00_tools/y2_sparse_compat.py` to inspect sparse chunk layout and rewrite FILL chunks away.
- Built a no-FILL replacement `system.img` from the v2 prototype without changing raw filesystem content.
- Verified desparsed raw hashes match exactly:
  - v2 fill raw SHA-256: `7a2a1b30be5e46e3d64be773c20fd84dd59d143537169add4988fedab651d419`
  - v3 no-fill raw SHA-256: `7a2a1b30be5e46e3d64be773c20fd84dd59d143537169add4988fedab651d419`
- Found the inserted probe APK had mode `0777`; corrected the prototype raw filesystem to mode `0644`.
- Built `12_build_outputs/y2-probe-system-prototype-rom-v4-nofill-0644.zip`.
- Validated v4 no-fill/0644 zip as Y2-shaped with no changed critical files.

Important interpretation:
- The failed flash does not point to a wrong scatter/preloader/MBR/EBR package; those files matched stock.
- The leading suspect is sparse-image dialect compatibility with the old MT6582 SP Flash Tool/DA path.
- The v4 no-fill/0644 package fixes that specific offline finding by matching stock chunk types: RAW plus DONT_CARE only, and uses normal system APK permissions.
- This still is not Rockbox; it is still only the probe APK in `system.img`.

Current candidate artifact:
- `12_build_outputs/y2-probe-system-prototype-rom-v4-nofill-0644.zip`
- SHA-256: `1227D68CC1CE2DAA0CABB582BB2BD08C38241A856EB029D7AC2D7A5BE3469D71`
- Validation report: `00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V4_NOFILL_0644_ZIP_VALIDATION.md`

Next work item:
- Keep working offline.
- Treat `y2-probe-system-prototype-rom.zip`, `y2-probe-system-prototype-rom-v2.zip`, and `y2-probe-system-prototype-rom-v3-nofill.zip` as superseded/rejected.
- Before any future physical flash, review `00_project_docs/Y2_FAILED_PROTOTYPE_FLASH_ANALYSIS.md` and use only the v4 no-fill/0644 artifact.

## 2026-07-13 - Y2 Firmware Package Path Activated

Status: superseded by v4 no-FILL/0644 package; do not follow the old flash target below

Summary:
- Updated install decision docs to make the Y1-style Y2 firmware package path the primary route.
- Demoted hidden ADB / PackageInstaller discovery to secondary/nice-to-have.
- Revalidated the official Y2 stock package.
- Revalidated the probe system-app prototype against official stock.
- Built `12_build_outputs/y2-probe-system-prototype-rom.zip`.
- Validated the prototype zip as a Y2-shaped package.
- Confirmed the prototype zip changes only `system.img`.
- Confirmed no critical restore files differ from official stock.
- Added `00_project_docs/Y2_FIRMWARE_FLASH_RUNBOOK.md`.
- First updater load attempt rejected the initial prototype zip because `EBR2` was missing.
- Fixed the validator to require `EBR2` as a critical stock file.
- Rebuilt `12_build_outputs/y2-probe-system-prototype-rom.zip` with stock `EBR2`.
- Cleared stale updater extraction folder `12_build_outputs/.y2-probe-system-prototype-rom_extracted`.
- New prototype zip SHA-256: `8C8F57EC1404624344ED9763B8E1AAE4766264587CD17E79DE1AB137AF3E121C`.

Important interpretation:
- We now have a concrete first modified firmware package for the Y2 path.
- This is not Rockbox yet; it is the probe APK installed through a modified `system.img`.
- This entry was superseded after the v2 package failed with `S_DA_SDMMC_WRITE_FAILED (3154)`.

Next work item:
- Do not use `12_build_outputs/y2-probe-system-prototype-rom.zip`.
- Use the latest section at the top of this file and `00_project_docs/Y2_FAILED_PROTOTYPE_FLASH_ANALYSIS.md`.

## 2026-07-13 - Tree Tidied And Install Paths Split

Summary:
- Moved accidental top-level generated artifacts out of the workspace root:
  - `Y2 Rockbox/` nested clone -> `12_build_outputs/local_quarantine_20260713/nested_clone_Y2_Rockbox/`
  - malformed local-user path artifact -> `12_build_outputs/local_quarantine_20260713/malformed_local_user_path/`
  - generated `$out/` system extraction -> `09_vendor_firmware_extracted/system_root_out_20260713/`
- Added `00_project_docs/Y2_INSTALL_PATH_DECISION.md` to keep ADB/PackageInstaller and BROM/MTKClient paths separate.
- Updated `README.md`, `00_project_docs/REPO_LAYOUT.md`, and `.gitignore` for the current layout.

Important interpretation:
- The project root is now easier to scan.
- ADB/PackageInstaller remains the preferred install path if support or a hidden stock route appears.
- BROM/MTKClient remains a read-only backup foundation, not an install path, until staged readbacks succeed.

Next work item:
- Start the pinned-loader 512-byte read-only MTKClient command first, then connect the powered-off Y2 with Volume Up + Volume Down held.

## 2026-07-13 - Read-Only MTK Stage 1 Attempt Reached BROM But No Dump

Summary:
- Began the staged read-only MTKClient session for the Y2.
- Ran only 512-byte `ro` reads from `EMMC_USER` offset `0x0`; no write, flash, erase, unlock, format, or SP Flash Tool command was run.
- Confirmed powered-off Volume Down connection can expose BROM as `MediaTek USB Port (COM8)`, `VID_0E8D&PID_0003`.
- Confirmed the device still identifies as `MT6582/MT6574/MT8382`, hardware code `0x6582`, BROM mode, unprotected target config, and ME_ID `54A4AC63E3DA01065B4757637356A2EE`.
- Bundled updater MTKClient reached DA stage 2 with `MTK_DA_V5.bin`, then stopped at `Reconnecting to stage2 with higher speed`; no dump file was produced.
- Standalone MTKClient with its auto-selected `MTK_AllInOne_DA_mt6590.bin` handshook in BROM but failed during DA/stage2 upload with Windows serial error `PermissionError(13, 'A device attached to the system is not functioning.', None, 31)`.
- A stale standalone `--serialport DETECT --noreconnect` process waited on old DA `COM9` and did not react to later BROM/PreLoader reconnects.
- Follow-up pinned-loader retry with standalone MTKClient and explicit `MTK_DA_V5.bin` launched and waited correctly, but the 210-second watch did not catch a usable BROM reconnect; no dump file was produced.
- Later both-volume retry did catch BROM with standalone MTKClient and explicit `MTK_DA_V5.bin`, but that client reported `No da_loader config set up` / `No valid da loader found`, so no dump file was produced.
- Bundled updater MTKClient ordered retry was started before reconnect as requested by the tool, but the Y2 appeared as PreLoader only during that watch and the command kept retrying; no dump file was produced.

Important interpretation:
- The physical BROM entry is real and repeatable with Volume Down.
- The blocker is now host/DA/reconnect behavior, not authorization or DRAM config.
- Prefer the bundled updater MTKClient path for the next 512-byte read-only attempt, because it previously parsed `MTK_DA_V5.bin` and reached stage 2.
- Timing is fragile: the same both-volume method can expose BROM briefly, then PreLoader. The tool must be waiting before connect and needs the BROM window, not the later PreLoader-only state.

Next work item:
- Retry only Stage 1 with the bundled updater MTKClient and the official Y2 preloader.
- Stop again if the next attempt fails before creating the 512-byte first-sector readback.

## 2026-07-13 - Sparse Repack Gate Passed Offline

Summary:
- Created a project-local no-sudo sparse image toolchain under `13_external_tools/android-sdk-libsparse-utils/local` by extracting Ubuntu packages into user space.
- Verified `img2simg` and `simg2img` on a tiny disposable ext4 image with a byte-for-byte raw -> sparse -> raw round-trip.
- Converted `12_build_outputs/y2-system-repack-smoke/system_probe_test.raw.img` to `system_probe_test.sparse.img`, converted it back to raw, and confirmed the round-trip hash matched.
- Ran read-only `e2fsck -n -f` on the round-tripped Y2 raw image; it completed without repair.
- Assembled `12_build_outputs/y2-probe-system-prototype` from stock Y2 payload files plus only the modified sparse `system.img`.
- Validated the prototype against official stock with `00_tools/y2_firmware_validator.py --fail-on-critical-diff`; only `system.img` differs and no critical restore files differ.
- Converted the prototype `system.img` back to raw and confirmed `/system/app/Y2Probe.apk` is present and hash-identical to the probe APK.

Important interpretation:
- Variant B now has a clean offline prototype payload.
- This is still not approved for flashing. The official Y2 updater path remains a destructive `FormatAll` full-restore flow.
- The next hard blocker is read-only physical backup and restore confidence, not sparse tooling.

Next work item:
- Do not run SP Flash Tool or MTK write/erase commands.
- Prepare an MBR/EBR-aware read-only backup runbook for the Y2 before any device write is discussed.

## 2026-07-13 - Sparse Image Toolchain Package Identified

Summary:
- Checked WSL for Android sparse image tools.
- Confirmed `debugfs`, `e2fsck`, and `file` are available.
- Confirmed `img2simg` and `simg2img` are not installed.
- Found Ubuntu package `android-sdk-libsparse-utils` as the likely source for `img2simg` and `simg2img`.
- Attempted install, but the command stalled at `sudo apt-get update`, likely waiting for interactive sudo credentials.
- Terminated the stalled WSL sudo/apt process.
- Documented the operator install step in `00_project_docs/Y2_SPARSE_IMAGE_TOOLCHAIN.md`.

Important interpretation:
- The next offline build step is clear and narrow: install sparse image tools, then test raw-to-sparse-to-raw round-trip on disposable images only.
- This remains separate from any physical Y2 write.

Next work item:
- In an interactive WSL terminal, install `android-sdk-libsparse-utils`.
- After `img2simg` and `simg2img` are present, perform the sparse round-trip test on `12_build_outputs/y2-system-repack-smoke/system_probe_test.raw.img`.

## 2026-07-13 - Disposable System Image Repack Smoke Test

Summary:
- Copied the extracted Y2 raw `system.img` into `12_build_outputs/y2-system-repack-smoke/system_probe_test.raw.img`.
- Used WSL `debugfs` to insert the harmless probe APK as `/system/app/Y2Probe.apk` inside the disposable raw ext4 image.
- Dumped the inserted APK back out and confirmed its SHA-256 still matches the source `probe.apk`.
- Ran read-only `e2fsck -n -f` on the modified copy; the check completed without repair.
- Documented the result in `00_project_docs/Y2_SYSTEM_REPACK_SMOKE_TEST.md`.

Important interpretation:
- Offline insertion of a system app into a Y2 raw ext4 system image is technically viable.
- This is not a flashable output and was not performed on the device.
- The next packaging gap is recreating Android sparse `system.img`; local WSL has `debugfs` and `e2fsck` but not `img2simg`.

Next work item:
- Add or build a trusted sparse image toolchain and test sparse repack on disposable images only.
- Keep the first firmware prototype limited to the probe APK, not Rockbox, until backup and restore confidence exists.
- Do not flash, format, or write partitions.

## 2026-07-13 - APK Load Route Audit Added

Summary:
- Added `00_project_docs/Y2_APK_LOAD_ROUTE_AUDIT.md`.
- Rechecked Y1 updater APK install, Smart Drop, Fast Update, and `update.sh` behavior.
- Confirmed those paths depend on already-available ADB/root or a prepared firmware state.
- Rechecked Y2 manifests for PackageInstaller and standalone MediaTek FileManager.
- Confirmed PackageInstaller and MediaTek FileManager exist, but no stock Y2 route to launch them has been found.
- Added `--fail-on-any-diff` and `--fail-on-critical-diff` gates to `00_tools/y2_firmware_validator.py`.
- Verified the official stock package passes both diff gates against itself.
- Added `00_project_docs/Y2_PROJECT_STATUS_BRIEF.html` as a visual project brief for the current state and safe path.

Important interpretation:
- No possible APK load way was found in this pass.
- The remaining app-first unblockers are support-provided instructions or a currently unknown stock UI gesture/menu path.
- The offline firmware-package path is now better guarded for future prototypes.

Next work item:
- Create a visual status page explaining the current state, closed routes, and staged path toward safe firmware/package work.

## 2026-07-13 - Y2 Dry-Run Installer Analyzer Strengthened

Summary:
- Parked live ADB probing after the Y2 remained storage-only and the user unplugged the device.
- Extended `00_tools/y2_firmware_validator.py` from package-shape validation into a dry-run installer/package analyzer.
- Added parsing for `13_external_tools/Innioasis-Updater/install_rom_sp_y2.xml`.
- Added checks that the Y2 SP Flash config is MT6582, uses `MTK_AllInOne_DA.bin`, points at `MT6582_Android_scatter.txt`, and enables the expected Y2 ROM files only.
- Added an inert MTK offset-script preview that shows what Y2 raw write commands would look like without creating or running a script.
- Regenerated `00_project_docs/Y2_FIRMWARE_PACKAGE_VALIDATION.md` and `12_build_outputs/y2-firmware-validation.json`.

Important interpretation:
- The Y1-style path maps to a whole-firmware install/restore model on Y2, not a normal APK installer.
- The Y2 updater config is `format-download` with `FormatAll`, so it is destructive and includes partition table/userdata/system/preloader writes.
- This is useful for planning and validation, but it is not safe to run before a read-only physical backup and restore-confidence pass.

Next work item:
- Keep device work parked unless Innioasis replies with a supported ADB/APK route.
- Continue offline by making the analyzer compare future modified Y2 packages against stock and refuse unexpected boot/preloader/partition-table changes.
- Before any real firmware write, perform the staged read-only MTKClient detection/backup session.

## 2026-07-13 - HTC Mass-Storage ADB Enable Attempt

Summary:
- Y2 was connected powered on as USB mass storage.
- Baseline `adb.exe devices -l` showed no devices.
- Windows showed `USB\VID_0BB4&PID_0001\0123456789ABCDEF` and two `Linux File-CD Gadget USB Device` disk entries.
- Ran the MTKClient bundled mass-storage ADB-enable helper with `-htc`.
- Ran the alternate helper with `-htcums`.
- Both commands returned without an error message.
- Final `adb.exe devices -l` still showed no devices.
- Final Windows PnP state still showed only the same mass-storage/File-CD Gadget entries.

Important interpretation:
- The HTC-style mass-storage ADB-enable lead did not expose ADB on this Y2 in the current powered-on storage state.
- This was not a firmware flash, installer run, MTKClient readback, partition write, or APK install.
- The normal app-first path remains blocked until ADB, PackageInstaller, or another stock install trigger is found.

Next work item:
- Do not repeat the same `-htc`/`-htcums` mass-storage test unless a different USB state or support instruction changes the premise.
- For least-invasive work, continue offline installer/package analysis and only use dry-run tooling.
- Hardware-level progress now requires either a proven support route or an explicitly approved read-only MTKClient detection session.

## 2026-07-13 - WSL Rockbox APK Build Completed

Summary:
- Installed WSL2 Ubuntu successfully.
- Installed Linux build tooling, OpenJDK 8, OpenJDK 17, Android SDK android-19/build-tools 19.1.0, Android NDK r10e Linux, and i386 compatibility libraries.
- Added `00_tools/setup_wsl_rockbox_android_env.sh`.
- Added `00_tools/build_rockbox_y2_wsl.sh`.
- Patched `11_rockbox_android/rockbox-y1/android/android.make` so generated `R.java` is included in the `classes.jar` javac step.
- Built Rockbox successfully in WSL.
- Added `00_project_docs/Y2_ROCKBOX_WSL_BUILD_REPORT.md`.

Artifacts:
- `12_build_outputs/rockbox-android-y2-wsl/rockbox-y2-safe-debug.apk`
- `12_build_outputs/rockbox-android-y2-wsl/rockbox-y2-safe.zip`
- `12_build_outputs/rockbox-android-y2-wsl/manifest.xmltree.txt`

Important interpretation:
- The previous Git Bash `/r/...` and Windows `make.exe` blocker is resolved by WSL.
- Native Rockbox build, `rockbox.zip`, Java compile, dexing, APK packaging, and debug signing now complete.
- Manifest check found no `HOME` category and no `ACCESS_SUPERUSER` permission.
- The APK is still not approved for Y2 installation because no safe install route is proven.

Next work item:
- Keep waiting for Innioasis support or continue safe route discovery.
- Do not install Rockbox on the Y2 until the probe APK/install path is proven.

## 2026-07-13 - WSL Ubuntu Install Started

Summary:
- Created `00_tools/install_wsl_ubuntu_admin.ps1`.
- Launched it through UAC as Administrator.
- Windows optional feature `Microsoft-Windows-Subsystem-Linux` enabled successfully.
- Windows optional feature `VirtualMachinePlatform` enabled successfully.
- Both DISM operations returned exit code `3010`, meaning Windows needs a reboot.
- WSL initialization did not complete before reboot; `wsl --status` still reports WSL not installed from the current non-admin session.
- Created `00_tools/finish_wsl_ubuntu_after_reboot.ps1` for the post-reboot continuation.
- Install log: `12_build_outputs/wsl-ubuntu-install.log`.

Important interpretation:
- No disk partition or dual boot is needed.
- Windows now has the required WSL features staged, but they require a reboot before Ubuntu can be installed/launched cleanly.
- The elevated installer window may still be open because it was waiting at the WSL default-version step; it can be closed manually or cleared by reboot.

Next work item:
- Reboot Windows.
- After reboot, run `00_tools/finish_wsl_ubuntu_after_reboot.ps1`.
- Finish Ubuntu first-launch username/password setup.
- Then install Linux build tools inside Ubuntu.

## 2026-07-13 - Powered-On Pinhole Watch

Summary:
- Ran a 150-second watch with the Y2 powered on, USB storage off, and USB connected.
- User briefly pressed/released the pinhole during the watch.
- ADB remained empty:
  - `adb.exe devices -l`: no devices listed
- Windows briefly exposed:
  - `MediaTek PreLoader USB VCOM (Android) (COM7)`
  - `USB\VID_0E8D&PID_2000\5&3A2575D7&0&9`
- The interface disappeared again after the short preloader window.

Important interpretation:
- Powered-on pinhole press does not expose ADB.
- It can trigger a reset into the MediaTek PreLoader/VCOM window.
- This supports the reset/forced-off helper model for the pinhole.
- It is useful only for low-level read-only detection planning, not APK install.

Next work item:
- Keep normal APK install blocked unless support provides ADB/PackageInstaller access.
- If proceeding with hardware-level work, use only the staged MTKClient read-only detection path.

## 2026-07-13 - Pinhole Behavior Observation Added

Summary:
- User observed that the powered-off pinhole test showed no screen/charge indication while the pinhole was held.
- The screen lit only after the pinhole was released.
- By contrast, powered-off Volume Up + Volume Down plug-in lit the screen immediately and showed battery charging.
- Updated `00_project_docs/Y1_DEV_MODE_PINHOLE_AND_HIDDEN_ROUTES_FINDINGS.md` with the local Y1 updater wording and this Y2 behavior.

Important interpretation:
- The pinhole behavior fits a hard reset / forced-off helper.
- It does not currently fit an ADB, Developer Options, or APK-install trigger.
- The volume-button path remains the useful low-level USB path for future read-only MTKClient detection.

## 2026-07-13 - Dedicated Powered-Off Pinhole Plug-In Watch

Summary:
- Ran a 150-second pinhole-only watch.
- Test instruction: powered-off Y2, hold pinhole, plug in, hold 15-20 seconds, release, wait.
- No Y2 USB interface appeared during the watch.
- ADB remained empty.
- No MediaTek `VID_0E8D` device appeared.
- No mass-storage/File-CD Gadget device appeared.

Important interpretation:
- The dedicated pinhole-only plug-in test did not expose ADB.
- It also did not expose MediaTek PreLoader/VCOM during this capture.
- The earlier powered-off button-held test remains the useful preloader/VCOM finding.

Next work item:
- Use the volume-button powered-off path for any future read-only MTKClient detection session.
- Do not use the pinhole-only result as an install or ADB route.

## 2026-07-13 - Powered-Off Button Plug-In Watch Found MediaTek PreLoader

Summary:
- Ran a 240-second live watch for powered-off button-held USB connection testing.
- ADB remained empty throughout:
  - `adb.exe devices -l`: no devices listed
- Windows briefly exposed MediaTek low-level USB interfaces:
  - `MediaTek USB Port (COM8)`
  - `USB\VID_0E8D&PID_0003\5&3A2575D7&0&9`
  - `MediaTek PreLoader USB VCOM (Android) (COM7)`
  - `USB\VID_0E8D&PID_2000\5&3A2575D7&0&9`
- The PreLoader/VCOM interface disappeared again after the short detection window.

Important interpretation:
- Powered-off button-held connection did not expose Android ADB.
- It did expose the MediaTek preloader/VCOM path.
- This is useful for the staged MTKClient read-only detection/backup plan.
- It is not an APK install route.

Next work item:
- If the pinhole test was not separately performed during the watch, rerun a dedicated pinhole-only watch.
- Do not run flash/write commands.
- A future MTKClient step should start with read-only detection only, such as `printgpt`, and only after explicit approval.

## 2026-07-13 - Volume Up + Volume Down Plug-In Watch

Summary:
- Ran a 120-second live watch while the Y2 was unplugged/replugged with Volume Up + Volume Down held.
- The USB device disappeared at disconnect and reappeared after reconnect.
- Reappeared identity was still:
  - `USB Mass Storage Device`
  - `Linux File-CD Gadget USB Device`
  - `USB\VID_0BB4&PID_0001\0123456789ABCDEF`
- `F:` and `G:` returned as placeholders only, with no filesystem/size/free-space data.
- `adb.exe devices -l` remained empty throughout the watch.

Important interpretation:
- Holding Volume Up + Volume Down during powered-on USB plug-in did not expose ADB.
- It did not expose a visible MediaTek PreLoader/VCOM interface either.
- It returned to the same stock USB gadget path already observed.

Next work item:
- Try only if useful: a powered-off button-held connection watch, because MediaTek preloader style modes are usually powered-off connection states.
- Keep `adb install`, Rockbox install, and firmware writes blocked.

## 2026-07-13 - Y2 Reconnected After USB Storage Turned Off

Summary:
- User turned off USB storage mode, disconnected, and reconnected the powered-on Y2.
- `adb.exe devices -l` returned no devices.
- `adb.exe get-state` returned `error: no devices/emulators found`.
- Windows still shows `F:` and `G:` placeholders, but they do not report filesystem, size, or free space.
- Windows still identifies two `Linux File-CD Gadget USB Device` disk devices, but they report no media/size.
- Windows did not expose Android ADB, MTP, MediaTek preloader, or another useful interface in this powered-on non-storage state.

Important interpretation:
- Turning off USB storage removes readable access to internal storage and SD card, but it does not reveal ADB.
- The Y2 remains blocked for normal APK install via ADB.
- This powered-on USB path has now been tested in both active-storage and storage-off states.

Next work item:
- Wait for Innioasis support for a supported ADB/APK route, or move to the explicitly staged MTKClient read-only detection session.
- Do not run `adb install`, Rockbox install, or any firmware write.

## 2026-07-13 - Powered-On Y2 USB/ADB Test

Summary:
- Y2 was plugged in while powered on.
- Windows mounted internal storage as `F:\` and microSD as `G:\`.
- `probe.apk` is present on both volumes.
- Both `probe.apk` copies are identical:
  - size: `12698` bytes
  - SHA-256: `964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56`
- `adb.exe devices -l` returned no devices.
- `adb.exe get-state` returned `error: no devices/emulators found`.
- Windows identified the connection as USB mass storage:
  - `USB Mass Storage Device`
  - `Linux File-CD Gadget USB Device`
  - PNP device: `USB\VID_0BB4&PID_0001\0123456789ABCDEF`

Important interpretation:
- In the current powered-on USB storage state, the Y2 exposes storage only.
- ADB is not exposed in this state, so `adb install probe.apk` is still blocked.
- This confirms the stock USB storage route is not also an ADB route.

Next work item:
- On the Y2, stop/turn off USB storage or safely eject/disconnect/reconnect in a non-storage state, then rerun `00_tools/android-sdk/platform-tools/adb.exe devices -l`.
- If ADB remains absent, the next hardware path is the separately approved MTKClient read-only detection session, not an install or flash.

## 2026-07-13 - Offline Work Completed Until Physical Y2 Is Needed

Summary:
- Updated `00_project_docs/Y2_ROCKBOX_OFFLINE_BUILD_STATUS.md` with the current build result.
- Added `00_project_docs/Y2_READ_ONLY_COMMAND_SHEET.md`.
- Hardened `00_tools/y2_firmware_validator.py` to flag Y1 scatter/preloader markers.
- Confirmed MTKClient help/preflight commands work offline for `printgpt`, `r`, `rl`, `rs`, and `ro`.
- Confirmed local `adb.exe version` works.
- Confirmed Android SDK Platform Tools, Android build-tools 19.1.0, and Android NDK r10e are staged locally.
- Confirmed the patched Rockbox Android tree now reaches `configure` and creates a standalone Android toolchain.
- Confirmed the remaining Rockbox APK build blocker is the Windows host build environment, not a missing Y2.

Important interpretation:
- All useful no-device steps are now complete for this phase.
- The APK build cannot finish in the current shell because NDK `make.exe` is Windows-native and cannot resolve Git Bash `/r/...` paths produced by the no-space `R:` workaround.
- WSL is not installed, no MSYS-compatible `make` was found, no host `gcc` was found, and Chocolatey could not install MSYS2 without elevated permissions.

Next work item:
- Plug in the Y2 for powered-on ADB presence checks with `00_tools/android-sdk/platform-tools/adb.exe`.
- Separately set up WSL/Linux/MSYS2 before attempting the patched Rockbox APK build again.

## 2026-07-13 - Offline Fallback Steps Executed

Summary:
- Added `00_tools/map_android_entrypoints.py`.
- Generated `00_project_docs/Y2_HIDDEN_ENTRYPOINT_MAP.md` and `12_build_outputs/y2-hidden-entrypoint-map.json`.
- Added `00_tools/y2_firmware_validator.py`.
- Validated the official Y2 3.1.7 firmware package in dry-run mode and generated `00_project_docs/Y2_FIRMWARE_PACKAGE_VALIDATION.md`.
- Added `00_project_docs/Y2_READ_ONLY_BACKUP_PLAN.md`.
- Installed Android SDK Platform Tools locally; `adb.exe` version 37.0.0 is now available.
- Patched the local Y1 Rockbox Android source toward a Y2-safe first build and documented status in `00_project_docs/Y2_ROCKBOX_OFFLINE_BUILD_STATUS.md`.

Important interpretation:
- None of these completed steps required the Y2 to be plugged in.
- The official Y2 package validates as a Y2 MT6582/eastaeon82 package and the dry-run write plan is documented.
- Rockbox source is safer now, but an APK was not built because this shell lacks a compatible MSYS/WSL/Linux build environment for the native `make` stage.

Next work item:
- Use `00_tools/android-sdk/platform-tools/adb.exe` for the next physical ADB check when the Y2 is plugged in.
- Set up WSL/Linux/MSYS2 build-host tooling before attempting a Rockbox APK build.

## 2026-07-13 - No Support Response Fallback Plan Added

Summary:
- Added `00_project_docs/NO_SUPPORT_RESPONSE_FALLBACK_PLAN.md`.
- Defined a path if Innioasis support does not reply:
  - controlled ADB checks
  - offline hidden-entrypoint search
  - dry-run Y2 updater validator
  - MBR/EBR-aware read-only backup plan
  - offline Y2-safe Rockbox APK build
  - modified firmware package prototype only after explicit approval

Important interpretation:
- We are not blocked on support, but the fallback path must stay staged.
- The first useful workaround is dry-run tooling and read-only validation, not a flashing attempt.

Next work item:
- Install Android SDK Platform Tools and perform controlled `adb devices` checks.
- Build a dry-run Y2 firmware package validator before considering any firmware write path.

## 2026-07-13 - Y2 Updater / Installer Research

Summary:
- Cloned `y1-community/Innioasis-Updater` into `13_external_tools/Innioasis-Updater` for local inspection.
- Researched how Y1 Rockbox is installed and how Innioasis Updater handles full installs versus fast updates.
- Confirmed current Rockbox-Y1 releases publish `rockbox.apk`, `rom.zip`, `rom_type_b.zip`, and `update.zip`.
- Confirmed current stock-ROM release feed includes a Y2 `rom_y2.zip` asset for firmware 3.1.7.
- Added `00_project_docs/Y2_UPDATER_INSTALLER_RESEARCH.md`.

Important interpretation:
- The Y1 first-install path is a full firmware installer, not just an APK sideloader.
- The updater source already contains Y2 flashing config and Y2 MTKClient offset-write logic.
- Building a Y2 stock restore updater or dry-run package validator is feasible.
- Building a Y2 Rockbox firmware installer is not safe yet because we do not have a validated Y2 Rockbox payload or a proven readback/restore plan.

Next work item:
- If we pursue the updater route, start with a dry-run Y2 package validator and command planner only.
- Keep waiting for Innioasis support on ADB/APK sideload access because that remains safer than firmware-image modification.

## 2026-07-13 - Y1 Dev Mode, Hidden Routes, and Pinhole Research

Summary:
- Researched public Y1 Rockbox/Updater material and compared it with local Y2 firmware findings.
- Rechecked the Y2 Innioasis launcher source for hardcoded routes into Android Development Settings, PackageInstaller, secret-code testing, or standalone MediaTek FileManager.
- Added `00_project_docs/Y1_DEV_MODE_PINHOLE_AND_HIDDEN_ROUTES_FINDINGS.md`.

Important interpretation:
- Y1 Rockbox was generally launched/managed through Y1 Helper, Innioasis Updater, SP Flash Tool, MTKClient, or already-enabled ADB/root flows.
- Public Y1 material does not prove that Y1 stock File Manager launched the Rockbox APK directly.
- The Y2 pinhole is relevant to powered-off firmware restore/update and low-level MediaTek detection, not normal APK install or Developer Options access.
- No obvious Innioasis launcher route to `DevelopmentSettings`, `PackageInstaller`, secret code `4636`, or `com.mediatek.filemanager` was found.

Next work item:
- Wait for Innioasis support response about Y2 ADB/sideload access.
- Do not use the pinhole except for documented official firmware restore/update or an explicitly planned low-level read-only recovery session.

## 2026-07-13 - Stock Y2 UI Inspection Completed

Summary:
- User inspected the stock Y2 UI using the next-device-session checklist.
- Firmware confirmed on-device as `3.1.7`.
- Battery was 69 percent and external microSD was inserted.
- Settings opens, but the visible device info is limited to storage/version details: total 124 GB, used 67.9 GB, available 56.6 GB, system version 3.1.7.
- No build number is visible, so the standard repeated-click Developer Options unlock cannot be attempted.
- Developer options, USB debugging, Security, Unknown sources, and Applications settings are not visible.
- USB settings expose only start-USB-storage behavior; the computer can see internal storage and SD card.
- The main-menu File Manager can browse internal storage and microSD, but `probe.apk` still cannot be opened.
- PackageInstaller does not appear and no error message appears.
- Updated `00_project_docs/PROBE_APK_DEVICE_TEST_CHECKLIST.md` with the full physical inspection result.

Important interpretation:
- The visible stock Settings app is a restricted Y2 surface and does not expose the normal Android routes found offline in `Settings.apk`.
- The visible File Manager path is confirmed to be the same blocked path, not a separate MediaTek FileManager trigger.
- ADB is still blocked from the device side because USB debugging is not reachable from stock UI.

Next work item:
- Send or adapt `00_project_docs/INNIOASIS_SUPPORT_ADB_INSTALL_EMAIL.md` with the concrete 2026-07-13 UI findings.
- Continue offline investigation for hidden activity launch paths, vendor button sequences, or other non-flashing ways to reach Development Settings, PackageInstaller, or standalone MediaTek FileManager.
- Keep the probe APK as the only install candidate and keep Rockbox blocked.

## 2026-07-13 - Next Physical Device Session Prepared

Summary:
- Created `00_project_docs/Y2_NEXT_DEVICE_SESSION_RUNBOOK.md`.
- Created `00_project_docs/INNIOASIS_SUPPORT_ADB_INSTALL_EMAIL.md`.
- Copied the probe build to `12_build_outputs/y2-key-storage-probe/probe.apk`.
- Recorded probe APK SHA-256: `964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56`.
- Checked host ADB availability; `adb` is not on PATH and `adb.exe` was not found in the usual Android SDK Platform Tools locations checked.
- Updated `00_project_docs/PROBE_APK_DEVICE_TEST_CHECKLIST.md` with the prepared artifact and next physical sequence.

Important interpretation:
- The next work is now a physical Y2 UI inspection, not more repeated APK opening through the already-failed launcher file browser.
- ADB remains a candidate path, but the host needs Android SDK Platform Tools before the ADB branch can be tested.

Next work item:
- Use `00_project_docs/Y2_NEXT_DEVICE_SESSION_RUNBOOK.md` during the next device session.
- Send or adapt `00_project_docs/INNIOASIS_SUPPORT_ADB_INSTALL_EMAIL.md` for Innioasis support.
- If USB debugging becomes available, install only `probe.apk`; do not install Rockbox yet.

## 2026-07-12 - Deep Research Through Y2 Firmware Files

Summary:
- Added `00_project_docs/Y2_FIRMWARE_DEEP_RESEARCH.md`.
- Reviewed the official files under `Y2`, including the MT6582 scatter package, installed file inventory, boot/recovery images, Settings, PackageInstaller, FileManager, and Innioasis updater installer.
- Confirmed the Y2 firmware package is a full MT6582 restore/update set, not an APK install path.
- Confirmed boot/recovery default USB config is `mass_storage`, with `ro.secure=1`, `ro.debuggable=0`, and `ro.adb.secure=1`.
- Confirmed `init.usb.rc` contains many ADB-capable USB configurations that start `adbd`.
- Confirmed Settings has an exported Development Settings activity with a standard `enable_adb` checkbox that writes `Settings.Global adb_enabled=1`.
- Confirmed standalone MediaTek FileManager has `MAIN` + `LAUNCHER` and opens clicked files using `ACTION_VIEW` with file URI plus MIME type.
- Confirmed PackageInstaller accepts `VIEW`/`INSTALL_PACKAGE` intents for APK MIME.

Important interpretation:
- ADB and APK installation support are present in the firmware, but the route to trigger them from stock UI remains the blocker.
- The failed physical test likely exercised the launcher-integrated file browser, not necessarily the standalone MediaTek FileManager.
- USB Settings is less promising than Development Settings because it exposes MTP/PTP and dynamic mass-storage/charge/BICR options, not an ADB checkbox.

Next work item:
- Physically inspect stock UI for Developer options, About-device developer unlock, USB debugging, Security/Unknown sources, USB computer connection, and a separate File Manager app.
- Ask Innioasis support for the supported way to enable USB debugging/ADB or launch PackageInstaller/install a normal APK.
- Continue treating Innioasis Updater as firmware recovery/update only.

## 2026-07-12 - Vendor Y2 Flashing Tutorial Reviewed

Summary:
- Reviewed `Flashing-tutorial-y2_v3.1.7-20260601.pdf`.
- Added `00_project_docs/Y2_FLASHING_TUTORIAL_FINDINGS.md`.
- Confirmed the vendor-supported Y2 firmware load path uses Innioasis Updater on Windows.
- Confirmed the process selects the `y2_v3.1.7-20260601` firmware zip, powers the player fully off, uses the bottom reset/power-off pinhole if needed, connects USB, then lets the updater format/update firmware.

Important interpretation:
- This is a full firmware flashing/restore path, not an APK install path.
- The PDF does not mention ADB, Developer Options, USB debugging, PackageInstaller, sideloading, or app install from storage.
- This improves confidence that official firmware recovery exists, but it does not unblock the harmless probe APK install.

Next work item:
- Keep the Innioasis Updater path as official firmware restore/update only.
- Ask Innioasis support about a hidden/supported ADB, USB debugging, PackageInstaller, or APK sideload path.
- Do not use firmware flashing to install Rockbox or the probe APK.

## 2026-07-12 - Y1 Launch/Install Model Researched

Summary:
- Added `00_project_docs/Y1_LAUNCH_AND_INSTALL_FINDINGS.md`.
- Confirmed Y1 Rockbox was not simply launched by opening an APK from File Manager.
- Y1 install/provisioning used Y1 Helper / Innioasis Updater, SP Flash Tool, or manual ADB/root/system-keylayout steps.
- Confirmed the local Y1 Rockbox app declares both `MAIN` + `LAUNCHER` and `MAIN` + `HOME`.
- Confirmed Y1 app build/install targets use `adb install` and `am start`.
- Confirmed public Y1 switching flow is post-install: Rockbox menu can return to stock, and stock-to-Rockbox uses a Back/Menu + Play/Pause long hold.
- Extracted and inspected Y2 `PackageInstaller.apk`, `FileManager.apk`, and `Settings.apk` for install-trigger clues.

Important interpretation:
- The failed Y2 File Manager APK-open test was only a safe install-path probe, not the expected Y1 method.
- Y2 `PackageInstaller.apk` can handle normal APK install intents for `file://` and `content://` APKs.
- The current blocker is finding a reachable stock UI or ADB path that sends that install intent.
- The desired Y2 behavior, normal power-on to stock and MENU-held power-on to Rockbox, is deeper than the first safe APK path and should wait until recovery/install foundations are proven.

Next work item:
- Inspect the real Y2 UI for a separate MediaTek FileManager entry, Security/Unknown sources, Developer options, USB debugging, and About-device developer unlock behavior.
- If USB debugging becomes available, test `adb devices` and then `adb install probe.apk`.
- Keep avoiding Y1 updater packages, Y1 ROMs, flashing, `/system`, `/proc`, root tools, launcher replacement, and boot modification.

## 2026-07-12 - Second Physical Install-Path Test: Internal and SD `probe.apk` Not Launchable

Summary:
- User renamed the probe APK to `probe.apk`.
- User copied `probe.apk` to both the SD card and internal storage.
- Stock File Manager could not open `probe.apk` from either location.
- Center press, right button, and play/pause did not open the APK from internal storage or SD card.
- PackageInstaller did not appear and no unknown-sources prompt appeared.

Important interpretation:
- Both visible storage locations have now been tested with a short APK filename.
- Filename length is no longer a likely cause.
- Stock File Manager does not appear to dispatch APK files to PackageInstaller through the tested physical controls.
- The probe app remains uninstalled, so keycode and storage readout tests remain blocked.
- This still does not justify Rockbox install, firmware updater use, flashing, `/system`, `/proc`, or launcher replacement.

Next work item:
- Stop repeating the same File Manager APK-open path unless a new interaction path is found.
- Inspect the stock UI for a safe settings route to `Unknown sources`, `Developer options`, or `USB debugging`.
- If USB debugging can be enabled safely, test normal Android tooling with `adb devices` and then `adb install probe.apk`.
- If ADB remains unavailable, continue offline investigation of standalone `FileManager.apk` and `PackageInstaller.apk` before further device action.

## 2026-07-12 - First Physical Install-Path Test: SD Card Visible, APK Not Launchable

Summary:
- User copied the probe APK to the root of the SD card and unplugged the Y2.
- Stock File Manager can see the debug APK.
- Center press, play/pause, and right arrow do not open the APK.
- PackageInstaller did not appear and no unknown-sources prompt appeared.

Important interpretation:
- The physical procedure was correct for the first safe install-path test.
- SD-card visibility is confirmed.
- Normal APK install from stock File Manager is still blocked or unsupported through the tested buttons.
- This does not prove the APK is bad; it only disproves this specific launch path so far.

Next work item:
- Superseded by the later internal storage and short-filename `probe.apk` test above.
- Keep avoiding firmware updater paths, Rockbox install, flashing, `/system`, `/proc`, and launcher replacement.

## 2026-07-12 - Offline Pre-Device Plan Implemented

Summary:
- Converted the proposed no-Y2 plan into explicit project docs.
- Added a first physical-device checklist for the harmless probe APK.
- Added baseline Rockbox build notes for the old SDK/NDK/Ant-style build path.
- Added a branch plan that keeps feature ideas separate from the first Y2 Rockbox bring-up.

Important interpretation:
- The Y2 does not need to be plugged in for the current work.
- The next physical step is still only a normal Android install test of the probe APK.
- The first Rockbox APK should wait until the probe confirms real key and storage behavior.
- Future power-lock, wheel-unlock, center-wake, and volume-long-press features stay post-baseline.

Next work item:
- If the user approves a device session later, follow `00_project_docs/PROBE_APK_DEVICE_TEST_CHECKLIST.md`.
- Do not create the baseline Rockbox branch until probe results are recorded.

## 2026-07-12 - Future Feature Backlog Added

Summary:
- Added `00_project_docs/FUTURE_FEATURES.md`.
- Captured future power-button lock, wheel-rotation unlock, center-click wake, and volume long-press track-skip ideas.
- Marked these as post-baseline feature-branch work.

Important interpretation:
- Future lock behavior should be app-level first.
- Do not use `/proc/tpd_keys_enable` for the first lock implementation.
- Do not use root/SU power commands for the first wake implementation.
- Do not mix these features into the first safe Y2 Rockbox bring-up.

Next work item:
- Rename the local trunk from `master` to `main`.
- Keep probe APK and baseline Rockbox bring-up as the immediate path.

## 2026-07-12 - Progress Logs Fully Reviewed

Summary:
- Read all four files in `Progress logs`.
- Added `00_project_docs/MTKCLIENT_TEST_HISTORY.md` to preserve the confirmed MTKClient timeline.
- Clarified that the older DRAM-init blocker is superseded when the official Y2 preloader is used.

Important interpretation:
- BROM handshake works.
- The official Y2 preloader enables DRAM init and DA stage 2 connection.
- eMMC info can be read.
- `printgpt` fails because the Y2 uses MBR/EBR rather than GPT.
- No write/flash/erase/unlock action is justified by these logs.

Next work item:
- Keep Android-hosted Rockbox/probe APK path as the active safe path.
- If future MTKClient work is approved, plan MBR/EBR-aware read-only work instead of more `printgpt`.

## 2026-07-12 - Probe APK Built and Verified

Summary:
- Built `12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk`.
- Verified the APK is signed and contains `classes.dex`.
- Verified manifest basics with Android build tools:
  - package `org.y2rockbox.probe`
  - `minSdkVersion=19`
  - `targetSdkVersion=19`
  - only permission is `android.permission.READ_EXTERNAL_STORAGE`
  - launch intent is `MAIN` + `LAUNCHER`
  - no HOME category
  - no `ACCESS_SUPERUSER`

Important interpretation:
- The probe APK is suitable as the first harmless app artifact.
- It is still not approved for device installation until the user explicitly chooses a normal Android install attempt.

Next work item:
- If approved later, copy the probe APK to visible Y2 storage and test whether stock File Manager/PackageInstaller can open it.

## 2026-07-12 - Y1 Source Review and Probe APK Scaffold

Summary:
- Added the Y1 Rockbox Android fork as a shallow submodule under `11_rockbox_android/rockbox-y1`.
- Inspected the Android manifest, Java glue, and hosted Android button code.
- Documented Y1 fork hazards for Y2: root/SU calls, HOME intent, `/sdcard/.rockbox` assumptions, and Y1-specific keycode swaps.
- Added a minimal `y2_key_storage_probe` Android app to log Y2 key events and read-only storage visibility.
- Added safe install-path notes from offline firmware inventory.

Important interpretation:
- The Y1 fork is a reference source, not something to run on Y2 as-is.
- The first Y2 Rockbox patch should remove root requirements and HOME replacement before any real-device test.
- Offline firmware contains `PackageInstaller.apk` and `FileManager.apk`, so APK install from storage is plausible but not proven.

Next work item:
- Build and verify `y2-key-storage-probe-debug.apk`, then only test install after explicit approval.

## 2026-07-12 - Local Git Repository Baseline

Summary:
- Interpreted `Y2_Rockbox_Codex_Handoff.md`.
- Created the project documentation structure under `00_project_docs`.
- Copied the original handoff into `00_project_docs/handoff`.
- Copied the confirmed device-info note into `00_project_docs/inventory`.
- Added repo-level docs and ignore rules for safe local git use.

Important interpretation:
- The best current porting path is Android-hosted Rockbox, not firmware replacement.
- Stock firmware and recovery must remain preserved.
- Work should proceed through source comparison and harmless test APKs before any launcher or device-modifying work.

Next work item:
- Import or reference Y1 Rockbox Android source and identify the minimal Y2 patch set.

## 2026-07-11 - Handoff State

Summary:
- Official Y2 firmware package was obtained.
- System image was extracted offline.
- Stock `MyLauncher.apk` was decompiled with JADX.
- Button handling, storage roots, lock settings, and player control paths were identified.

Key findings:
- Y2 stock button handling uses ordinary Android keycodes.
- Stock app code still uses many `com.innioasis.y1` package names.
- `/storage/sdcard0` and `/storage/sdcard1` are the important storage roots.
- `/proc/tpd_keys_enable` controls stock lock behavior and must not be written on the real device yet.
## 2026-07-14 - V24 stock lockout build plan after V23 physical debrief

Physical V23 marker files were copied from the Y2 into `Progress logs`:

- `y2_rockbox_v23_boot_authority_marker_physical_root.txt`
- `y2_rockbox_v23_boot_authority_marker_physical_app.txt`

Findings:

- V23 first boot still used `default=ask selected=unset` and launched `Y2BootChoiceActivity`, explaining the visible three-option boot screen.
- The V23 chooser timed out to stock.
- Later V23 boots launched `Y2BootKeyCaptureActivity`, but no center/menu `onKeyDown` events were captured.
- Every V23 key-capture decision in the marker resolved as no-button -> Rockbox.
- Rockbox runtime itself still launches correctly; the problem is boot routing, key capture timing, and stock UI ownership.

V24 direction:

- Remove normal automatic boot fallback to `Y2BootChoiceActivity`.
- Force V24 migrated defaults to no-button Rockbox, MENU stock, Center Boot Settings.
- Register the Rockbox boot router as a high-priority HOME/default activity.
- Extend boot key capture to 6 seconds.
- Add raw `getevent -lt` logging/detection during boot capture.
- Force-stop and attempt to disable stock package `com.innioasis.y2` for Rockbox routes.
- Re-enable and launch stock package for stock routes.

V24 build completed:

- Flash package: `12_build_outputs/y2-rockbox-system-prototype-rom-v24-stock-lockout.zip`
- APK: `12_build_outputs/rockbox-android-y2-v24/rockbox-y2-v24-stock-lockout.apk`
- Resource zip: `12_build_outputs/rockbox-android-y2-v24/rockbox-y2-v24-stock-lockout-full.zip`
- Flash package SHA256: `6EC18B2C59F59AEF675A208DEF6004DC7D3B55CB9ADE0357DACFD79AD09122D0`
- APK SHA256: `B984745214435E96768CCB76C5561307079439BE4E959938CB29FEDE0DD1F9CA`
- Resource zip SHA256: `2F43B04E872C7116692B12347444D0AD69DE9B3CFC9668C58A915D58BAE4B2A5`

Offline validation passed:

- APK injection hash matched.
- 42 native libraries matched.
- `e2fsck` passed.
- Sparse `system.img` has no fill chunks.
- Firmware package shape is valid.

## 2026-07-14 - V25 USB boot-key build after V24 physical debrief

Physical V24 result:

- No-button boot correctly launched Rockbox.
- The old visible media scan popup and language selection screen did not appear.
- Holding Center still launched Rockbox.
- Holding MENU still launched Rockbox.
- V24 marker showed 9 boot decisions, all `detectedButton=no-button`.
- Root `getevent` was denied and normal `getevent` captured no useful button events.
- USB storage was difficult to access because Rockbox foreground reassertion fought the stock USB storage UI.

V25 direction:

- Preserve stock/Y2 USB mass storage; Rockbox does not own USB in this Android-hosted port.
- Stop foreground reassertion from USB/media broadcasts.
- Stop foreground reassertion from `RockboxActivity.onPause()` and `onStop()`.
- Add broader Android key dispatch logging during boot capture.
- Treat early key-up events as held-at-power evidence for MENU/Center/Left/Right/Play.
- Remove stock force-stop from boot key capture start to make the capture window cleaner.

V25 build completed:

- Flash package: `12_build_outputs/y2-rockbox-system-prototype-rom-v25-usb-bootkey.zip`
- APK: `12_build_outputs/rockbox-android-y2-v25/rockbox-y2-v25-usb-bootkey.apk`
- Resource zip: `12_build_outputs/rockbox-android-y2-v25/rockbox-y2-v25-usb-bootkey-full.zip`
- Flash package SHA256: `46A7D88320DAA354C3ED3FA929A61C1FEA425165E7CA8279510F4F12C023C03B`
- APK SHA256: `C43ECE5D02EBF458E84F758DAF11238DFDE58890CE2482FA2B02DBEE2A63D3F3`
- Resource zip SHA256: `7AB95CBCA9ED4A2731865346287DC804B6D6FFE56C479ABCFAC10511B54EED46`

Offline validation passed:

- Rockbox APK build completed.
- Firmware repack completed.
- Firmware package shape is valid.
- Sparse `system.img` has no fill chunks.
- V25 marker target: `y2_rockbox_v25_usb_bootkey_marker.txt`.

## 2026-07-15 - V26 LK wait-window probe build

Physical V26 pre-Android testing showed repeatable button-dependent behavior before Android:

- Normal PreLoader VCOM path: no button, MENU, Left, Volume Down, several combinations, and pinhole release.
- No visible USB event: Centre, Right, Play, Volume Up, Pinhole, and Pinhole+Volume Down.
- Pinhole behaves as reset/power gating, not a boot selector.

Static LK analysis found the likely `boot_mode_select()` path:

- LK offset `0x1620` enters the boot-mode decision routine.
- LK prints the factory/boot-menu key constants and then performs a stock roughly 50 ms wait loop at `0x168e`.
- The loop falls through to the existing boot/charging decision helper at `0x1698`.

V26 build completed:

- Flash package: `12_build_outputs/y2-rockbox-v26-lk-wait-probe.zip`
- Package SHA256: `9525D6730D6FFD2BA5F7A09D03A43A1A2F5FEB03E8C44655D66D9E5F2877806C`
- Build script: `00_tools/build_y2_v26_lk_wait_probe.py`
- Intentional stock difference: `lk.bin` only.

LK patch:

- Offset `0x168e`
- Original bytes: `204607f080fb3128fad9`
- Patched bytes: `42f2107016f05ff9c046`
- Behavior: replace the stock 50 ms LK wait loop with a 10 second LK delay, then resume stock boot flow.

Validation passed:

- `MT6582_Android_scatter.txt` unchanged from stock.
- `preloader_eastaeon82_wet_kk.bin` unchanged from stock.
- `boot.img` unchanged from stock.
- `lk.bin` changed and size remains `242440` bytes.
- Patched disassembly falls through to stock code at `0x1698`.

Test instruction:

- Flash V26 with the normal Y2 flasher/SP Flash Tool boot-chain flow.
- First boot with no buttons held; expect about a 10 second pause before Android/Rockbox starts.
- Then test held buttons from full power-off, holding each input for the full 10 second LK window: MENU, Centre, Left, Right, Play, Volume Up, and Volume Down.

Correction after flasher package check:

- The first V26 LK wait probe zip was too narrow for the existing Y2 flasher and was missing full-package images such as `MBR`, `EBR1`, `recovery.img`, `secro.img`, `logo.bin`, `system.img`, `cache.img`, and `userdata.img`.
- Rebuilt `12_build_outputs/y2-rockbox-v26-lk-wait-probe.zip` as a full-shape package.
- Corrected package SHA256: `9525D6730D6FFD2BA5F7A09D03A43A1A2F5FEB03E8C44655D66D9E5F2877806C`
- Corrected package size: `346808530` bytes.
- Standard validator passed: valid Y2 package shape, SP Flash config OK, missing files `none`, changed files vs official `lk.bin` only.

V26 physical result:

- User reported all tested boots seemed delayed at startup.
- Every route booted stock firmware and showed stock media scanning/rescan prompts.
- Mounted Y2 storage after the test: `F:` internal FAT32 with no label and `G:` FAT32 labeled `SD_CARD`.
- No Rockbox/V23/V24/V25/V26 marker files were found on either mounted volume.
- Interpretation: the LK delay likely executed, but V26 full-shape package used stock `system.img`, so it replaced the Android-hosted Rockbox marker layer and could not record marker evidence.

## 2026-07-15 - V27 LK wait plus Rockbox system build

V27 direction:

- Keep the V26 LK wait-window patch.
- Restore the Rockbox Android/system layer by using the V25 USB boot-key Rockbox `system.img`.
- Keep the package full-shape for the existing Y2 flasher.
- Do not rename the Android marker files for this build; V27 reuses the proven V25 system image, so marker files may still use V25 names.

V27 build completed:

- Flash package: `12_build_outputs/y2-rockbox-v27-lk-rockbox-probe.zip`
- Package SHA256: `0F6774FC6D352DD455A843D480BAB784558E7FD755D3052384E39DB921D246E6`
- Package size: `363978246` bytes.
- Build script: `00_tools/build_y2_v27_lk_rockbox_probe.py`
- Intentional stock differences: `lk.bin`, `system.img`.

Validation passed:

- Missing required files: `none`
- Valid Y2 package shape: `True`
- SP Flash config OK: `True`
- Changed files vs official: `lk.bin`, `system.img`
- Changed critical files vs official: `lk.bin`
- Changed app/payload files vs official: `system.img`

V27 test instruction:

- Flash V27 with the normal Y2 flasher.
- First boot with no buttons held; expect about a 10 second pre-Android delay, then Rockbox should return instead of stock-only firmware.
- Repeat from full power-off with MENU, Centre, Left, Right, Play, Volume Up, and Volume Down held through the full 10 second window.
- After tests, mount storage and search for Rockbox marker files. Expect V25 marker names because the V25 Rockbox system image is reused.

V27 physical result:

- User tested no-button, MENU, and Centre after flashing V27.
- All three routes booted Rockbox.
- The user observed black-screen pauses before Rockbox, consistent with the LK delay being active.
- The old upper-right stock display artifacts remain visible on Rockbox boot and should be addressed in a later display-focused build, not in the current boot-flow work.
- Copied marker files:
  - `Progress logs/y2_rockbox_v27_lk_rockbox_probe_marker_root.txt`
  - `Progress logs/y2_rockbox_v27_lk_rockbox_probe_marker_app.txt`
- Marker interpretation: Android still resolved the tested routes as `detectedButton=no-button`, so the next build must probe below Android.

## 2026-07-15 - V28 LK direct-key timing probe build

V28 direction:

- Keep stock preloader unchanged.
- Keep the V25 Rockbox-capable `system.img`, as in V27.
- Patch LK more aggressively by reading the raw MT6582 keypad memory path directly.
- Use timing as the signal rather than changing boot destinations yet.

V28 build completed:

- Flash package: `12_build_outputs/y2-rockbox-v28-lk-direct-key-timing-probe.zip`
- Package SHA256: `8695846D0AC6F7B3ACD92D7D5275E3BA753BC0F292BD5B6CCF8AC22939D9D5B0`
- Package size: `363979400` bytes.
- Build script: `00_tools/build_y2_v28_lk_direct_key_timing_probe.py`
- Build notes: `00_project_docs/Y2_ROCKBOX_V28_LK_DIRECT_KEY_TIMING_PROBE.md`
- Intentional stock differences: `lk.bin`, `system.img`.

LK patch:

- Patch site: `0x168e`
- Patched site disassembly: `bl #0x399e0; nop; nop; nop`
- Code cave: `0x399e0`
- Code cave patch length: `62` bytes.
- Behavior: always wait 10 seconds in LK, read keypad memory at `0x10011004`, and wait another 10 seconds if any scanned matrix halfword differs from `0xffff`.
- Scanned halfword offsets from `0x10011004`: `0x0`, `0x4`, `0x8`, `0xc`, `0x10`.

Validation passed:

- Missing required files: `none`
- Valid Y2 package shape: `True`
- SP Flash config OK: `True`
- Changed files vs official: `lk.bin`, `system.img`
- Changed critical files vs official: `lk.bin`
- Changed app/payload files vs official: `system.img`

V28 test instruction:

- Flash V28 with the normal Y2 flasher.
- No-button boot should show roughly a 10 second pre-Android pause, then Rockbox.
- A held key that LK can see through raw keypad memory should show roughly a 20 second pre-Android pause, then Rockbox.
- Test no-button, MENU, and Centre first.
- If no-button also takes roughly 20 seconds, the raw scan is too broad or the idle mask assumption is wrong.
- If MENU or Centre takes roughly 20 seconds while no-button stays roughly 10 seconds, V29 can replace timing with real Unlaunch-style route selection.

V28 physical result:

- Failed. After flashing V28, the Y2 could not be powered on normally.
- User will restore stock firmware before testing another Rockbox package.

V28 self-review:

- The package validation proved file shape and patch bytes only.
- It did not prove that the late LK zero-filled region at `0x399e0` is executable/live at runtime.
- It did not prove that raw keypad MMIO reads at `0x10011004` are safe at that exact LK point.
- Likely failure cause is the new LK code-cave thunk, the direct MMIO read, or both.
- Do not repeat the V28 approach. Future LK work must avoid code-cave execution and raw MMIO in the boot-critical path unless separately proven safe.

## 2026-07-15 - V29 recovery-safe debug build

V29 direction:

- Remove all pre-Android patching.
- Keep preloader and LK stock.
- Build a Rockbox Android/system image that writes explicit V29 marker/debug files.
- Use V29 to regain bootable evidence after the V28 failure, not to test final held-button routing.

V29 build completed:

- Flash package: `12_build_outputs/y2-rockbox-v29-recovery-debug.zip`
- Package SHA256: `937C67E99418017F58B1C6EC32C4D06E73A39DC116FC01DB43C74F9C6CE4C411`
- Build notes: `00_project_docs/Y2_ROCKBOX_V29_RECOVERY_DEBUG_BUILD.md`
- Build scripts:
  - `00_tools/build_rockbox_y2_v29_recovery_debug_wsl.sh`
  - `00_tools/build_y2_rockbox_v29_recovery_debug.sh`
  - `00_tools/build_y2_v29_recovery_debug_package.py`
- Intentional stock difference: `system.img` only.

Validation passed:

- Missing required files: `none`
- Valid Y2 package shape: `True`
- SP Flash config OK: `True`
- Changed files vs official: `system.img`
- Changed critical files vs official: `none`
- Changed app/payload files vs official: `system.img`

V29 marker/debug files:

- `y2_rockbox_v29_recovery_debug_marker.txt`
- `y2_rockbox_v29_recovery_debug_snapshot.txt`

V29 test instruction:

- Restore stock firmware first, as planned.
- Flash V29 with the normal Y2 flasher.
- Confirm the Y2 powers on normally.
- Let Rockbox boot.
- Mount storage and collect the V29 marker/debug files.
- Do not treat held-button behavior as a final route test in V29; LK/preloader routing is intentionally stock.

## 2026-07-15 - V29 firmware debug/root physical test

User flashed the firmware-debug/root V29 package:

- Flash package: `12_build_outputs/y2-rockbox-v29-firmware-debug-root.zip`
- Package SHA256: `19E2CBF9163E5652DD924F382D1E0CDE3B860EEF9E0FEF5B5012069E10CE63F4`
- Intentional stock differences: `boot.img`, `system.img`
- Preloader and LK remained stock.

Physical result:

- Device booted.
- Rockbox launched.
- Windows exposed Y2 mass storage and an ADB-class interface.
- USB device ID changed to composite `USB\VID_0BB4&PID_0C03`.
- Mass-storage interface: `USB\VID_0BB4&PID_0C03&MI_00`.
- ADB interface name in Windows: `Y2`, `USB\VID_0BB4&PID_0C03&MI_01`.
- `adb devices -l` saw serial `0123456789ABCDEF`, but state remained `offline`.
- `adb get-state` returned `error: device offline`.
- Drives mounted:
  - `D:` Y2 internal FAT32 storage, about 5.8 GB.
  - `F:` SD card FAT32 storage, about 127 GB.

Collected marker files:

- `Progress logs/y2_rockbox_v29_firmware_debug_root_marker_latest.txt`
- `Progress logs/y2_rockbox_v29_firmware_debug_root_snapshot_latest.txt`

Marker interpretation:

- The `boot.img` property patch succeeded far enough to expose `mass_storage,adb`.
- ADB is not yet usable because the host/device handshake stays offline.
- The Rockbox APK still tries `su -c ...`, but `su` fails with `java.io.IOException: Permission denied`.
- That means this package did not create usable app-level root yet.

USB storage UI observation:

- User observed the stock UI while trying USB storage.
- Marker logs explain this as expected V25/V29 app behavior:
  - `BootState:usbStorageWindow`
  - `Y2StorageReceiver:skip reassert reason=usb-storage-access`
  - `RockboxActivity:onPause no foreground reassert in v25`
  - `RockboxActivity:onStop no foreground reassert in v25`
- This is not evidence that firmware-level routing succeeded or failed.
- It means the current Android/Rockbox layer intentionally avoids reasserting Rockbox while USB mass-storage access is active.

Next implication:

- V29 proved that ramdisk/default.prop modification can affect USB composition.
- The next debug build should focus on bringing ADB online, likely by patching more of the boot ramdisk/init USB properties or `adbd` startup path.
- The actual Unlaunch-style goal still requires early boot work in LK/preloader, not Android foreground control.

## 2026-07-15 - V30 stepped test roadmap and ADB tool check

ADB tools on this PC:

- Preferred project ADB: `00_tools/android-sdk/platform-tools/adb.exe`
- Version: Android Debug Bridge `1.0.41`, platform-tools `37.0.0-14910828`
- Older fallback ADB: `13_external_tools/Innioasis-Updater/assets/adb.exe`
- Older fallback version: Android Debug Bridge `1.0.41`, platform-tools `33.0.3-8952118`
- `adb.exe` is not on PATH via `Get-Command adb.exe`, so use the explicit project path in scripts/tests.

Current device result with preferred ADB:

```text
List of devices attached
0123456789ABCDEF       offline
```

Created a staged HTML test roadmap:

- `00_project_docs/Y2_V30_STEPPED_TEST_ROADMAP.html`

Roadmap principle:

- Do not combine ADB, root, Android launcher behavior, LK probing, logo changes, and system image changes in one flash.
- Next tests should isolate ADB/USB init first.
- Firmware-level Unlaunch-style routing remains the target, but the immediate safe step is to make ADB come online or produce better non-ADB boot markers.

## 2026-07-15 - ADB offline-state handoff review and live checks

Reviewed `Innioasis_Y2_ADB_Offline_State_Codex_Handoff.md`.

New conclusion from that handoff:

- Do not keep retesting whether `mass_storage,adb` can be exposed.
- V29 already proves the composite ADB interface appears.
- The blocker is now host/device ADB handshake failure.

Live checks while V29 Y2 remained plugged in:

- Preferred ADB still reports:

```text
List of devices attached
0123456789ABCDEF       offline
```

- Windows PnP still reports:
  - `USB\VID_0BB4&PID_0C03&MI_00` as USB mass storage.
  - `USB\VID_0BB4&PID_0C03&MI_01` as `Y2`.
- Driver binding for `MI_01`:
  - Service: `WINUSB`
  - INF: `winusb.inf`
  - Driver description: `ADB Device`
  - Provider: Microsoft
  - Driver version: `10.0.26100.1150`
- `adb.exe` is not on PATH, so duplicate PATH ADB is not currently the cause.
- Active server is the repo SDK ADB `37.0.0-14910828`.
- Host ADB keys exist at:
  - `%USERPROFILE%\.android\adbkey`
  - `%USERPROFILE%\.android\adbkey.pub`

Captured logs:

- `Progress logs/adb-offline/adb-trace-20260715-173258.txt`
- `Progress logs/adb-offline/adb-server-log-latest.txt`

ADB trace interpretation:

- Host detects the Y2 ADB interface.
- Host sends `CNXN`.
- USB write repeatedly times out with Windows error `121`:

```text
AdbWriteEndpointSync failed: The semaphore timeout period has expired. (121)
connection terminated: write failed
```

- This points away from a missing ADB interface and away from an obvious bad driver binding.
- Current suspects are device-side `adbd` not responding, endpoint/service instability, old daemon compatibility, or less likely host-key/auth behavior.

Updated roadmap:

- `00_project_docs/Y2_V30_STEPPED_TEST_ROADMAP.html`

Next test decision:

- Do not reflash V29 just to test V29 again.
- The already-flashed V29 is still useful for host-only offline triage.
- Remaining host-only tests before another firmware build:
  1. optionally reset host ADB RSA keys,
  2. test one older official ADB host,
  3. test macOS/Linux ADB if available.
- Next firmware test should be a narrower `boot.img`-only ADB no-auth shell image:
  - `ro.adb.secure=0`
  - `ro.secure=1`
  - `ro.debuggable=1`
  - no root,
  - no `system.img`,
  - no LK/preloader changes.

## 2026-07-15 - V30 ADB no-auth shell test build

Host-only tests completed before the V30 build:

- Older updater-bundled ADB tested:
  - Path: `13_external_tools/Innioasis-Updater/assets/adb.exe`
  - Version: `33.0.3-8952118`
  - Result: Y2 still `offline`
- Preferred SDK ADB restored:
  - Path: `00_tools/android-sdk/platform-tools/adb.exe`
  - Version: `37.0.0-14910828`
- ADB RSA key isolation performed:
  - Original keys backed up to `%USERPROFILE%\.android\adbkey-backup-y2-20260715-174013`
  - New keys generated by ADB
  - Result: Y2 still `offline`

Stock boot ramdisk inspection:

- Stock `default.prop`:

```text
ro.secure=1
ro.debuggable=0
ro.adb.secure=1
persist.sys.usb.config=mass_storage
```

- Stock `init.usb.rc` already contains a `mass_storage,adb` branch.
- That branch writes the USB function, starts `adbd`, and sets `sys.usb.state`.
- V29 therefore did not fail because the `mass_storage,adb` init branch was missing.

V30 build completed:

- Build script: `00_tools/build_y2_v30_adb_noauth_shell.py`
- Output folder: `12_build_outputs/y2-v30-adb-noauth-shell/`
- Flash artifact: `12_build_outputs/y2-v30-adb-noauth-shell.zip`
- SHA-256: `CBB66773A35D6B2C3240783EEFB85DB103A41E4949FCAD58AD01217B3DE0DACA`
- Validation report: `12_build_outputs/y2-v30-adb-noauth-shell-validation.md`
- Validation JSON: `12_build_outputs/y2-v30-adb-noauth-shell-validation.json`

Intentional V30 patch:

```text
ro.secure=1
ro.debuggable=1
ro.adb.secure=0
persist.sys.usb.config=mass_storage,adb
```

Validation result:

- Valid Y2 package shape: `True`
- Changed files vs official: `boot.img`
- Changed critical files vs official: `boot.img`
- Every other required firmware file matches official stock.

Important flashing constraint:

- This test is logically `BOOTIMG` only.
- Do not use a full `FormatAll` restore flow for this test.
- The bundled Innioasis SP Flash XML is a full restore plan and includes destructive `FormatAll`; that is not the desired V30 test action.
- Correct test action is to flash only the BOOTIMG partition or otherwise use a tool path that writes only `boot.img`.

Expected V30 physical result:

- Device boots stock Android/UI because `system.img`, LK, and preloader are stock.
- USB exposes `mass_storage,adb`.
- If secure ADB authentication was the blocker, `adb devices -l` changes from `offline` to `device`.
- `adb shell id` should return `uid=2000(shell)`, not root.

## 2026-07-15 - V30 ADB no-auth shell physical test

User flashed V30 and reported:

- Device booted into stock UI.
- Device was plugged into PC with USB storage active.

Host test result:

```text
adb devices -l
List of devices attached
0123456789ABCDEF       offline
```

Reconnect result:

```text
adb reconnect offline
reconnecting 0123456789ABCDEF

adb devices -l
0123456789ABCDEF       offline
```

Shell result:

```text
adb shell id
adb.exe: device offline
```

Windows USB result:

- Composite USB still appears as `USB\VID_0BB4&PID_0C03`.
- Mass storage interface still appears as `USB\VID_0BB4&PID_0C03&MI_00`.
- ADB interface still appears as `Y2`, `USB\VID_0BB4&PID_0C03&MI_01`.
- Internal storage mounted as `D:`.
- SD card mounted as `F:`.

Captured V30 ADB trace:

- `Progress logs/adb-offline/v30-adb-server-log-20260715-175252.txt`

Trace interpretation:

- Host detects the ADB USB interface.
- Host sends the ADB `CNXN` packet.
- The 24-byte write can succeed, then the 302-byte payload write times out.
- Repeated failure:

```text
AdbWriteEndpointSync failed: The semaphore timeout period has expired. (121)
connection terminated: write failed
```

Conclusion:

- V30 proves that `ro.adb.secure=0`, `ro.secure=1`, and `ro.debuggable=1` are not sufficient.
- The failure is not simply secure ADB authorization.
- The failure is not missing `mass_storage,adb` USB composition.
- The failure is not obviously the Windows driver, because `MI_01` is using WINUSB.
- Next likely causes are stock `adbd` binary/runtime behavior, `adbd` service configuration, endpoint/service instability, or a vendor-modified daemon that does not complete the modern host handshake.

Next firmware direction:

- Stop doing property-only ADB builds.
- Inspect `sbin/adbd` and init service behavior more deeply.
- Compare Y2 stock `adbd` against any Y2 engineering/ATA `adbd` if available.
- If no engineering daemon is available, build a test that changes only the `adbd` service/binary path while keeping kernel, LK, preloader, and system stock.

## 2026-07-15 - V31 ADB daemon injection build

User asked to proceed with ADB tests and safely eject Y2 storage while building.

Safe eject action:

- Requested Windows shell eject for `D:` and `F:`.
- USB composite device remained present for ADB inspection.

ADBD inspection findings:

- Y2 stock boot ramdisk defines:

```text
service adbd /sbin/adbd
```

- Y2 stock `init.usb.rc` starts `adbd` for `mass_storage,adb`.
- Y2 stock boot ramdisk does **not** contain `sbin/adbd`.
- V30 also does **not** contain `sbin/adbd`.
- The only available reference `adbd` in this workspace is from:

```text
13_external_tools/y1_stock_adb_rom_extract/boot.img
```

- That reference `sbin/adbd` is:
  - ELF32 ARM
  - statically linked (`There is no dynamic section in this file`)
  - mode `100750`
  - size `223132`
  - SHA-256 `f64d7916f3a7683d1d72209979013e8c95825e60e0874e9995b304d21a2c1452`

V31 build completed:

- Build script: `00_tools/build_y2_v31_adbd_injected_shell.py`
- Output folder: `12_build_outputs/y2-v31-adbd-injected-shell/`
- Flash artifact: `12_build_outputs/y2-v31-adbd-injected-shell.zip`
- SHA-256: `9BCB10D73CF1736275F5008EA53E80E2F0C29F0FE79E634592ECF9949F03A6AD`
- Validation report: `12_build_outputs/y2-v31-adbd-injected-shell-validation.md`
- Validation JSON: `12_build_outputs/y2-v31-adbd-injected-shell-validation.json`

V31 intentional patch:

- `boot.img` only differs from stock.
- Added `/sbin/adbd` from the Y1 stock ADB reference boot image.
- Kept the V30 non-root ADB properties:

```text
ro.secure=1
ro.debuggable=1
ro.adb.secure=0
persist.sys.usb.config=mass_storage,adb
```

V31 validation:

- Valid Y2 package shape: `True`
- Changed files vs official: `boot.img`
- All other required firmware files match official stock.
- Re-extraction confirmed:

```text
sbin/adbd mode=100750 uid=0 gid=0 size=223132
```

V31 expected physical result:

- Device should boot normally because preloader, LK, and system are stock.
- USB should expose `mass_storage,adb`.
- If missing `/sbin/adbd` was the blocker, `adb devices -l` should move from `offline` to `device`.
- `adb shell id` should return `uid=2000(shell)`, not root.

Important flashing constraint:

- This remains a `BOOTIMG`-only test.
- Do not use a full `FormatAll` restore flow for this test.

## 2026-07-15 - V31 ADB online physical test

User flashed V31 and connected the Y2 to PC.

Result:

```text
adb devices -l
0123456789ABCDEF       device
```

Shell identity:

```text
uid=2000(shell) gid=2000(shell) groups=1003(graphics),1004(input),1007(log),1009(mount),1011(adb),1015(sdcard_rw),1028(sdcard_r),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats) context=u:r:init_shell:s0
```

This confirms:

- Adding `/sbin/adbd` fixed the ADB `offline` failure.
- The ADB USB function was already correct.
- V31 provides normal shell ADB, not root ADB.

Root check:

```text
adb root
adbd cannot run as root in production builds
```

Follow-up shell identity remained `uid=2000(shell)`.

Runtime confirmation:

```text
/sbin/adbd: Permission denied
shell     190   1     4504   236   ffffffff 00000000 S /sbin/adbd
```

Collected baseline logs:

- `Progress logs/v31-adb-online/getprop.txt`
- `Progress logs/v31-adb-online/mount.txt`
- `Progress logs/v31-adb-online/df.txt`
- `Progress logs/v31-adb-online/packages.txt`
- `Progress logs/v31-adb-online/keylayout-list.txt`
- `Progress logs/v31-adb-online/storage-list.txt`
- `Progress logs/v31-adb-online/mnt-list.txt`
- `Progress logs/v31-adb-online/getevent-lp.txt`
- `Progress logs/v31-adb-online/dmesg.txt`

Important live properties:

```text
ro.secure=1
ro.debuggable=1
ro.adb.secure=0
persist.sys.usb.config=mass_storage,adb
sys.usb.config=mass_storage,adb
sys.usb.state=mass_storage,adb
init.svc.adbd=running
ro.product.cpu.abi=armeabi-v7a
ro.build.version.release=4.4.2
ro.build.type=user
SELinux=Enforcing
```

Input devices visible through ADB:

- `/dev/input/event0`: `mtk-kpd`
- `/dev/input/event3`: `mtk-tpd-kpd`
- `/dev/input/event2`: `mtk-tpd`
- `/dev/input/event1`: `ACCDET`

Key layout files include:

- `ACCDET.kl`
- `Generic.kl`
- `mtk-kpd.kl`

## 2026-07-15 - V32 injected-adbd root test build

V31 proved normal shell ADB works. V32 tests root ADB only.

Storage safety:

- Requested Windows shell eject for `D:` and `F:` again before building.
- ADB remained online after eject.

V32 build completed:

- Build script: `00_tools/build_y2_v32_adbd_injected_root.py`
- Output folder: `12_build_outputs/y2-v32-adbd-injected-root/`
- Flash artifact: `12_build_outputs/y2-v32-adbd-injected-root.zip`
- SHA-256: `DE83E22B32F6FF6091AC0B66D445A244A41D92B986EB2AE3E5D0F61479D78801`
- Validation report: `12_build_outputs/y2-v32-adbd-injected-root-validation.md`
- Validation JSON: `12_build_outputs/y2-v32-adbd-injected-root-validation.json`

V32 intentional patch:

- `boot.img` only differs from stock.
- Added `/sbin/adbd` from the Y1 stock ADB reference boot image, same as V31.
- Changed `default.prop`:

```text
ro.secure=0
ro.debuggable=1
ro.adb.secure=0
persist.sys.usb.config=mass_storage,adb
service.adb.root=1
```

Validation:

- Valid Y2 package shape: `True`
- Changed files vs official: `boot.img`
- All other required firmware files match official stock.

Expected V32 physical result:

- Device should boot normally because preloader, LK, and system are stock.
- `adb devices -l` should remain `device`.
- `adb root` should restart adbd as root if the injected adbd honors `ro.secure=0`.
- `adb shell id` should return `uid=0(root)` if root ADB works.

Important flashing constraint:

- This remains a `BOOTIMG`-only test.
- Do not use a full `FormatAll` restore flow for this test.

## 2026-07-15 - V32 root ADB physical test

User flashed V32 as `BOOTIMG` only and connected the Y2 to the PC.

USB and ADB result:

```text
adb devices -l
0123456789ABCDEF       device transport_id:1
```

Both composite USB interfaces enumerated normally:

- `VID_0BB4&PID_0C03&MI_00`: USB mass storage
- `VID_0BB4&PID_0C03&MI_01`: WinUSB Y2 ADB interface

The root request failed:

```text
adb root
adbd cannot run as root in production builds
```

The shell and daemon remained uid/gid 2000:

```text
uid=2000(shell) gid=2000(shell) ... context=u:r:init_shell:s0
shell     194   1 ... /sbin/adbd
```

All V32 root properties applied successfully:

```text
ro.secure=0
ro.debuggable=1
ro.adb.secure=0
service.adb.root=1
init.svc.adbd=running
```

`/proc/194/status` confirmed that the daemon itself had dropped to uid/gid 2000. Its SELinux context remained `u:r:init:s0`.

Conclusion:

- The V32 failure is not a ramdisk-property or USB-composition failure.
- The borrowed Y1 `adbd` binary is a production build that unconditionally drops privileges.
- There is no `su` binary in `/system/bin`, `/system/xbin`, or `/sbin`.
- Adding more root properties will not solve this daemon.

Captured logs:

- `Progress logs/v32-adbd-root-rejected/devices.txt`
- `Progress logs/v32-adbd-root-rejected/id.txt`
- `Progress logs/v32-adbd-root-rejected/adb-root.txt`
- `Progress logs/v32-adbd-root-rejected/getprop.txt`
- `Progress logs/v32-adbd-root-rejected/ps.txt`
- `Progress logs/v32-adbd-root-rejected/adbd-proc-status.txt`

## 2026-07-15 - V33 adbd privilege-drop bypass build

Static analysis used the local Android NDK ARM binutils against the known-working Y1 `adbd`.

Decisive binary finding:

- `adbd` startup routine begins at virtual address `0x9404`.
- The privilege-drop block starts at virtual address `0x9480`.
- It unconditionally performs keep-caps setup, `setgroups`, `setgid(2000)`, `setuid(2000)`, and capability reduction.
- This path has no property-controlled branch around it.

V33 replaces the first four bytes of that block with one Thumb-2 branch:

```text
ELF file offset: 0x1480
virtual address: 0x9480
original bytes:  00 25 08 20
patched bytes:   00 f0 3f b8
instruction:     b.w 0x9502
effect:          skip only the unconditional privilege-drop block
```

The branch was assembled independently with the local ARM assembler and disassembled as:

```text
0: f000 b83f  b.w 82 <target>
```

V33 build completed:

- Build script: `00_tools/build_y2_v33_adbd_privdrop_bypass.py`
- Assembly proof: `00_tools/adbd_root_skip_probe.s`
- Output folder: `12_build_outputs/y2-v33-adbd-privdrop-bypass/`
- Flash artifact: `12_build_outputs/y2-v33-adbd-privdrop-bypass.zip`
- SHA-256: `74CC129C3F878AD42993CE8E4327AB48BF03E5BA330FBFE5F89E803914E13740`
- Validation report: `12_build_outputs/y2-v33-adbd-privdrop-bypass-validation.md`
- Validation JSON: `12_build_outputs/y2-v33-adbd-privdrop-bypass-validation.json`

V33 safety and validation:

- Valid Y2 package shape: `True`
- Only `boot.img` differs from official stock.
- Preloader, LK, system, recovery, partition tables, cache, and userdata remain stock.
- The patched `adbd` re-extracted from the completed `boot.img` with:

```text
size=223132
sha256=4e56087778e322b5b35e0708f1a6c4604b5dc0c3d64bfdadc1ce22b9d759aa17
patch=00 f0 3f b8
```

V33 physical test question:

- Does bypassing the known unconditional privilege drop make `adb shell id` return `uid=0(root)` immediately?
- If successful, `adb root` should report that the daemon is already running as root.

Important flashing constraint:

- Flash V33 as `BOOTIMG` only using `Download Only`.
- Do not use `Format All`, and do not select preloader, LK, system, userdata, or any other partition.
# 2026-08-19 — Bluetooth item 7 reopened for Stock UI

- Expanded physical testing found that accepted Bluetooth V2 passes through
  Rockbox/Android Settings but fails through Stock's private Bluetooth screen.
- Stock sees the saved JBL Flip 6 and remains at `Connecting`; Stock playback
  stays local. The identical bond connects immediately through Android
  Settings, isolating the failure to the Stock frontend rather than the radio,
  bond database, or A2DP service.
- The signed Stock launcher is unchanged from the accepted baseline. Its exact
  private `com.innioasis.y1.bluetooth.BluetoothActivity` uses a separate hidden
  reflective A2DP connection flow.
- Opened isolated branch `beta2/07-bluetooth-stock-ui` from accepted `main`.
  PictureFlow remains committed and untouched on its own branch.
- Stock V1 will preserve the Stock APK and accepted Bluetooth V2 system image,
  then redirect only the broken Stock Bluetooth activity to Android's proven
  Bluetooth Settings with a clean Stock-root Back stack and SD diagnostics.
- Built the deterministic Stock V1 physical-test package at SHA-256
  `E0BD19D122209271F62952286F139AA4BB7A98F35D8C365B40B2F267F1FE9233`.
  Focused validation passes 13/13 and guarded-writer validation passes 9/9.
  Only the route guard in boot and recovery changes from accepted Bluetooth V2;
  the system image, both UI APKs, userdata, kernels, and remaining firmware are
  exact. No device was accessed during build or validation.
- The guarded Stock V1 flash then completed with partition-table and sample
  readback verification. A normal power-on reached the Rockbox root UI.
  Physical testing is parked overnight with the Y2 powered off. Resume at the
  Stock Bluetooth connection and audio-routing gate; do not merge this branch
  until Stock and Rockbox both pass.
- On resume, Stock V1 redirected to Android Settings as designed, but the fresh
  Y2 state did not discover the JBL Flip 6 while a phone did. The Y2 did discover
  an unrelated Tuya device. At the user's request, prepared a complete untouched
  Stock 3.1.7 isolation restore before changing branch code.
- Official Stock source SHA-256 is
  `AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306`.
  Provenance/CRC/13-file verification passes and the protected-range-safe direct
  writer passes 9/9 offline checks with exactly 12 writes and no device access.
# 2026-08-21 — Stock Bluetooth V7 physical test exposes media-scan regression

- Guarded V7 flashing completed with `STEP:DONE`, `PROGRESS:100`, and verified
  legacy partition tables.
- Volume-Up reached Stock language selection and Stock root, but the display
  dimmed after the second haptic and showed about five seconds of black before
  Stock became visible. This remains a final boot-sequence release blocker:
  animation must stay bright and uninterrupted until the selected UI is ready.
- Stock showed no normal media-scan prompt and its Music view was empty with
  the SD card installed. A USB-storage toggle must not be required to trigger
  indexing. The live test is distinguishing SD mount visibility from scanner
  failure before any Bluetooth acceptance decision.
- Item 7 remains open; V7 is neither accepted nor merged.
- Offline extraction rules out payload mixing as the cause. V7 carries the
  exact accepted Rockbox Bluetooth V2/Stock V3 system image; its Stock launcher,
  Bluetooth, MediaProvider, and Settings APK/odex pairs match official Stock
  byte-for-byte, and userdata is the official Stock sparse image. Files can see
  the SD music, proving mount success. The remaining delta is the V6/V7
  `SW_REBOOT` route's explicit `MainActivity` handoff versus Stock's older
  natural HOME/Splash/receiver startup. SD diagnostics will determine whether
  the first-use scan or boot receiver was missed before V8 changes that route.

# 2026-09-13 — Beta V2.5 V8 root cause proven; V9 ready for physical test

- V8 reached Rockbox root only at about 80 seconds and exposed a glitched title
  frame plus upper-right artifacts at about 70 seconds. Screen sleep passed.
- The complete V8 internal-storage capture was copied and hash-inventoried under
  `build-intermediates/beta-v2.5-v8-physical-20260913/`.
- Logcat proves Android had already launched Rockbox HOME before V8 ran three
  `pm enable` operations on `org.rockbox`. Each emitted `PACKAGE_CHANGED`; the
  first force-stopped and killed the foreground Rockbox process. The old guard
  then released presentation at uptime 66.22 on its hard timer without a title
  record. This, not an unexplained framework restart, caused the failure.
- Built V9 from frozen V7. It changes only the route and presentation scripts in
  boot/recovery, never mutates `org.rockbox` during Rockbox startup, dispatches
  as soon as Package Manager is usable, keeps one bounded post-framework
  reassert available, and requires an authenticated title or proven foreground
  activity before releasing the animation.
- Exact V9 test artifact SHA-256 is
  `ab76b7a4c4715f768b4ba0669d05d0393a6e9ded419c5a2f250cc15cf1214222`.
  Consecutive builds are byte-identical and focused validation passes 41/41.
- The locked writer plan permits only five state-preserving writes/readbacks:
  UBOOT, BOOTIMG, RECOVERY, LOGO, and ANDROID. It excludes userdata, FAT,
  preloader, partition tables, cache, and protected device state.
- V9 remains test-only and unpublished. The next step is one guarded physical
  in-place update test with no MicroSD card, followed by capture of the two
  small internal V9 timeline files.

# 2026-09-13 — V17 live ADB failure captured; V18 route handoff repaired

- V17 is physically rejected. On the failed boot, Rockbox was resumed and
  focused and had published a valid current-boot protocol-v3 title record, but
  `y2.firmware.effective_route` was blank. The presentation guard therefore
  left bootanimation running indefinitely over a healthy Rockbox activity.
- The V17 dispatcher wrote that volatile property once without verification;
  the guard did not use the root-owned current-boot route record as fallback.
- V18 now verifies the completed atomic route record and adds bounded set/get
  verification before route dispatch. Its presentation guard accepts the
  root-owned route record only when both boot ID and physical route match the
  current boot, clears stale in-memory route state before each resolution, and
  keeps validation/property healing active throughout the Rockbox session.
- V18 changes only the route and presentation scripts in boot/recovery. The
  complete Stock 3.2.0 system image and all other V17 payloads remain exact.
- Package SHA-256 is
  `387608c01c09db8055040e119da1720f07762d66922ec938357b3e4e90d87f7b`.
  The current-boot route record now also governs USB monitoring and conflicting
  nonblank route properties are healed rather than trusted. Focused validation
  passes 48/48. Both current and legacy manifest
  fields now bind the same decoded/sparse Stock 3.2.0 image identities. The guarded plan remains five
  state-preserving writes/readbacks with no preloader, table, cache, userdata,
  FAT/MicroSD, whole-USER erase, format, or protected-range access.
- V18 remains test-only and unpublished. Next is a plugged-in live ADB boot
  test, followed by one unplugged cold-boot presentation gate if it passes.

# 2026-09-23 — Reset RC2 runtime passes; RC3 repairs consumed title dwell

- RC2 completed its guarded five-target flash and all full readbacks. Physical
  testing passed roughly 29-second Rockbox root, artifact-free root, timeout,
  centre wake, sleep/wake, USB entry/exit, clean unplug and foreground
  persistence. It failed only because the Rockbox title was not visible.
- Current-boot logs prove six successful cleanup commands each paid RC2's
  generic one-second polling delay. Cleanup acknowledged at uptime 26.17 and
  title-gate release followed at 27.20, after the native title dwell expired.
- RC3 is built from the exact RC2 package. It arms cleanup immediately after
  current-boot dispatch, uses direct completion waits with independent
  three-second watchdogs, and removes the extra post-ack settle. Only the route
  and guard scripts in boot/recovery change.
- Deterministic RC3 package SHA-256 is
  `e2e9203c08893d5ec7c0131e174e1ad3ed7247e77a4f9838dd4880269a1a647a`.
  Focused validation and both guarded-writer offline plans pass. RC3 remains
  local, test-only and unpublished pending one physical title-timing gate.

# 2026-09-23 — Reset RC3 isolates real Package Manager latency; RC4 ready

- RC3 completed the guarded five-target flash with all full readbacks passing.
  It reached an artifact-free, responsive Rockbox root at 29 seconds; screen
  timeout, centre wake and power sleep/wake passed. The title was not visible.
- Live current-boot evidence places dispatch at uptime 18.01, cleanup start at
  18.07, native title request at 20.23, cleanup ACK at 23.28 and presentation
  release at 23.35. The five sequential real `pm disable` CLI startups—not an
  artificial sleep—consumed the remaining title dwell.
- RC4 preserves the exact fully read-back RC3 candidate and runs only the five
  independent component disables concurrently. It joins and validates every
  result before the single force-stop and ACK. All per-command watchdogs,
  current-boot checks, fail-open bounds and stock-route behavior remain intact.
- Deterministic RC4 package SHA-256 is
  `3c154a219b4e44da909ef29446b8aa64e91a12282a29d47dc21c6e65ac9c66a8`.
  Focused validation and both guarded offline plans pass. RC4 remains local,
  test-only and unpublished pending one physical title-timing gate.

# 2026-09-23 — Reset RC4 passes the complete Rockbox physical gate

- The exact RC4 candidate completed all five guarded writes and byte-for-byte
  full readbacks, including the 820 MiB decoded Stock 3.2.0 Android image.
- Cold boot displayed a clean Rockbox title with no upper-right artifacts and
  reached responsive Rockbox root at 29 seconds. Screen timeout, centre wake,
  power sleep/wake, artifact-free USB entry, USB exit, clean Rockbox return and
  unplug foreground persistence all passed.
- Captured current-boot evidence proves parallel cleanup began at uptime 17.95,
  all five disables returned exit 0 by 19.12, force-stop/ACK completed at
  20.03, and the authenticated title released at 21.33. RC4 recovered about
  3.25 seconds over RC3 and now releases inside the native title dwell.
- RC4 remains local and unpublished. One exact-candidate Stock-route boot must
  still confirm Stock UI version 3.2.0 and timeout/wake behavior before the
  overall Beta V2.5 candidate can be considered physically complete.

# 2026-09-23 — RC4 round-trip failure isolated; RC5 ready for physical test

- RC4 subsequently passed Stock 3.2, responsiveness, timeout, centre wake and
  power sleep/wake, but failed Stock-to-Rockbox: root appeared only at about 75
  seconds after the presentation guard's global bound.
- Captured evidence proves the current-boot root-owned route record remained
  valid and Rockbox launched at uptime 17.82, while the volatile effective
  route property disappeared. Cleanup rejected revalidation and held a healthy
  Rockbox behind the animation.
- RC5 makes the durable current-boot record authoritative in both the route
  worker and presentation guard, verifies boot ID and physical route, heals
  the volatile property, and clears loop-local route state before resolution.
- RC5 changes only the route and guard scripts inside boot/recovery relative to
  the read-back RC4 package. Stock 3.2, LK, logo, scatter, kernels and all other
  content remain exact.
- Deterministic RC5 package SHA-256 is
  `eaaddacc76e8a07bddbbbc8f87867c28eabbc10b5487dfbead9cb89e77ad8bb9`.
  Focused validation and both guarded offline plans pass. RC5 remains local,
  test-only and unpublished pending the complete Rockbox, USB, Stock and
  Stock-to-Rockbox physical gates.

# 2026-09-23 — Reset RC5 passes the complete Beta V2.5 physical gate

- The exact RC5 candidate completed its guarded five-target flash and full
  byte-for-byte readback of UBOOT, BOOTIMG, RECOVERY, LOGO and ANDROID.
- Normal Rockbox boot showed a clean title and animation, no upper artifacts,
  and responsive root at 28 seconds. Timeout, centre wake, power sleep/wake,
  USB detection/exit and unplug foreground persistence passed.
- Stock reported system version 3.2 and passed responsiveness, timeout, centre
  wake and power sleep/wake.
- The decisive Stock-to-Rockbox round-trip also showed a clean title and
  animation, no upper artifacts, and responsive root at 28 seconds.
- Boot ID `992aef99-dbc7-4a47-8771-f2d74626ecb6` proves the intended repair:
  the volatile effective route was blank, RC5 healed it from the valid durable
  record at uptime 4.83, cleanup/ACK completed at 20.29, and the title released
  at 21.64 instead of falling through the 75-second bound.
- Package SHA-256 remains
  `eaaddacc76e8a07bddbbbc8f87867c28eabbc10b5487dfbead9cb89e77ad8bb9`.
  The candidate is frozen locally and remains unpublished pending explicit
  release promotion.

# 2026-09-23 — Reset RC5 runtime baseline frozen; public delivery gate remains open

- Frozen reset RC5 as the accepted Beta V2.5 runtime baseline in
  `config/y2-beta-v2.5-current-runtime-baseline.json` without changing its
  physically tested bytes.
- Recorded the complete release-safety acknowledgement and upstream Updater CE
  audit in
  `00_project_docs/P20_20260923_V25_RELEASE_QUALIFICATION_AND_UPSTREAM_STATUS.md`.
- The T470 independently reproduced RC5 size and SHA-256 from an isolated
  checkout. It also exposed that the current RC5 validator is macOS-coupled,
  so Windows delivery remains a failed gate until a native guarded installer
  is built and physically qualified.
- Generic `rom_y2.zip` publication remains blocked: Updater CE 2.0.4's public
  Windows full-ROM route uses `Format All + Download`, which is incompatible
  with the five-target state-preserving RC5 contract.

# 2026-09-23 — RC5 release wrapper and both guarded platform routes pass offline

- Derived byte-identical Mac and Windows `UPDATE-ONLY` assets directly from
  the accepted RC5 payloads. Each is 361,550,344 bytes with SHA-256
  `7711d46a9ae259bf2d3960fdaabeb2c4e69fb7f450594391969028f3f9de3cf8`.
- Independent review caught and repaired a stale baseline selector which made
  Stock 3.2.0 impossible to confirm. The corrected T470 checkout at
  `bd5fd6b6446bc7566119ce8b0b1032a9bbab9473` passed Python compilation and all
  40 updater tests with its exact Windows archive explicitly injected; there
  was no platform-path skip. The candidate hash was reproduced again.
- Rebound the Mac Class A launcher from the obsolete V5 candidate to the exact
  RC5-derived release archive and accepted RC5 five-write/full-readback chain.
  Its repeatable offline validator passes 8/8 without device access.
- Public discovery remains intentionally disabled: neither asset is named
  `rom_y2.zip`, because the public generic route is still unsafe for a Class A
  update. Next is the clean Stock 3.2 to V2.5 physical test on macOS, followed
  by the same physical test on Windows.
