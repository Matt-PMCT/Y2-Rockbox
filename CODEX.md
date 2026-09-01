# Codex Working Instructions

This project is a safety-first Android-hosted Rockbox port for the Innioasis Y2.

Before any Beta v1.2.0 branch work, read and follow `AGENTS.md` and
`00_project_docs/BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md`, followed by
`00_project_docs/BETA_2_GATE_EXECUTION_ORDER.md`. Every writing agent must use
its own branch and worktree; final integration and physical acceptance remain
sequential. The updater/package gate applies to every future beta and must be
acknowledged before any public/tester release candidate is compiled or
packaged.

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
Current installed candidate: Integrity Baseline V3; latest saved normal route was Stock
Accepted development baseline package SHA-256: 0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C
Accepted parent implementation commit: 66175E47DE63D2ED047629E3DDC92976BB17A1EB
Accepted Rockbox Android submodule commit: FC7E0796B52A850B0672B15185DFED9980375C85
Integrity V3 result: deterministic build and 20/20 offline validation passed; guarded physical flash and the focused clock, saved-route, USB-return, feedback, playback and power regression passed. It is the mandatory P11-onward development baseline.
Protected-range status: complete 2026-08-06 readback proved PROTECT_F/PROTECT_S/EXPDB contain intact coherently evolved live data; no restore write was performed and the older backup must not overwrite them.
Baseline lock: config/y2-beta2-current-accepted-baseline.json
Next scope: P11 must incorporate current local `main`, including the 2026-08-22 Now Playing Centre-context mapping, and create a newly hashed PictureFlow candidate before physical qualification. SHA-256 6BDEA5A57E7AD5A598ABFFFC562FE56EB6B5F30FC85CE406B64E5ED80940E9AA and all earlier PictureFlow/integrity packages are superseded as future test inputs.
Release state: the Beta V2 runtime passed P17 through the guarded five-target writer, but public installer qualification P18 is blocked after two Windows updater failures. All project-owned Beta V2 flash assets are withdrawn; do not rebuild, flash, publish, catalogue, or mirror a beta package until `BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md` is satisfied.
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
