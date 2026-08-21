# Beta v1.2.0 P04 — Boot Settings and Route Persistence

Date: 2026-08-21 (Australia/Sydney)

Status: **Passed — focused branch result using accepted retained physical
evidence; final integrated release regression remains required**

## Assignment

- Current priority: `P04`
- Original gate: `13`
- Branch: `beta2/13-boot-settings-route-persistence`
- Worktree:
  `/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P06-boot-settings-route-persistence`
- Base parent commit: `0f9e71264acdceb9115327ec54da5974f1afd2c4`
- Base Rockbox commit: `b5ceaa250ce987808b0026d96bcfbd8919d04f37`
- Baseline identity: V99 snapshot, before the then-current P01–P05 integration

This branch has no production-firmware delta. Its focused result is accepted
from the released V88 route evidence plus the later V96 and V98 physical
regressions on the same route/save lineage. Current `main` owns the integration
baseline, and the combined release candidate retains a final route
regression before Beta v1.2.0 release approval.

## Integrity V3 combined regression

Integrity V2 exposed a cross-branch failure not present in the focused route
evidence: after saving Stock as normal, physical Volume Up derived Rockbox
correctly in root but the Android wrapper authenticated against a stale Stock
property. Integrity V3 authenticates the root-published effective route against
the exact current Linux boot ID and records success only after the real target
is foreground.

The exact V3 package saved
`normalBoot=stock volumeUp=rockbox volumeDown=settings`. No-button restart
reached Stock, and the following Volume-Up boot logged current-boot mapped-route
authentication plus `successful_phase=actual-target-foreground` for
`org.rockbox/.RockboxActivity`. The project owner observed no upper-right
artifact, black stranding or timeout. V3 is now the mandatory P10-onward
baseline; the final release-candidate regression remains open.

Historical entries below retain the former `P06` label and worktree directory;
the execution-order table is authoritative for the current `P04` label.

## Required behavior

Boot Settings exposes one editable preference only:

- normal boot starts Rockbox and Volume Up starts Stock; or
- normal boot starts Stock and Volume Up starts Rockbox.

Volume Down always opens Boot Settings. Saving either choice, including an
unchanged choice, must atomically persist it, acknowledge it, restart, and
survive later restart and cold-boot cycles without locking the user out of
either player or Boot Settings. The simultaneous-volume chord and fastboot are
outside Beta v1.2 scope and are not part of this gate.

## Implementation finding

No production-code repair was required for the original focused branch on the
V99 baseline. The later Integrity V2 combined regression did require the V3
cross-branch authentication repair described above.

The current implementation retains the V85–V88 design and later V96 readiness
repair:

- `Y2BootSettingsActivity` displays two radio choices and no editable volume
  mappings;
- Volume Up is derived as the opposite player and Volume Down is fixed to
  `settings` in both the app and root broker;
- protocol 3 binds requests and responses to the Rockbox/root caller boundary,
  current Linux boot ID, and request ID;
- Save remains disabled until a real provider health query publishes the
  current boot ID;
- the broker writes a mode-`0600` temporary map, atomically renames it, rereads
  all fields, acknowledges the matching request, and only then reboots;
- V88's vendor-shell-compatible `echo` readers remain in the route, route-guard,
  and USB-guard lineage; and
- LK remains byte-preserved by this evidence-only branch. No fastboot behavior
  is claimed, exposed, or tested for Beta v1.2.

The missing P06 work was focused validation coverage and evidence
reconciliation. Earlier validators did not combine the UI, provider, broker,
early saved-map reader, fixed-route lineage, and later unchanged-choice
physical regression into one gate.

## Focused offline result

Run:

```sh
python3 -m py_compile \
  00_tools/validate_beta2_p06_boot_settings_route_persistence.py
python3 00_tools/validate_beta2_p06_boot_settings_route_persistence.py
```

Result: `11/11` passed.

Reports:

```text
Progress logs/beta2-p06-offline-validation/validation.json
Progress logs/beta2-p06-offline-validation/validation-summary.txt
```

Coverage:

