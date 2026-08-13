# Y2 Mac Gate B Blocker Handoff

**Recorded:** 2026-08-05 09:31 AEST (Australia/Sydney)

**Superseded:** 2026-08-05 by
`Y2_MAC_GATE_B_PREFLIGHT_PASS_HANDOFF_20260805_0942.md`. This file preserves
the fail-closed blocker discovery; the protected-reset policy has since been
remediated by a qualified launcher and the complete offline preflight passes.

## Safe stopping state

- Y2 fully powered off and absent from USB.
- InnioasisUpdater and Read Test process closed.
- Physical Gate A remains passed with two preserved readback sessions.
- No flash, erase, format, unlock, or eMMC write ran.
- Physical Gate B has not started.

## Passed preflight checks

The locked official stock source, Windows output, Mac ROM, independent hashes,
ZIP CRCs, image fit, and Windows-to-Mac provenance all passed again.

Installed InnioasisUpdater 1.1.7 produced the exact visible macOS LEGACY order:

```text
MBR, EBR1, UBOOT, BOOTIMG, RECOVERY, SEC_RO, LOGO, EBR2,
ANDROID, CACHE, USRDATA, PRELOADER
```

Nothing was skipped. Whole-user formatting is disabled, PRELOADER targets
EMMC_BOOT_1 last, and the independently calibrated physical mapping is
`physical_start_addr + 0xB80000`.

## Blocking finding

The worker also marks this package `safe_full_flash` and calls its runtime-reset
path before the visible writes. That path formats each selected range and falls
back to zero-filling it if formatting fails. It selects four extra partitions:

```text
PROTECT_F  0x1480000 + 0xA00000
PROTECT_S  0x1E80000 + 0xA00000
SECCFG     0x2880000 + 0x020000
EXPDB      0x5300000 + 0xA00000
```

The qualified readback proves `PROTECT_F` has 15,963 nonzero bytes and
`PROTECT_S` has 11,305 nonzero bytes. These are device-unique protected
partitions. Resetting them violates Gate B and adds operations outside the
approved 12-entry boundary.

The offline preflight was repeated unchanged and reproduced the same four
resets. Both runs accessed no device and exited fail-closed.

## Evidence

```text
build-intermediates/y2-stock-recovery/gate-b-preflight/preflight.json
SHA-256: 99A0D920BBB9A882E76DF6C3BEAE9B6CDE8F1C108C438B426A8DC105387F67A3

build-intermediates/y2-stock-recovery/gate-b-preflight/preflight.md
SHA-256: 79B661B5F1A80DEA97B328993966AB08C8FBD1E1B8F44CE38CA277EF97A9B2C1

00_tools/verify_y2_mac_gate_b_preflight.py
SHA-256: 5F8C9AB994E8694D288F3A5FD622C1D9BF30184D8C68F66ED94391F20EAEFB48
```

## Resume point

Remain offline. Remediate the installed worker's Y2 stock runtime-reset policy
so the final plan has the same 12 ordered image writes and zero auxiliary
resets. Then rerun the complete preflight and require a passing result.

Do not connect the Y2 or start a stock restore. A passing offline preflight
would still not authorize a physical write; that requires separate explicit
approval.
