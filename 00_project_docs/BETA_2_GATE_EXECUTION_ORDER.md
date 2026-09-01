# Beta V2 Gate Priority Table

Date: 2026-09-01

Status: **RUNTIME ACCEPTED; PUBLIC INSTALLER RELEASE BLOCKED**

The 2026-09-01 public-updater failures add P18 as a mandatory post-runtime
release gate. P17 proves the runtime only through the guarded five-target
writer. It does not approve a public firmware ZIP, Updater CE, manufacturer
updater, or community mirror. Read
`BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md` before any further release build.

Fastboot and the simultaneous-volume chord are outside Beta V2 scope. They
are not features or test gates and do not block progression. The supported
installation/recovery lane remains the guarded updater and powered-off pinhole
procedure.

Original gate numbers remain stable in branch names. `P01`–`P18` define current
integration priority.

| Priority | Gate label | Branch | Status |
|---|---|---|---|
| P01 | Bluetooth: combined Rockbox + Stock | `beta2/07-bluetooth-stock-ui` | **Merged** |
| P02 | Centre-button screen wake | `beta2/10-centre-button-wake` | **Merged** |
| P03 | Now Playing navigation | `beta2/11-now-playing-navigation` | **Merged** |
| P04 | Boot Settings and route persistence | `beta2/13-boot-settings-route-persistence` | **Merged** |
| P05 | Time/date final regression | `beta2/05-time-date-persistence` | **Merged** |
| P06 | Wheel vibration final regression | `beta2/06-wheel-vibration-intensity` | **Merged** |
| P07 | USB first-connect final regression | `beta2/02-usb-first-connect` | **Merged** |
| P08 | USB storage lifecycle final regression | `beta2/03-usb-storage-lifecycle` | **Merged** |
| P09 | User data flow and configuration preservation | `beta2/09-user-data-config-preservation` | **Merged** |
| P10 | Track seeking: hold Previous/Next | `main` (V90–V93 lineage) | **Merged** |
| P11 | PictureFlow artwork interoperability and cache | `beta2/08-pictureflow-cache-artwork` | **Merged** |
| P12 | Volume long-press track skipping | `beta2/12-volume-long-press-skip` | **Merged** |
| P13 | FM radio | `beta2/14-fm-radio-clean-v15` | **Deferred to Beta V3** |
| P14 | Boot sequence, feedback, and presentation | `beta2/01-boot-feedback-presentation-final` | **Merged** |
| P15 | Final Stock-overlay and cross-route regression | `beta2/04-rockbox-stock-overlay-suppression` | **Merged** |
| P16 | Stock rollback and recovery | `beta2/15-stock-rollback-recovery` | **Merged** |
| P17 | Final full-build and release evidence | `beta2/16-final-release-evidence` | **Passed and merged** |
| P18 | Public updater and distribution-path safety | `hotfix/beta-v2-public-updater-full-install` | **Release blocked; incident contained, safe update path not built** |

`Merged` records an accepted focused result whose branch work is contained in
`main`. A final integrated regression may still remain before release.
`Ready for integration` means branch work exists but integration, rebuild, or
required physical acceptance remains open.
`Ready for test` means an exact focused candidate is built and validated but
still requires its approved physical gate. `Deferred to Beta V3` means the work
is preserved and still in progress but does not block the remaining Beta V2
gates. P15 retains its earlier pass as
historical evidence and is intentionally not started as the final release check.

Integrity V3 passed its focused physical gate and is the accepted development
baseline for P11 onward. Its exact package SHA-256 is
`0e800fdbc28231dbf3dea3b64580cd3799b03ce290396eb7b8098d21f3e9f35c`;
implementation commit is `66175e47de63d2ed047629e3ddc92976bb17a1eb`;
and Rockbox submodule commit is
`fc7e0796b52a850b0672b15185dfed9980375c85`. P11's V3 candidate was rebuilt
twice from that exact baseline at SHA-256
`6bdea5a57e7ad5a598abfffc562fe56eb6b5f30fc85ce406b64e5ed80940e9aa` and
passed Integrity V3 `20/20`, the legacy-named P10 PictureFlow validator `17/17`,
guarded writer `7/7`, and execution wrapper `7/7`.

V3 then failed physically at PictureFlow load stage 5 with `Could not load the
empty slide`. Preserved internal-cache evidence proved that a stale 92,168-byte
legacy `emptyslide.pfraw` remained in place while the plugin reset its cache
version to zero. V3 is rejected and must not be reused.

