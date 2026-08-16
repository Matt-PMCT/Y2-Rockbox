# Y2 Mac Readback Handoff

> **Superseded:** The macFUSE blocker and this resume point were resolved.
> Continue from `Y2_MAC_GATE_A_HANDOFF_20260805_0857.md`.

**Recorded:** 2026-08-04 21:20 AEST (Australia/Sydney)

## Safe stopping state

- Y2 powered off and disconnected.
- microSD removed.
- Read Test helper and updater window closed.
- No flash was started and no device writes occurred.
- The read test failed before device connection because the Python environment could not load the macFUSE system library.

## Exact failure

`OSError: Unable to find libfuse`

Preserved log:

`00_project_docs/logs/innioasis-read-test-20260804-211846.log`

Log SHA-256:

`ca0dd1aea987d5b6791c83bc8f82f759db52e540203255ed3ab54378f6cc1f8b`

## Prepared read-test environment

- Official signed app: `/Applications/InnioasisUpdater.app` (version 1.1.7)
- Local launcher: `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox-toolchains/Launch Innioasis Read Test.command`
- Python launcher: `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox-toolchains/run_innioasis_readback_ui.py`
- Python environment: `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox-toolchains/innioasis-readback-venv`
- The launcher runs the updater's inspected 1.1.7 Python code and only unhides its existing `Read Test` button.

## Selected recovery package

`/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox/dist/y2-stock-3-1-7-recovery/mac/rom_y2.zip`

Expected SHA-256:

`dd4fe73d2417c26ae55069aaabc9c71de2e4ae5af85eb4fdca34627f34630f3b`

## Resume point

After Terminal and iTerm have been fully quit and reopened, keep the Y2 off and disconnected. First verify that the macFUSE system library is installed and loadable from the readback Python environment. Do not reconnect the Y2 or rerun Read Test until that offline check passes.
