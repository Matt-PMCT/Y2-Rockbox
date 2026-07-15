# Project Cleanup Notes

Newest notes go at the top.

## 2026-07-15

Moved/renamed locations observed during V26 prep:

- Stock firmware working folder is now `Y2 - Stock/`.
  - Former docs referenced `Y2/`.
  - The active stock firmware path used for V26 is `Y2 - Stock/y2_v3.1.7-20260601/y2_v3.1.7-20260601/`.
- `Random files/` temporarily contained repo-control files:
  - `.git`
  - `.gitattributes`
  - `.gitignore`
  - `.gitmodules`
  - `BOOT_FLOW_QUESTIONS.txt`
  - `CODEX.md`
  - `Flashing-tutorial-y2_v3.1.7-20260601.pdf`
  - `hwparam.json`
  - `README.md`
- Those repo-control/top-level files were moved back to the project root so `git` commands work again.
- The empty `Random files/` folder was removed after the repo-control files were restored.

Device ejection before V26 work:

- Ejected `F:` unnamed FAT32 removable volume, Y2 internal storage.
- Ejected `G:` `SD_CARD` FAT32 removable volume.

V26 generated files:

- `12_build_outputs/y2-v26-preandroid-bootchain-probe/`
- `12_build_outputs/y2-v26-preandroid-bootchain-probe.zip`

Ignore rules were updated for:

- `Y2 - Stock/`
- `Random files/`
