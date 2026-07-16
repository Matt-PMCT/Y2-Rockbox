# Codex Working Instructions

This project is a safety-first Android-hosted Rockbox port for the Innioasis Y2.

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
Current package candidate: 12_build_outputs/y2-v43-stock-power-isolation.zip
Current candidate SHA-256: D24D9887397A822BDD1616DB565DA8D4F9346C46BE11DC261A59BC71F0DD131E
Latest physical baseline: V42 passed initial stock, Rockbox, Rockbox sleep/wake, and one USB return; after the Rockbox transition, stock sleep/wake failed after restart and again after a full no-key boot
V43 scope: remove all Rockbox-app wake flag acquisition; route-guard every Rockbox task re-entry; make RockboxService non-sticky; explicitly clean up Rockbox on stock; retain V42 USB state scoping and unchanged V42 boot-critical/native payloads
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
