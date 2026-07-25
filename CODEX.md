# Codex Working Instructions

This project is a safety-first Android-hosted Rockbox port for the Innioasis Y2.

Current restart handoff:
`00_project_docs/Y2_V81_CONTINUOUS_HANDOFF_BUILD_AND_TEST.md`. Read it before any new
device action; it supersedes older candidate references in historical documents.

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
Current package candidate: 12_build_outputs/y2-v81-continuous-handoff/y2-v81-continuous-handoff.zip
Current candidate SHA-256: 3569C71678F772272FFB7E6036F298C80C53DAA447673A7A300322C292473C8E
Current validation: V81 reproduced byte-for-byte and passed 24/24 dedicated offline checks plus generic Y2 package validation.
Latest physical result: V80 passed the no-button Rockbox route and exposed two remaining defects: a static/black animation-to-Settings handoff and a route-dependent settings-save broker.
V81 scope: exact physically tested V80 base except boot.img, recovery.img, and system.img. It continuously loops the SPYCE animation, launches Boot Settings on its narrower readiness gate, retains Rockbox's true-boot-complete and writable-storage gate, and uses a route-independent session-long broker for validated atomic mapping persistence, acknowledgement, and orderly reboot.
Release state: physical V81 validation is required before declaring a public release.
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
