# Beta v1.2.0 P09 / Original Gate 09 — User Data and Configuration Preservation

Date: 2026-08-21

Status: **Ready for integration — deterministic provisional candidate and
offline evidence pass; physical acceptance remains blocked behind P01–P08**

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

Result on 2026-08-21: `13/13` passed.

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
12. A fresh worktree creates its ignored generated-wrapper parent before the
    legacy Android build starts.
13. The V99 guarded-writer tools resolve the shared toolchain from both the
    primary repository layout and the nested isolated-worktree layout.

No device was connected or accessed, and no physical execution started.

## Provisional deterministic build

The P09 build was completed in this isolated worktree on 2026-08-21. Its
immutable firmware input was the accepted V88 release package from the shared
non-worktree release archive, SHA-256
`40636d86943f6f0a1461b6d8c9285a1a50252253447b3dc7d11743533a88e4de`.
The existing repository-local signing input was copied into this worktree's
ignored `local-inputs` area, SHA-256
`94da319b65c2514e84daaa6315eef0fac8eaec33ed8ee4d4d330d0ff09f4d232`.
No generated artifact was copied from another worktree.

The complete sequence was:

```sh
bash 00_tools/run_y2_v93_container.sh build-v99-binaries
python3 00_tools/build_y2_v97_branding.py \
  --out-dir build-intermediates/y2-v97-integrated-fixes-branding
python3 00_tools/build_y2_v99_runtime_completion_full.py
```

The first clean-worktree run exposed two portability assumptions, now fixed and
covered by the focused validator:

- the generated Android wrapper now creates its worktree-local
  `build-intermediates` parent; and
- the offline guarded-writer tools locate the sibling shared toolchain from a
  nested agent worktree without changing that toolchain.

After the fixes, the entire build/package sequence completed twice. The APK,
system image, and full package were byte-identical across both runs:

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `rockbox-y2-v99-runtime-completion.apk` | 9,935,661 | `c41c8adac17bb75aa0718ee0f4ec5a96f120fbeecf30a5e7fc2d97a66cf7a36b` |
| `rockbox-y2-v99-full.zip` | 7,614,036 | `4dfa7de08ea8ef86147fee0df096e6e6c2c929ee0ede2aa4fabeda8e889a9f50` |
| `system.img` | 522,156,388 | `f3d8200abf4f4254af05ad06f5d26fb593f795feb76296fb9bb631953571ca2d` |
| `logo.bin` | 94,385 | `59f0b0b7c85ef2c1fc40af58501ccd6195611f579ea1349a4e39316f29018e0e` |
| `y2-v99-runtime-completion-innioasis-full.zip` | 362,342,141 | `259cfe66b178b90c405bf2408c4cec92a90bde8c6014e66e39139e27be59eb81` |

The package changes only `boot.img`, `recovery.img`, `logo.bin`, and
`system.img` relative to accepted V88; accepted V88 `lk.bin` remains exact.
Offline validation passes runtime/package `9/9`, guarded-writer binding `7/7`,
execution wrapper/launcher `7/7`, and P09 preservation `13/13`. The guarded
checks reject execution without the separate exact approval path. No physical
execution started and no device was connected or accessed.

This exact package is a **provisional branch build**, not the next physically
testable integrated package. P01–P08 are not all accepted, this branch is based
on `0f9e712`, and only the integration owner may advance the accepted baseline
and create that package. P09 must be rebuilt from the accepted P08 integration
baseline before its hash can enter physical acceptance.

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
- Offline result: preservation `13/13`, runtime/package `9/9`, guarded-writer
  binding `7/7`, and execution wrapper/launcher `7/7`; Python compilation
  passed.
- Build result: two complete isolated legacy-container builds produced
  byte-identical APK, system image, and full-package hashes.
- Artifact: provisional
  `build-intermediates/y2-v99-runtime-completion-innioasis-full.zip`, SHA-256
  `259cfe66b178b90c405bf2408c4cec92a90bde8c6014e66e39139e27be59eb81`.
- Physical result: not tested; no device access occurred.
- Remaining work: the integration owner must first accept/integrate P01–P08,
  incorporate that exact baseline, rebuild and lock P09's candidate, obtain
  explicit approval for the exact device step, and complete the
  before/update/after physical procedure.
- Integration status: **Ready for integration**, but provisional behind earlier
  priorities and not eligible for physical acceptance or a final pass.
