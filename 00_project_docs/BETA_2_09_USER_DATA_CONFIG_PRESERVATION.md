# Beta v1.2.0 P09 / Original Gate 09 — User Data and Configuration Preservation

Date: 2026-08-21

Status: **Open — offline evidence tooling passes; physical preservation proof is
provisional behind P01–P08**

Branch: `beta2/09-user-data-config-preservation`

Worktree:
`/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P09-user-data-config-preservation`

Base commit: `0f9e71264acdceb9115327ec54da5974f1afd2c4`

## Required exit

On the eligible integrated candidate, preserve all pre-existing:

- music on both user-visible storage volumes;
- complete Rockbox database/tagcache files;
- `.rockbox/config.cfg` and therefore all saved Rockbox settings;
- the selected theme and its configured assets; and
- every installed/third-party theme file.

The same evidence procedure must be retained for the final Beta v1.2.0
installation. Added files are allowed. A missing or byte-changed pre-existing
file is a failure unless the owner explicitly establishes that it is not user
data and records the exception before the update.

## Reconciled baseline

The current source and historical evidence already provide important partial
coverage, but not a complete pass:

- The scatter places user-visible Rockbox storage on the separate `FAT`
  partition. Its entry uses `file_name: fat_sparse.img`, `is_download: false`,
  and `operation_type: INVISIBLE`.
- The guarded development writer still writes `USRDATA`, but reports no
  whole-user erase. This does not by itself prove that FAT-resident content
  survived a physical installation.
- `RockboxService.shouldWriteDefaultConfig()` uses
  `generated && !current`. A Rockbox/user-written config is not replaced by the
  Y2 default merely because it lacks the private version comment.
- Resource refresh creates or updates packaged files without deleting the
  existing theme tree.
- Database cleanup preserves `database_tmp.tcd` whenever it contains more than
  the empty/header-only 12-byte state.
- V98 physically retained `MacClassic-Dark`, its selected state across restart
  and cold boot, and existing music. No immutable before/after inventory proved
  every database and third-party theme file, so Gate 09 correctly remained
  open.

No firmware behavior change is required on this provisional baseline. P09 adds
the missing deterministic evidence boundary.

## Evidence tool

`00_tools/y2_beta2_preservation_snapshot.py` is read-only with respect to the
two mounted Y2 volumes. It:

- hashes audio files anywhere on both volumes;
- hashes `config.cfg`, every `database*.tcd`, and all files under
  `.rockbox/themes`, `.rockbox/wps`, `.rockbox/fonts`, `.rockbox/icons`, and
  `.rockbox/backdrops` on the declared Rockbox volume;
- records the selected theme fields from `config.cfg`;
- requires a complete database index/payload and at least one named installed
  third-party theme before creating evidence;
- permits new post-snapshot files but fails on any missing or byte-changed
  pre-existing file; and
- refuses to write its JSON output inside either measured volume or replace the
  immutable before snapshot.

The JSON snapshot must be hashed immediately and retained unchanged. The
comparison validates the snapshot schema and every stored size/SHA-256 before
using it.

## Offline validation

Run:

```sh
python3 -m py_compile \
  00_tools/y2_beta2_preservation_snapshot.py \
  00_tools/validate_y2_beta2_user_data_preservation.py
python3 00_tools/validate_y2_beta2_user_data_preservation.py
```

Result on 2026-08-21: `11/11` passed.

Covered checks:

1. FAT is a separate non-download partition.
2. Only outdated Y2-generated configs can be replaced.
3. Payload-bearing database temp files are preserved.
4. Resource refresh is merge-only.
5. The complete music/config/database/theme fixture snapshots correctly.
6. Added files do not produce a false failure.
7. The real snapshot/compare CLI round-trip passes.
8. Byte changes in music, database, settings, and theme assets are detected by
   category.
9. A CLI comparison failure returns status `1`.
10. Removal of an installed third-party theme is detected.
11. Evidence output inside a measured volume or over the before snapshot is
    rejected.

No device was connected or accessed, and no physical execution started.

## Provisional build start

The P09 build start was requested on 2026-08-21. The isolated worktree command
was:

```sh
bash 00_tools/run_y2_v93_container.sh build-v99-binaries
```

It stopped in host preflight with exit status `2` before any build step or
output creation:

```text
Missing Docker image y2-legacy-android:20260804; run 00_tools/bootstrap_y2_mac_dev.sh
```

