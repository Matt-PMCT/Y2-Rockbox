# Integrity Baseline V3 Physical Pass and P10 Handoff

Date: 2026-08-21 (Australia/Sydney)

Status: **Physically passed; accepted development baseline on `main`;
PictureFlow unblocked**

Priority note: this historical handoff keeps its original P10 filename and P10
references. PictureFlow is now **P11** after the already-merged Track Seeking
feature was inserted at current P10.

## Decision

Integrity Baseline V3 is the mandatory starting point for PictureFlow and every later
Beta V2 candidate. It supersedes the earlier integrity assemblies as the
current accepted development baseline. This is not approval to release Beta
V2; the current P11-P17 release gates stay open.

The exact accepted implementation and artifact identities are:

```text
Main implementation commit:
66175e47de63d2ed047629e3ddc92976bb17a1eb

Rockbox Android submodule commit:
fc7e0796b52a850b0672b15185dfed9980375c85

Package:
build-intermediates/beta2-integrity-v3-test.zip
bytes: 362404707
SHA-256: 0e800fdbc28231dbf3dea3b64580cd3799b03ce290396eb7b8098d21f3e9f35c

Rockbox APK:
SHA-256: 7d566e1a13f33f0586f6f621b0ae6df15ff35fdff6561e184cef7333bb684237
```

The tracked machine-readable lock is
`config/y2-beta2-current-accepted-baseline.json`. The complete package-member
hash inventory remains in
`config/y2-beta2-integrity-v3-guarded-writer-package-manifest.json`.

## What V3 contains

V3 is the accepted combined P01-P09 firmware lineage, including the baseline
Beta V1 implementation and every accepted Beta V2 branch through P09. It
retains the physically accepted Bluetooth/Stock V8 payload lineage rather than
rebuilding from the incomplete V99/V88 assembly.

V3 adds only the two repairs required by the Integrity V2 combined test:

- current-boot-ID and effective-route authentication for a saved-Stock plus
  physical Volume-Up Rockbox launch, with success recorded only after the real
  target activity is foreground; and
- crash-safe suppression/restoration of Android `SOUND_EFFECTS_ENABLED`
  alongside the existing Rockbox-only Stock haptic isolation.

The V3 source delta is fully represented on `main`. The parent repository owns
the boot/recovery integration, deterministic builders, validator, writer
manifest and documentation. Submodule commit `fc7e079...` owns the six Android
files that implement mapped-route authentication and feedback isolation.

Two clean builds reproduced the APK and complete package byte-for-byte. The
focused validator passed `20/20`. Compared with Integrity V2, only `boot.img`,
`recovery.img`, and `system.img` changed. All other partitions and the accepted
USB guard, clock writer and broker, native Rockbox core/resources, Bluetooth
contracts, centre-wake keylayouts, LK, scatter and preservation boundary
remained exact.

## Guarded flash result

The exact package above was installed through the Integrity V3 guarded writer.
The writer matched the MT6582 Y2 and eMMC CID
`4e58324d15010046e0f5444d42063522`. All 12 intended targets completed;
PRELOADER already matched and was safely skipped. MBR, EBR1 and EBR2 readback
verification passed. No protected auxiliary reset, protected-range write or
whole-USER erase was performed.

The preserved flash log has SHA-256:

```text
cde795162afa3a54008eda798cd66652c76f9093b4ae52f6126441f43bc5a07a
```

## Physical result

The project owner completed the focused sequence and reported every step
passed. The device was then powered off and the microSD returned to the Mac.

- No-button boot reached the real Rockbox root.
- The date/time initially reset after flashing. This is expected because the
  full 12-partition development flash rewrote `USRDATA`; it is not a
  persistence failure. A new value saved inside V3 returned broker `status=ok`
  and the corrected August 2026 date survived the next complete cold boot.
- Volume Down reached Boot Settings. Saving Normal Boot as Stock produced the
  exact map `normalBoot=stock`, `volumeUp=rockbox`,
  `volumeDown=settings`.
- No-button restart reached the real Stock UI without an upper-right artifact.
- The subsequent physical Volume-Up boot authenticated the saved current-boot
  map and reached `org.rockbox/.RockboxActivity`. The project owner observed no
  upper-right artifact, black stranding or sleep-timeout failure.
- Both USB storage volumes mounted on the Mac, safe eject and storage disable
  returned cleanly to Rockbox, and unplug left Rockbox foreground.
- Wheel/navigation input after USB produced the configured Rockbox feedback
  with no Stock key tones. Logs record `implicitHaptic=false`,
  `implicitSound=false`, successful haptic/sound suppression and no isolation
  failure.
- Known-track playback and the final route/power smoke checks passed.

The V3 test deliberately did not reopen every already-passed branch. In
particular, Bluetooth was not physically repeated in this narrow V3 run; its
accepted V2/V8 behavior is retained and the V3 validator confirms the
Bluetooth contracts remain present. A future candidate must still stop if an
accepted behavior visibly regresses.

## SD evidence

Five V3 sessions identify
`build=y2-beta2-integrity-v3-current-boot-route-proof`. The portable digests
below are SHA-256 over the sorted per-file SHA-256 manifest generated from each
session using relative paths:

