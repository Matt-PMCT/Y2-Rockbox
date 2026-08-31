# P16 V1 offline validation

Date: 2026-08-31

Status: **Ready for physical test; not passed**

## Identity

- Branch: `beta2/15-stock-rollback-recovery`
- Accepted `main`: `f24999288f5d6968a2d49747a7395258fe54afdd`
- Control-build source commit: `ffe683ac12ff01f28c3317ed05c347615910173d`
- Rockbox submodule: `4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab`
- Artifact: `build-intermediates/beta2-p16-stock-rollback-recovery-v1-control-test.zip`
- Artifact SHA-256: `678c815e720f746c3329d13a292fcbbefd5864a0fabaf105903330df57ccf12b`

## Offline result

- Two consecutive source builds were byte-identical.
- Focused validation: `PASS 16/16`.
- Device accessed: `false`.
- Protected snapshot plan: 31,457,280 read-only bytes; zero writes, erases,
  formats, or resets.
- Official Stock plan: 12 hash-bound writes; zero auxiliary protected resets,
  zero protected-range overlaps, no whole-user erase, preloader last.
- Accepted P15 plan: 5 state-preserving writes; zero protected-range overlaps,
  no whole-user erase, and full Android readback bound to the accepted image.
- The updater tools automatically re-exec inside the proven dedicated Python
  3.10 environment required by Innioasis updater bytecode.

## Required physical order

1. Capture the pre-rollback protected snapshot.
2. Perform the guarded official Stock rollback.
3. Capture again and prove protected ranges byte-identical.
4. Pass the official Stock regression.
5. Reinstall the exact physically accepted P15 runtime.
6. Capture again and prove protected ranges byte-identical.
7. Pass Rockbox, Stock, Boot Settings, sleep/wake, and USB regression.

Each operation is separate and fail-closed. Private protected-range evidence is
device-unique and must remain under ignored `local-inputs`, never Git.