- minimal two-choice, non-editable route UI;
- derived Volume Up and fixed Volume Down contract;
- unchanged-choice submission path;
- provider caller, protocol, current-boot, request and response checks;
- fail-closed boot-bound readiness;
- atomic mode-`0600` map write, exact reread, acknowledgement, and reboot
  ordering;
- simulated Rockbox map write;
- simulated repeated unchanged Rockbox map write;
- simulated Stock map write;
- rejection of invalid targets and invalid reboot requests without changing the
  last valid map;
- stale-boot rejection before provider access;
- V88 echo-only readback inheritance;
- V99 preservation of the accepted LK payload without making fastboot a beta
  feature; and
- reconciliation of the retained V39, V88, V96, and V98 physical evidence.

The validator created no firmware package, accessed no device, and performed no
flash, erase, format, reset, or other physical action.

## Provisional build result

The isolated P06 build was started on 2026-08-21. Build inputs were staged only
inside this worktree and verified before use:

```text
accepted V88 package:
40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE

Android debug signing key:
94DA319B65C2514E84DAAA6315EEF0FAC8EAEC33ED8EE4D4D330D0FF09F4D232
```

The canonical baseline preparation completed under
`build-intermediates/v92-local-baseline`. It extracted the V88 APK/resources
and produced the isolated raw system base. The host-only V97 branding stage
also completed:

```text
build-intermediates/y2-v97-integrated-fixes-branding/logo.bin
SHA-256: 59F0B0B7C85EF2C1FC40AF58501CCD6195611F579EA1349A4E39316F29018E0E
changed slots: 0,38
preserved slots: 1–37
```

The retry completed in the pinned `y2-legacy-android:20260804` container with
Java 8, Android API 19, build-tools 19.1.0, NDK r10e, and the Linux x86-64
toolchain. No substitute compiler or another worktree's generated output was
used. Two clean builds reproduced the same APK, system image, and full package:

```text
Rockbox APK:
build-intermediates/rockbox-android-y2-v99-runtime-completion/rockbox-y2-v99-runtime-completion.apk
SHA-256: C41C8ADAC17BB75AA0718EE0F4EC5A96F120FBEECF30A5E7FC2D97A66CF7A36B

system image:
build-intermediates/y2-rockbox-system-prototype-v99-runtime-completion/system.img
SHA-256: F3D8200ABF4F4254AF05AD06F5D26FB593F795FEB76296FB9BB631953571CA2D

full provisional firmware package:
build-intermediates/y2-v99-runtime-completion-innioasis-full.zip
bytes: 362342141
SHA-256: 259CFE66B178B90C405BF2408C4CEC92A90BDE8C6014E66E39139E27BE59EB81
```

The full package changes only `boot.img`, `recovery.img`, `logo.bin`, and
`system.img` from accepted V88. `lk.bin` remains byte-identical to V88.

Offline validation passed on the second build:

```text
V99 runtime/package:        9/9
V99 guarded-writer binding: 7/7
V99 execution wrapper:      7/7
P06 focused source/behavior: 11/11
```

All writer and launcher checks ran in offline mode. Physical execution did not
start and no device was accessed. The P06-focused validator continues to report
`artifact_built: false` by design because it validates source and simulated
behavior only; the separately built package and V99 gates above provide the
artifact evidence.

This is a reproducible **provisional V99-baseline package**, not the final
integrated release-regression candidate. The focused P06 pass below does not
depend on flashing it; a later release regression requires a fresh hash-bound
build after the earlier priorities are integrated.

## Accepted retained physical evidence

The focused acceptance uses the following retained physical evidence:

- V88 saved Stock and Rockbox maps through received, verified, acknowledged,
  and reboot events. Returned sessions consumed both maps from
  `route_map_source=saved-settings`.
- V88 physically passed repeated saved-Stock no-button boot, saved-Stock Volume
  Up to Rockbox, saved-Stock Volume Down to Boot Settings, and saved-Rockbox
  no-button boot.