| Session | Files | Manifest digest |
|---|---:|---|
| `20260821-203853-rockbox-route-18d7148a-7f2a-4bec-9f0d-d14002e7190e-116` | 79 | `a4d99601689b1b99060fa53ff669905ce9897e425cc096a995456df6bae56bf6` |
| `20260821-204256-rockbox-route-42bca802-062a-43e3-9a16-95324866e8b8-116` | 83 | `96af5fa656509821f2dcb9224f28e53288f862675c66ad6f0261669cac02d7b5` |
| `20260821-204424-settings-route-b7ee1e17-5dbd-49d4-a062-2aaaafb7aaa6-108` | 87 | `5c2989646929e3f2c75c1e78f965fca3334b127c712a284e51877a66cd846456` |
| `20260821-204503-stock-route-99a2b86f-6345-4fad-9a5a-7c514bfe10ff-116` | 91 | `e8f3d85634a06b4a287201e23606e49fc81d823a60ee9e0d7bb23d10757ce0be` |
| `20260821-204608-rockbox-route-46e82c52-4eb0-444f-b958-594cb210d0d9-116` | 95 | `cbb9b3f725001c7437d48432bab3c0ab60b799fb79745566c0a2b31bbd6d739c` |

The cumulative runtime marker has SHA-256
`6cfbd4f9e5853ea6f4786a12da22d48c94fc3caa0fc0a212e111c87d432e72dc`.
Raw device captures remain local by repository policy; the portable analysis is
preserved in
`Progress logs/integrity-v3-physical-pass/evidence-summary.md`.

The decisive evidence includes:

- the later no-button session date
  `Fri Aug 21 20:42:56 GMT 2026`, proving the newly saved clock survived the
  power cycle;
- `BootSettings:saved normalBoot=stock volumeUp=rockbox
  volumeDown=settings`;
- `FirmwareHome:authenticated mapped current-boot route` with exact boot ID
  `46e82c52-4eb0-444f-b958-594cb210d0d9`;
- `successful_phase=actual-target-foreground` and
  `target_component=org.rockbox/.RockboxActivity`;
- root-authoritative USB return followed by Rockbox frame readiness; and
- `rapidRockboxFailures=0`, `relaunchBlocked=false`, and no V3 wheel-isolation
  failure.

The direct attempt to start SystemUI's non-exported USB activity still logs a
`SecurityException` before the authoritative root broker succeeds. Both
volumes and the complete return passed physically, so this is accepted
fallback noise, not a P10 blocker. It may be cleaned up later without reopening
V3.

## Superseded artifacts

The following are not valid starting points for P10 or any later candidate:

- the P09/V99-lineage assembly at
  `c292903fe4da480e956062927bf5dc45ae7f84ef617ed8a1a55f909742b97e0e`,
  which omitted the accepted clock-writer firmware lineage when it was reused
  as an integrity base;
- Integrity V2 at
  `98c09f61598c1e4d39009d28f0b3cfee7fec80ce6928a4a84af1e59774a9504f`,
  which exposed the mapped-route and post-USB sound regressions; and
- the old P10 V2 package at
  `55b99d276a81ad2eb8fc51a2e40e2f5b7a65f78fa29220d738094a8d673e159`,
  which was built from the superseded P09 package lineage.

These artifacts remain historical evidence only and must not be flashed or
rebadged as current candidates.

## Mandatory P10 integration contract

Before building P10, the integration owner must merge the latest local `main`
into `beta2/08-pictureflow-cache-artwork` and prove `main` is an ancestor of the
branch head. A source-only merge is insufficient: the P10 candidate must use
the exact accepted V3 package above as its firmware input.

The pre-merge audit found P10 seven commits ahead and one V3 implementation
commit behind `main`; their parent merge base is `3c1c0ba...`. A dry-run merge
reports both-sided changes in the gate table, release checklist,
`FUTURE_FEATURES.md`, `PROGRESS.md`, the legacy-container entrypoint and the
Rockbox submodule. Preserve the accepted V3 state while carrying forward the
P10 additions in each conflict; do not accept an entire old side.

The Rockbox submodule needs an intentional integration. Apply or merge the P10
PictureFlow plugin work onto `fc7e079...`; do not resolve the submodule by
choosing the old P10 pointer wholesale, because that would discard the V3
current-boot route and feedback fixes.

The submodule commits diverge from common commit `f209658...`: V3 points to
`fc7e079...` and old P10 points to `7148c7c...`. Neither is an ancestor of the
other, so a deliberate submodule merge or equivalent reviewed cherry-pick is
required.

The fresh P10 candidate must:

- retain V3 `boot.img` and `recovery.img` byte-for-byte;
- retain the V3 Java route, clock, Bluetooth, USB and feedback behavior;
- differ only in the intended PictureFlow/system payload and deliberate build
  identity metadata;
- reproduce byte-for-byte across two isolated builds;
- pass the V3 `20/20` regression validator, the P10 focused validator, complete
  package/filesystem diff, guarded-writer checks and offline launcher stop; and
- receive a new package hash before any physical test is proposed.

The untracked P10 worktree file `00_project_docs/IMG_1980.jpg` appears to be
PictureFlow test artwork. Preserve it and deliberately classify it as a test
asset or local reference; do not delete or accidentally absorb it during the
baseline merge.

Once those conditions pass, P10 needs only its focused PictureFlow physical
test. Integrity V3 itself requires no further corrective work.