P11 V4 incorporated current `main` `496810f...` and repaired stale
derived-cache replacement, but its physical result was invalidated by a runtime
deployment mismatch. The installed `pictureflow.rock` remained the older
`405d1815...1af5` plugin because the persistent resource marker was still
version 25; the packaged V4 plugin `523ecaad...55e5` never ran. Repeating the
same stage-5 error therefore did not test the V4 repair.

P11 V5 physically proved exact plugin deployment but failed at stage 5 with one
empty-slide decoder failure. V6 makes both companion bitmaps mandatory Android
resources, advances the marker to 27, rejects legacy cache data with `PFR7`,
records the exact decoder/probe results, and generates a deterministic blank
slide if decoding still fails. Its exact twice-reproduced candidate SHA-256 is
`c27250cb88a9ca170c9ef1bbb3df40e53fd92846274c950c28eac31e53ca859f`.
Integrity V3 passes `20/20`; P11 V6 validation passes `19/19`; guarded writer
and execution wrapper pass `7/7` each. P11 remains **Ready for test**.

V6 physically passed stage 5 and opened the carousel, but failed cover
retention: scrolling only a few albums evicted a real decoded cover and exposed
a black slot while it reloaded from PFRAW. V7 raises the Android plugin buffer
from 512 KiB to 4 MiB, protects the current cover plus three on each side, uses
cache version 8 / `PFR8`, and packages the 192x192 SPYCE missing-art cover under
resource marker 28. Its twice-reproduced candidate SHA-256 is
`f623edad471b2014800ccc1ffa4a38f6bfff281bf6404cb0e81306d08494d1b3`.
Focused validation passes `20/20`; guarded writer and execution wrapper pass
`7/7` each. P11 remains **Ready for test** on V7 only.

V7 physically opened a functional carousel without the former stage-5 failure.
The project owner accepted PictureFlow's fundamental operation for Beta 2 and
deferred faster adjacent-cover loading to Beta 3. V7 did not display the
requested SPYCE missing-art artwork: its 192x192 alpha-capable 32-bit BMP fell
through the Rockbox decoder path to the deterministic black fallback. V8 changes
only that asset contract and the identities needed to force its installation:
the exact same opaque pixels are stored as an uncompressed 24-bit Windows BMP,
cache version 9 / `PFR9` invalidates the derived black slide, and resource marker
29 forces extraction. Its twice-reproduced candidate SHA-256 is
`227c3eded0eee1e90d5dbfe9e56f979aa4aecb2ffc25619d4510810f15557768`.
Focused validation passes `21/21`; guarded writer and execution wrapper pass
`7/7` each. P11 remains **Ready for test** on V8 only; adjacent-cover preload
speed is not a Beta 2 acceptance gate.

V8 then flashed with `STEP:DONE` / `PROGRESS:100`, Rockbox reached a responsive
root, and PictureFlow opened its functional carousel. The missing-art slide
remained plain black. The project owner accepted P11 for Beta 2 on the proven
functional carousel and explicitly deferred both the branded SPYCE missing-art
slide and faster adjacent-cover loading to Beta 3. P11 is **Passed and merged**;
those two deferred polish items must not reopen the Beta 2 gate.

P12 V5 physically passed enabled and disabled short/held Volume behavior in
both awake and sleeping states, option persistence, and Stock route isolation.
It is merged into local `main` at `7feefb77eaa6b78d4f5ee75309c763b3e1ad3bfc`.
Screen-off Play/Pause is separate deferred Beta V3 work and does not reopen P12.

P14 V7 physically established the stable benchmark. `IMG_3127.MOV` shows first
visible SPYCE at about 2.73 seconds, motion at about 10.4 seconds, and a clean,
responsive Rockbox root at about 26.48 seconds. The animation remained smooth
and at one brightness, the handoff had no black gap or artifact, and short-Power
sleep/wake worked. V7 did not visibly expose the required Rockbox title. Its SD
chronology proves why: the guard released the animation about 1.235 seconds
after title publication, leaving only about 85 ms of V7's 1.25-second native
title hold before root drawing.

P14 V8 retains V7's physically proven route, animation, brightness, haptic,
sleep/wake, and clean-root logic byte-for-byte. It changes only the native title
hold from 1.25 to 2.5 seconds, providing a predicted 1.265 visible seconds after
the measured guard delay and a predicted root time of about 27.73 seconds. The
complete package rebuilt byte-identically twice at SHA-256
`3feb37a830a10b9677145b4282415f46a5017f475d69a6629e7848d0be91e689`.
Focused validation passes `27/27`; its hash-bound five-target writer passes
`7/7`. V8 is ready for physical testing and is not yet accepted.

