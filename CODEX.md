# Codex Working Instructions

This project is a safety-first Android-hosted Rockbox port for the Innioasis Y2.

Current restart handoff:
`00_project_docs/Y2_V83_BOOT_SETTINGS_IPC_BUILD_AND_TEST.md`. Read it before any
new device action; it supersedes older candidate references in historical
documents.

## Non-Negotiable Safety Rules

Do not run, write, generate, or recommend commands that modify the real Y2 unless the user explicitly approves the action and a verified backup/recovery path exists.

Forbidden until explicitly approved:

- Flashing
- Partition writes
- Partition erases
- Formatting
- Bootloader unlocks
- eMMC writes
- Y1 firmware/installers/updaters on the Y2
- Writing to `/proc/tpd_keys_enable` on the real device

Preferred safe work:

- Offline firmware analysis
- Decompiled APK analysis
- Read-only source comparison
- Android app/test APK work
- Documentation and patch drafting

## Working Style

- Keep latest notes at the top of `00_project_docs/PROGRESS.md`.
- Keep roadmap updates near the top of `00_project_docs/ROADMAP.md`.
- Use `00_project_docs/Y2_FIRMWARE_FLASH_RUNBOOK.md` before any firmware-package test session.
- Treat `12_build_outputs/y2-probe-system-prototype-rom.zip`, `12_build_outputs/y2-probe-system-prototype-rom-v2.zip`, and `12_build_outputs/y2-probe-system-prototype-rom-v3-nofill.zip` as rejected/superseded; use only the v4 no-FILL/0644 candidate if a later physical flash is explicitly approved.
- Use `00_project_docs/OFFLINE_PRE_DEVICE_PLAN.md` and `00_project_docs/PROBE_APK_DEVICE_TEST_CHECKLIST.md` only for normal Android APK install sessions.
- Keep future, post-baseline feature ideas in `00_project_docs/FUTURE_FEATURES.md`.
- Before changing code, read the relevant local source and existing notes.
- Prefer minimal, reversible patches.
- Do not add large generated artifacts to git.
- Do not assume Y1 packages are compatible with Y2.
- Treat `main` as the stable baseline branch. Create feature branches only after baseline Rockbox is running.

## Technical Baseline

```text
Target: Innioasis Y2
Firmware: 3.1.7
Android: 4.4.2 / SDK 19
SoC: MT6582 family
Board: eastaeon82_wet_kk
Strategy: Y2-specific firmware package that installs an Android-hosted app; ADB/APK install is secondary
Current package candidate: V83 Boot Settings IPC; offline validated, physical gate required
Rejected candidate: build-intermediates/y2-v82-settings-commit.zip
Rejected candidate SHA-256: BDA35D7C730F6228717626848ACA79E01CA5DDAB8F03F22F29544B77756C0073
Latest physical result: V82 retained the working V81 behavior but the run-as private-mailbox bridge staged an empty request 409 times, produced zero acknowledgements and left the app to time out.
V83 artifact SHA-256: C704816312BDC4D156B493D3ED4E319DC225D7CED2934408D28880EF8CEEB63F
V83 offline result: byte-for-byte reproduced; 18/18 dedicated checks plus generic validation passed.
Next scope: run the V83 physical settings-save and full regression gate, preserve diagnostics, then confirm one official-stock rollback.
Release state: V83 is not yet physically approved. A physical settings-save pass, full regression run, official-stock rollback, reachable Rockbox fork, clean public history and user-side patcher are required before public release.
```

Keycodes to target:

```text
19 up/wheel anticlockwise
20 down/wheel clockwise
21 left/previous
22 right/next
4 back
85 play/pause
66 OK/center
24 volume up
25 volume down
```

Storage roots to consider:

```text
/storage/sdcard0
/storage/sdcard1
```
