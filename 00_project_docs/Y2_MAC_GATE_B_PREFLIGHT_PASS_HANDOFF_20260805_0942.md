# Y2 Mac Gate B Preflight-Pass Handoff

**Recorded:** 2026-08-05 09:42 AEST (Australia/Sydney)

**Superseded:** 2026-08-05 by
`Y2_MAC_GATE_B_GUARD_BYPASS_RECOVERY_HANDOFF_20260805_1035.md`. The physical
run proved the in-process guard was not inherited by the spawned flash child.
Do not reuse the qualified stock-restore launcher described below.

## Safe stopping state

- Y2 fully powered off and absent from USB.
- InnioasisUpdater and Read Test are closed.
- Physical Gate A remains passed with its private calibrated readback intact.
- Offline Gate B preflight passed.
- No flash, erase, format, unlock, or eMMC write ran.
- Physical Gate B has not started and is not authorized by this handoff.

## Qualified stock-restore entry point

Use only this separate launcher for Physical Gate B; do not start the restore
from the unmodified updater entry point:

```text
../y2-rbox-toolchains/Launch Qualified Y2 Stock Restore.command
SHA-256: DEF1D28B1D56BF1FBC54E60BA1ABF03B631F689146A2ADE751378E5760EB55B2

../y2-rbox-toolchains/run_innioasis_y2_stock_restore_ui.py
SHA-256: 6344485A26EAB93986A3BE09E69EFFEA419827DE8F8E537A65D24232ACE2DBFA
```

The launcher pins:

- canonical stock package SHA-256
  `DD4FE73D2417C26AE55069AAABC9C71DE2E4AE5AF85EB4FDCA34627F34630F3B`;
- scatter SHA-256
  `E5FE03E9F3219CC9B5EAD27892F2DDB722ACC16ADCE3306D27FEB87893CD977E`;
- completed Gate A manifest, address validation, log hashes, nine dumps,
  eight anchors, and calibrated USER bias `0xB80000`;
- exact MT6582 LEGACY/BROM/eMMC strategy and segmented USER writes;
- every calibrated USER start and PRELOADER in EMMC_BOOT_1 last.

It requires the installed worker's original reset set to equal the four known
`PROTECT_F`, `PROTECT_S`, `SECCFG`, and `EXPDB` operations, then suppresses
exactly those operations. Any changed prerequisite fails closed before a
format or write branch.

## Qualified plan

The final image order is exactly:

```text
MBR, EBR1, UBOOT, BOOTIMG, RECOVERY, SEC_RO, LOGO, EBR2,
ANDROID, CACHE, USRDATA, PRELOADER
```

Result: 12 approved image writes, zero auxiliary resets.

## Reproduced offline evidence

The complete preflight ran twice with no device access. After excluding the
verification timestamp, both JSON reports were byte-identical. Fail-closed
tests all passed for:

- wrong package;
- unarmed worker;
- old `0x800000` address;
- changed write order;
- changed MTK profile;
- start wrapper arms the guard before delegation.

```text
build-intermediates/y2-stock-recovery/gate-b-preflight/preflight.json
SHA-256: 695658FB5ECD4FAEBE5860FD39983E1307A5218C17B2C7F65E88B27601031809

build-intermediates/y2-stock-recovery/gate-b-preflight/preflight.md
SHA-256: 1E4B1AB270C6041A659F2DBBB828CEF6302BC875D4355B23EADF2E5CD09636BA

00_tools/verify_y2_mac_gate_b_preflight.py
SHA-256: B01B73037025729B8CCB5EFC1D63FC0F93C8FD798BA0FE84BCD372C7585195F3
```

Status: `offline-pass-explicit-physical-approval-required`.

## Resume point

Remain powered off and disconnected until the user explicitly approves the
physical Gate B workflow. That workflow is destructive: it writes the complete
official-stock 12-entry plan and replaces Android, cache, and user data.

Approval to prepare/open the qualified session does not waive the plan checks;
stop before connection if the package, hashes, displayed plan, profile, or
guard status differs from this handoff.