P14 V8 then physically passed on that exact candidate. `IMG_3128.MOV` records
first visible SPYCE at 2.9 seconds, continuous motion from 10.8 seconds, the
complete title from 25.8 through 27.9 seconds, and clean responsive root at
28.0 seconds. No dimming, black gap, freeze, restart, artifact, or title pixel
contamination is visible; navigation and repeated short-Power sleep/wake work.
Returned SD evidence authenticates the title release and native root signal,
records the one-shot final haptic and no rapid Rockbox failure, and confirms
preserved configuration/database/resources. The project owner accepted the
roughly 2.1-second readable title dwell inside the hard under-30-second gate.
P14 and P15 are passed and merged; P16 subsequently passed and merged.

P15 V1 is a deliberate no-runtime-delta regression candidate built from current
local `main` `2ce18f46ff99315360d57ab5fcc2fafd6d0a0d33`. Every firmware payload is
byte-identical to the physically accepted P14 V8 runtime already installed on
the Y2. The package rebuilt identically twice at SHA-256
`94076154e3ce383323dd3ea115fe4296e4b1b25ef0ea6ae86cb51325b2d0e467` and
passes its focused validation `16/16`. No reflash is required before the P15
physical matrix. P15 is not passed until Rockbox, its complete USB lifecycle,
Volume-Up Stock, Volume-Down Boot Settings, saved-route dispatch, sleep/wake,
and cross-route isolation all pass without an upper-right artifact, Stock
overlay, black stranding, or Y1 crash popup.

P15 V1 then failed the integrated USB return. Rockbox boot and sleep/wake
passed, but macOS eject/device return exposed upper-right vendor artifacts and
physical unplug produced `Unfortunately, Y1 has stopped`. SD evidence isolates
the regression: P14 retained the accepted V6 cleanup mailbox and unchanged
privileged broker, but its replacement presentation guard removed the
long-running broker `ready|poll` loop and exited at title release. Cleanup
request `56433856` therefore timed out. P15 V2 is restricted to restoring that
post-presentation broker loop in the identical boot/recovery guard; the passed
P14 presentation, Overlay V7 USB latch, system image, Stock payload, cache and
userdata remain unchanged.

P15 V2 restores that post-presentation broker lifecycle without changing the
accepted P14 presentation or Overlay V7 USB guard. Only
`sbin/y2v40routeguard.sh` differs inside `boot.img` and `recovery.img`; all
other firmware runtime members are exact P14 V8. The candidate rebuilt from
source commit `77ccfc06182e1e3770a9b3d5e5942009a31ea3ba` at SHA-256
`abcc0fe6bd61bd7ccfa805e76718cacf852d867f8d85c69afa493b405e36bad5`,
passes focused validation `20/20`, and its hash-bound state-preserving writer
passes `5/5`. No device was accessed. V2 is ready for the full P15 physical
matrix and is not yet accepted.

P15 V2 then passed the accepted P14 boot, sleep/wake, USB return/unplug,
Stock-route and saved-route checks, but failed while Rockbox USB Storage was
actively enabled: the vendor upper-right status artifacts appeared and stayed
visible. The equivalent active Stock USB screen was clean, so this is not an
unavoidable SystemUI limitation. Returned SD evidence confirms V2 eliminated
the V1 cleanup timeout and crash popup; the remaining gap is that hidden-Stock
cleanup is requested only after USB return, never at active Rockbox USB entry.
One Volume-Down cold boot also looped before Android logging and needed a
pinhole reset, although the immediate retry passed. P15 V3 must add narrowly
scoped active-Rockbox-USB vendor suppression, preserve Stock and the accepted
return/session-latch behavior, and repeat the Boot Settings cold-boot check.
Evidence is preserved in
`Progress logs/p15-v2-physical-failure/evidence-summary.md`.

P15 V3 closes that active-session gap in the existing root USB guard. Relative
to rejected V2, only `sbin/y2v39usbguard.sh` changes in `boot.img` and
`recovery.img`: Rockbox now suppresses the vendor process before SystemUI USB
Storage is exposed and whenever it reappears throughout the latched cable
session and five-poll rearm window. Stock cannot enter the new path; V2's P14
presentation, persistent return broker, system image, Stock payload, cache and
userdata remain exact. The candidate reproduced twice at SHA-256
`d6c9319550b681db007ca0bd86f0ae4fa998b8b54e57db0d66796deb87983ba5`,
passes focused validation `19/19`, and its hash-bound state-preserving writer
passes `5/5`. The exact candidate then passed the complete physical matrix:
active Rockbox USB remained artifact-free beyond ten seconds, disable/unplug/
reconnect stayed clean, Stock remained isolated, three consecutive cold Boot
Settings entries passed, saved Stock/Rockbox dispatch passed, and final
sleep/wake passed. Evidence is preserved in
`Progress logs/p15-v3-physical-pass/evidence-summary.md`. P15 is accepted and
merged into `main`. The visually imperfect final power-down animation is explicitly
deferred to Beta V3 and does not reopen this Beta V2 overlay gate.

