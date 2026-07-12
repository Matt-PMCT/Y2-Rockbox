# Progress Log

Newest updates go at the top of this file.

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
