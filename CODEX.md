# Codex Working Instructions

This project is a safety-first Android-hosted Rockbox port for the Innioasis Y2.

Before any Beta v1.2.0 branch work, read and follow `AGENTS.md` and
`00_project_docs/BETA_2_GATE_EXECUTION_ORDER.md`. Every writing agent must use
its own branch and worktree; final integration and physical acceptance remain
sequential.

Current restart handoff:
`00_project_docs/Y2_V99_RUNTIME_COMPLETION_BUILD_AND_TEST.md`. Read it plus the
protected-readback handoff it references before any new device action.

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
Current installed candidate: V98 boot-presentation test; saved normal route was
last physically set to Stock
V95 artifact SHA-256: 625761FEC6EF59D783F2197C9356E10F5296A46341B11643C56EDDEF483540E8
V95 offline result: 21/21 focused checks passed; only system.img differs from accepted V88.
Latest physical result: V95 passed Boot Settings entry, saved Rockbox route, 480x360 framebuffer, playback, controls, seeking, sleep/wake, power-off and cold Rockbox boot. Save & Restart UX/reboot is not accepted; Stock, USB, time, A2DP, haptics and PictureFlow still require regression.
Protected-range status: complete 2026-08-06 readback proved PROTECT_F/PROTECT_S/EXPDB contain intact coherently evolved live data; no restore write was performed and the older backup must not overwrite them.
V96 package status: the V95 delay is diagnosed as a roughly 109-second provider-readiness block; the V96 APK/system current-boot readiness gate passes 10/10 and the complete package passes 12/12. APK SHA-256 is 1864BC54F679E2E85381BF7D027D1BA22DF854690A6A4518ABEC310626DB9FFB; system.img SHA-256 is 64988D9A18713D06E639DF6A68674F0827CBD82E4B242E9455A6BD87C82D5FF4; full-package SHA-256 is 15F818151760486F0FD80D551806334063BEF733370B28A74C39E472897CAD6B.
V96 writer status: offline-only binding passes 10/10 against the exact package; binding SHA-256 is 35CD3B93E016EA57AD8D5668A7B7DCCFEC84238F237EEC90C4FC6F3417494176. It has no execution branch or launcher, and no device was accessed.
V96 execution status: wrapper SHA-256 F79DF24647894627D17FB20432ACDE4EB7A4BB124CA1691F1734F0A48BD9D09F and launcher SHA-256 06FDF62C5118443DA2FBBAC304B00DE2FC22BD19B3AE076388CE747468842677 pass 10/10 offline checks. A real launcher run stopped on `N`; physical execution never started.
V99 status: deterministic full candidate passes runtime/package 9/9,
guarded-writer 7/7, and execution-wrapper 7/7 offline gates. Full-package SHA-256
is 259CFE66B178B90C405BF2408C4CEC92A90BDE8C6014E66E39139E27BE59EB81.
No V99 device access or write has occurred.
Next scope: with explicit approval and the Y2 fully off/disconnected, start the
exact V99 guarded launcher and stop at its first arm prompt. Continue one
operator step at a time.
Release state: V95 is not release-ready. Unsafe updater cleanup, remaining physical regression, formal Mac recovery repetition, reproducible canonical builds, clean public history and a user-side patcher remain open.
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