A direct image inspection also found that this execution environment cannot
access the Docker daemon socket. The shared toolchain bootstrap was not run:
P09 must not mutate the shared `y2-rbox-toolchains` directory, and a host build
would write through `$HOME` outside the isolated worktree. No input or generated
artifact was copied from another agent's worktree.

This is not a candidate build or a Ready-for-physical-test result. Once an
isolated legacy container is available, P09 must still rebuild from the latest
accepted P01–P08 integration baseline rather than present the older V99
baseline as an eligible candidate.

## Physical acceptance procedure

This procedure is not authorization to flash or modify the Y2. Run it only
after P01–P08 are accepted, the integration owner has rebuilt P09 on that exact
baseline, and the owner has separately approved the physical candidate and
recovery path.

### 1. Prepare the preservation state

Before the update, physically confirm:

- at least one known music file exists on each populated Y2 volume;
- Rockbox has a complete database (`database_idx.tcd` plus payload files);
- non-default settings are saved;
- a named third-party theme is installed with its complete asset tree; and
- the intended theme is selected, renders correctly, and survives one cold
  boot.

Record the exact selected and installed-theme names. Do not use a placeholder
name in the real evidence.

### 2. Create the immutable before snapshot

Positively identify which mounted path is internal storage and which is the
microSD. The example paths below are illustrative only.

```sh
mkdir -p "Progress logs/p09-user-data-preservation"
python3 00_tools/y2_beta2_preservation_snapshot.py snapshot \
  --internal-root "/Volumes/NO NAME" \
  --external-root "/Volumes/SD_CARD" \
  --rockbox-root internal \
  --expected-selected-theme "ACTUAL-SELECTED-THEME" \
  --require-theme "ACTUAL-THIRD-PARTY-THEME" \
  --output "Progress logs/p09-user-data-preservation/before.json"
shasum -a 256 "Progress logs/p09-user-data-preservation/before.json"
```

The command must complete with `status: snapshot-created`. Stop if music,
`config.cfg`, the complete database, the selected theme, or the required theme
is missing. Safely eject both volumes after the snapshot.

### 3. Install only the eligible exact candidate

Record the candidate filename and SHA-256. Use only the integration owner's
validated guarded workflow after separate approval. Stop on any writer,
partition-table, protected-range, verification, or boot failure.

### 4. Compare after the update

Before deliberately changing any Rockbox setting, database, theme, or music
file, expose the same two volumes again and run:

```sh
python3 00_tools/y2_beta2_preservation_snapshot.py compare \
  --before "Progress logs/p09-user-data-preservation/before.json" \
  --internal-root "/Volumes/NO NAME" \
  --external-root "/Volumes/SD_CARD" \
  --output "Progress logs/p09-user-data-preservation/after.json"
shasum -a 256 "Progress logs/p09-user-data-preservation/after.json"
```

Acceptance requires exit status `0`, top-level `status: pass`,
`preserved: true`, and `preserved: true` for all five categories: `music`,
`database`, `settings`, `selected-theme`, and `theme-assets`.

Then safely eject, cold boot Rockbox, and physically confirm that the selected
theme renders, the saved non-default settings remain, the complete database is
usable without a rebuild, known music plays from both populated volumes, and
the third-party theme still appears and loads.

### 5. Retain final-install evidence

Keep the before/after JSON files, both JSON SHA-256 values, exact candidate
hash, physical observations, and any SD diagnostics together. Repeat the same
snapshot/compare boundary around the final Beta v1.2.0 installation if later
integrated work can touch the system image, Rockbox application, resource
extraction, storage routing, package scatter, or guarded writer.

## Current handoff

- Priority/original gate: P09 / Gate 09.
- Branch/worktree: recorded above.
- Base commit: recorded above; final commit is recorded in the branch handoff.
- Files changed: the read-only snapshot/comparator, its focused offline
  validator, this work record, and the top progress entry.
- Offline result: `11/11` passed; Python compilation passed.
- Build result: the isolated legacy-container command started but stopped at
  host preflight because the required Docker image/daemon was unavailable.
- Artifacts: none built or copied.
- Physical result: not tested; no device access occurred.
- Remaining work: incorporate the latest accepted P01–P08 baseline, rerun the
  validator, make the isolated legacy container available, build/lock the exact
  integrated candidate, obtain explicit device approval, and complete the
  before/update/after physical procedure.
- Integration status: source-safe to review/integrate, but **provisional behind
  earlier priorities**. P09 remains **Open**, not a focused or final pass.
