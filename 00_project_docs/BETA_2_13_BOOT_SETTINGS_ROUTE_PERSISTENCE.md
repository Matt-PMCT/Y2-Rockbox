# Beta v1.2.0 P06 — Boot Settings and Route Persistence

Date: 2026-08-21 (Australia/Sydney)

Status: **Open — provisional offline source/behavior pass; integrated candidate
and physical qualification remain required**

## Assignment

- Priority: `P06`
- Original gate: `13`
- Branch: `beta2/13-boot-settings-route-persistence`
- Worktree:
  `/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P06-boot-settings-route-persistence`
- Base parent commit: `0f9e71264acdceb9115327ec54da5974f1afd2c4`
- Base Rockbox commit: `b5ceaa250ce987808b0026d96bcfbd8919d04f37`
- Baseline identity: V99 snapshot, before accepted P01–P05 integration

This branch is intentionally provisional. P01 owns the current integration
baseline, and P06 cannot enter physical acceptance until P01–P05 are accepted
or explicitly recorded as having no code delta.

## Required behavior

Boot Settings exposes one editable preference only:

- normal boot starts Rockbox and Volume Up starts Stock; or
- normal boot starts Stock and Volume Up starts Rockbox.

Volume Down always opens Boot Settings. Holding both volume buttons retains the
fixed LK fastboot safety route. Saving either choice, including an unchanged
choice, must atomically persist it, acknowledge it, restart, and survive later
restart and cold-boot cycles without locking the user out of either player or
Boot Settings.

## Implementation finding

No production-code repair was required on the V99 baseline.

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
- V99 preserves V88's `lk.bin`, so the both-volume fastboot decision remains
  outside Android and outside the editable route map.

The missing P06 work was focused validation coverage. Earlier validators did
not exercise an unchanged save or combine the UI, provider, broker, early
saved-map reader, and fixed-route lineage into one gate.

## Provisional offline result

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
- V99 preservation of V88 LK/fixed-fastboot lineage; and
- reconciliation of the retained physical evidence with the still-open tests.

The validator created no firmware package, accessed no device, and performed no
flash, erase, format, reset, fastboot command, or other physical action.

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

This is a reproducible **provisional V99-baseline package**, not the integrated
P06 acceptance candidate. It must not be flashed or used to close P06 before
P01-P05 acceptance/integration and a fresh hash-bound rebuild.

## Retained focused physical evidence

Earlier images provide useful but incomplete evidence:

- V88 saved Stock and Rockbox maps through received, verified, acknowledged,
  and reboot events. Returned sessions consumed both maps from
  `route_map_source=saved-settings`.
- V88 physically passed repeated saved-Stock no-button boot, saved-Stock Volume
  Up to Rockbox, saved-Stock Volume Down to Boot Settings, and saved-Rockbox
  no-button boot.
- V98 physically passed Volume Down to the minimal Boot Settings UI, saved
  Stock with `Save & restart`, automatically restarted, and consumed Stock as
  the normal route.
- Earlier LK testing physically reached fastboot with both volume buttons, and
  V99 is source/package-bound to the same V88 LK bytes.

This evidence does not close P06. It was not collected as one complete matrix
on the integrated P06 candidate, and it does not prove the unchanged-choice
save or all restart/cold-boot combinations on that candidate.

## Integrated candidate prerequisite

Before P06 can become **Ready for physical test**, the integration owner must:

1. accept or explicitly record no code delta for P01–P05;
2. incorporate that accepted baseline without discarding P06 or earlier work;
3. rerun the P06 validator on the integrated sources;
4. deterministically rebuild the exact P06 candidate in its isolated output
   directory;
5. run the complete candidate/package and guarded-writer validators;
6. record the artifact name and SHA-256; and
7. bind the physical test to that exact hash.

No package from the V99 placeholder baseline is eligible for P06 acceptance.

## Ordered physical qualification

One approved operator session owns the Y2. Stop at the first wrong route,
failed save, missing acknowledgement/restart, boot loop, black/stranded
handoff, or unsafe fastboot outcome.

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
12. In the separately approved safety check, hold both volume buttons before
    Power and require LK fastboot. Do not issue an unlock, erase, flash, format,
    or partition command. Leave fastboot through the already documented safe
    recovery action.
13. Repeat one ordinary restart for each saved default and confirm the selected
    route remains unchanged.
14. Preserve and hash the complete route evidence before further integration.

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

The both-volume step must record only safe entry/exit evidence. It must not
perform or recommend a modifying fastboot operation.

## Handoff state

- Files added: focused P06 validator, generated `11/11` reports, and this work
  record.
- Production firmware behavior changed: no.
- Artifact: none; the provisional build is paused before APK creation.
- Artifact SHA-256: not applicable.
- Physically tested in this branch: nothing.
- Current status term: **Open**.
- Integration safety: source/test/documentation delta is safe to review, but
  the result remains provisional behind P01–P05 and is not a physically
  testable or accepted candidate.
