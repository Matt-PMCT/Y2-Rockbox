# Y2 Mac Gate A Handoff

> **Superseded:** Gate A remains passed, but Gate B's offline preflight found a
> protected-partition blocker. Continue from
> `Y2_MAC_GATE_B_BLOCKER_HANDOFF_20260805_0931.md`.

**Recorded:** 2026-08-05 08:57 AEST (Australia/Sydney)

## Safe stopping state

- Y2 fully powered off and absent from USB.
- InnioasisUpdater and Read Test process closed.
- Only an unrelated idle Terminal remains.
- No flash, erase, format, unlock, or eMMC write ran.

## Gate result

Physical Gate A is passed. Two BROM/LEGACY DA readback sessions completed on
the same Mac, cable, signed updater, and locked stock package. The corrected
session produced a complete manifest with nine dumps and 15 covered
partitions. All manifest hashes, known boot-region hashes, and eight independent
V88 payload anchors passed.

The updater's existing linear mapping:

`linear_start_addr - 0x880000`

and the independently derived physical mapping:

`physical_start_addr + 0xB80000`

resolve to the same partition offsets. The live launcher required zero
adjustment and recorded the passing calibration in the manifest.

## Preserved private evidence

Corrected completed session:

`local-inputs/device-recovery/20260805-085000-mac-calibrated-readback/`

This ignored directory contains the completed manifest, nine dumps, readback
log, and `address-map-validation.json`. Do not publish it because the user-head
capture includes device-unique protected data.

Earlier completed session retained for repeat-detection evidence:

`local-inputs/device-recovery/20260804-213757-mac-readback/`

## Qualified components

- Signed InnioasisUpdater 1.1.7, Team ID `B3CB9YD44P`
- Read Test launcher SHA-256:
  `6E7A7BAD7F3F7584D0033806DDA2BFFDE0FC2159ACB000DAA7C01A62BD9606D1`
- Locked stock Mac ROM SHA-256:
  `DD4FE73D2417C26AE55069AAABC9C71DE2E4AE5AF85EB4FDCA34627F34630F3B`
- Corrected manifest SHA-256:
  `5099DACBF8F023DF1525308E3C89B3B3819D319F37551ACFBE3586A881159292`
- Address validation SHA-256:
  `54175A8F636AD0EB7EE3ADC8CFB9AFF5F15D66274FF2FC29041BCC2B273E61DF`
- Readback log SHA-256:
  `CEBC7579D68FF5B42DD2001E00F79D1A89BE5CCA5A8E7BFFC9D0277EB487C00F`

## Resume point

The offline Gate B preflight has now run twice and failed closed. The installed
1.1.7 worker's visible 12-entry plan is correct, but its `safe_full_flash`
runtime cleanup adds format/zero-fill operations for `PROTECT_F`, `PROTECT_S`,
`SECCFG`, and `EXPDB`. The first two contain nonzero device-unique data in the
qualified readback.

Preflight report:

`build-intermediates/y2-stock-recovery/gate-b-preflight/preflight.md`

Resume with offline remediation only. Remove or narrowly suppress those
auxiliary resets for this qualified Y2 stock path, then require the complete
preflight to pass with exactly 12 writes and zero additional resets. Do not
connect the Y2 or start a stock restore.