P13 FM did not pass. Its later isolated driver, firmware, antenna-mode and
headphone tests remained on `beta2/14-fm-radio-clean-v15`; none of that rejected
implementation is merged into `main`. The tuner accepted power, tune and
long/short antenna commands but never received a valid RF signal, and two wired
headphone pairs made no measurable difference. Investigation is preserved at
P13 commit `d8ae1e8` and deferred in progress to Beta V3. It resumes when
Innioasis releases a Y2 software version with demonstrably working FM radio.

P16 V1 established the deterministic recovery-control design on accepted `main`
`f24999288f5d6968a2d49747a7395258fe54afdd`. It does not introduce another
runtime delta or a one-click chained flash. Instead, it hash-locks the official
Stock 3.1.7 package, the exact physically accepted P15 V3 package, the proven
single-process guarded writer, and a separate read-only protected-range reader.
The control package reproduced byte-identically twice at SHA-256
`678c815e720f746c3329d13a292fcbbefd5864a0fabaf105903330df57ccf12b`
and passes focused offline validation `16/16` with no device access. Its
physical sequence is deliberately gated: capture protected ranges; guarded
Stock rollback; capture and compare; pass Stock regression; reinstall accepted
P15; capture and compare again; then pass the complete route/USB regression.
The corrected V2 control package reproduced byte-identically twice at SHA-256
`52c3b0a6c18f64505266a91340f3dacc08140c801ad69c33575996be7fb2d6bc`
and retained the `16/16` offline pass. Its complete physical sequence passed:
both isolated installer comparisons were byte-identical, official Stock and
accepted Rockbox regressions passed, no-button Rockbox reached clean root in 28
seconds, both USB lifecycles passed, and three Boot Settings cold boots plus
saved Stock/Rockbox dispatch passed. P16 is accepted; evidence is preserved in
`Progress logs/p16-v2-physical-pass/evidence-summary.md`. Private device-unique
protected snapshots remain uncommitted and unpublished. P17 may now begin.

Later branches may be integrated before earlier priorities when they add no
conflicting runtime delta and the project owner accepts existing physical and
offline evidence. Runtime-changing candidates still require ordered integration
and exact combined-candidate validation.

## Order rationale

- P09 establishes the preservation inventory and comparison flow before more
  test packages are installed. P17 must repeat the complete preservation proof
  on the final package.
- P10 records the already-integrated, physically proven track-seeking feature.
- P11–P12 complete the bounded Beta V2 application features. P13 FM is deferred
  to Beta V3 and does not block the remaining Beta V2 gates.
- P14 intentionally follows the feature work because boot changes cross route,
  process, system-image, and presentation boundaries.
- P15 is the final combined Rockbox/Stock overlay regression after boot work.
- P16 proves rollback/recovery on the integrated candidate, then P17 performs
  the deterministic runtime build and collects guarded-writer evidence.
- P18 separately proves package and installer safety through every exact public
  distribution path. P17 cannot waive or substitute for P18.

## Test-build baseline rule

Every new physical-test build must contain the integration owner's latest local
`main` commit. The integration owner merges accepted work into `main`, then
merges that baseline into each active feature branch. Branch agents must verify
`git merge-base --is-ancestor main HEAD` exits `0` immediately before building
and record both full commit hashes with the candidate. A candidate built before
`main` advances is superseded until it is rebuilt and revalidated.

The integration owner may retain an exact candidate across a later
documentation-only `main` advance after auditing the complete changed-file
list. The exception is valid only when source, scripts, configuration,
manifests, submodule pointers, firmware inputs, validators, and artifact locks
are unchanged. The earlier Beta V2 naming/table update after the P11 V3 build
met that narrow condition. The 2026-08-22 Centre-context keymap change does not;
it explicitly supersedes the former hash-locked PictureFlow candidate.

The ancestry check is necessary but not sufficient. The current artifact lock
is `config/y2-beta2-current-accepted-baseline.json`. Until another baseline is
physically accepted and that lock is intentionally advanced, every candidate
must use the exact Integrity V3 package as its firmware input and retain its
submodule fixes. Rebuilding from V99/V88, the P09 package, Integrity V2, or the
old PictureFlow package is prohibited even if Git ancestry appears correct.