- V96 physically saved the already-selected Rockbox choice, received the exact
  acknowledgement, restarted automatically into Rockbox, reached Stock with
  Volume Up, and later cold-booted no-button into Rockbox again.
- V98 physically passed Volume Down to the minimal Boot Settings UI, saved
  Stock with `Save & restart`, automatically restarted, and consumed Stock as
  the normal route.
- Historical V39 evidence recorded one LK fastboot entry, while a later V88
  attempt recorded no response. This conflicting historical behavior is not a
  Beta v1.2 feature contract. The simultaneous-volume chord is now explicitly
  unsupported and omitted from integrated regression testing.

Together, the retained evidence proves both normal-boot selections, automatic
restart, later cold-boot persistence, the opposite Volume Up route, and fixed
Volume Down Boot Settings. The V96 test specifically closes V88's previously
listed unchanged-Rockbox-save and Volume-Up-to-Stock gaps. Because P06 changes
no production behavior, this is accepted as the focused branch physical
result. The historical simultaneous-volume observations do not alter the
editable route/save result and create no beta acceptance requirement.

## Final integrated regression boundary

P06 is **Passed** as a focused branch. This does not waive the execution-order
rule that boot and route behavior must be checked again on the final combined
release candidate after earlier-priority integration. Only the integration
owner may bind that final regression to the release artifact and close Beta
v1.2.0 release approval.

The provisional V99-baseline package built in this worktree is not needed to
establish the focused pass and must not be flashed as an integrated release
candidate.

## Recommended final integrated regression

When the integration owner reaches the final combined candidate, one approved
operator session owns the Y2. Stop at the first wrong route,
failed save, missing acknowledgement/restart, boot loop, black/stranded
handoff, or unexpected input behavior.

1. Verify the exact integrated package hash and successful guarded installation
   evidence before route testing.
2. From fully powered off, hold Volume Down and require the minimal Boot
   Settings screen with only `Rockbox`, `Y2 Stock`, and `Save & restart`.
3. Select Rockbox and save. Require `Saving...`,
   `Saved - restarting...`, automatic restart, and Rockbox.
4. Power off completely; cold boot with no volume button and require Rockbox.
5. Power off completely; cold boot with Volume Up and require Stock.
6. Power off completely; cold boot with Volume Down and require Boot Settings.
7. Leave Rockbox selected and save again. The unchanged choice must be written,
   verified, acknowledged, and automatically restarted into Rockbox.
8. Return with Volume Down, select Stock, and save. Require the same successful
   sequence and automatic restart into Stock.
9. Power off completely; cold boot with no volume button and require Stock.
10. Power off completely; cold boot with Volume Up and require Rockbox.
11. Power off completely; cold boot with Volume Down and require Boot Settings.
12. Repeat one ordinary restart for each saved default and confirm the selected
    route remains unchanged.
13. Preserve and hash the complete route evidence before further integration.

## Required evidence

For each save, require one non-empty request ID across the submitted,
acknowledged, confirmed, and reboot events. For every later boot, require:

- the exact integrated build identity;
- physical input and route-map key;
- `route_map_source=saved-settings`;
- expected effective route;
- successful route dispatch; and
- no timeout, invalid request, write failure, stale-boot acceptance, rapid
  failure, or lockout.

Do not add a simultaneous-volume or fastboot step. The supported recovery path
is the separately documented guarded updater/pinhole procedure.

## Handoff state

- Files added: focused P06 validator, generated `11/11` reports, and this work
  record.
- Production firmware behavior changed: no.
- Artifact:
  `build-intermediates/y2-v99-runtime-completion-innioasis-full.zip`
  (`362342141` bytes).
- Artifact SHA-256:
  `259CFE66B178B90C405BF2408C4CEC92A90BDE8C6014E66E39139E27BE59EB81`.
- Physically tested in this branch: nothing; accepted retained evidence comes
  from V39, released V88, V96, and V98.
- Current status term: **Passed** (focused branch result).
- Integration safety: safe to integrate; there is no production-firmware
  delta. Final combined-candidate regression remains owned by the integration
  owner and is not satisfied by the provisional package above.
