# Repository Layout

Newest notes and active planning live under `00_project_docs`.

```text
Y2 RockBox/
  README.md
  CODEX.md
  .gitignore
  .gitattributes

  00_project_docs/
    ROADMAP.md
    PROGRESS.md
    SAFETY.md
    REPO_LAYOUT.md
    handoff/
      Y2_Rockbox_Codex_Handoff.md
    inventory/
      rockbox_y2_confirmed_project_info.md

  00_tools/
    Local tools such as JADX. Ignored by git by default.

  04_theme_analysis/
    Small text analysis outputs from firmware/APK inspection.

  08_vendor_firmware_raw/
    Optional official firmware package copies, original images, and hashes.
    Ignored by git by default except small notes/checksums when force-added.

  09_vendor_firmware_extracted/
    Extracted firmware and APK/decompile outputs.
    Ignored by git by default except selected small analysis notes.
    system_root_out_20260713/
      Quarantined generated system-root extraction formerly at top-level `$out`.

  10_device_dumps/
    Read-only MTKClient session logs and future readbacks from the real Y2.
    Ignored by git by default.

  11_rockbox_android/
    Future Rockbox source or Android app work.

  12_build_outputs/
    APKs, logs, local quarantine folders, and build artifacts.
    Ignored by git by default.
    local_quarantine_20260713/
      Quarantined accidental nested clone and malformed local path artifact.

  13_patches/
    Future keymap patches, manifest changes, and diffs.

  config/build-profiles/
    Immutable stock, Rockbox, integration, packaging, and qualification inputs.

  local-inputs/
    Hash-verified vendor/release inputs and recovery packages. Ignored by git.

  build-intermediates/
    Canonical receipts and build outputs. Ignored by git.

  dist/
    Windows ZIP and Mac rom_y2.zip candidates generated from one profile.
    Ignored by git.

  local-state/upstream-checks/
    Report-only upstream observations. Ignored by git.

  Progress logs/
    Older human-readable progress notes.

  Y2 - Stock/
    Official firmware package working copy.
    Ignored by git by default.

  Random files/
    Local holding area. Ignored by git by default.
```

Top-level Markdown is intentionally limited to `README.md` and `CODEX.md`. Historical handoff and inventory notes live under `00_project_docs/` to keep the project root focused.

## Git Policy

Track:
- Markdown docs.
- Small text inventories and analysis notes.
- Source code.
- Patch files.
- Scripts that are authored for the project.

Ignore:
- Raw firmware images.
- Device dumps.
- APK unpack trees.
- JADX decompile trees.
- Tool binary folders.
- Build output folders.
