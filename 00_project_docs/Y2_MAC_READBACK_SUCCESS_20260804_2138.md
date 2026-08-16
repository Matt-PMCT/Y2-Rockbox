# Y2 Mac Readback Success

**Recorded:** 2026-08-04 21:38 AEST (Australia/Sydney)

## Result

The inspected Innioasis Updater 1.1.7 read-only path completed a physical Y2
readback on Apple Silicon macOS. No flash, erase, format, unlock, or eMMC write
operation was run.

The working physical entry sequence was:

1. Power the Y2 fully off and disconnect USB.
2. Start `Read Test`.
3. Hold Volume Up and Volume Down together while connecting USB.
4. Release the buttons after MTKClient detects BROM.

The session reached BROM, uploaded both temporary DA stages to RAM, identified
the MT6582 and eMMC, and completed all configured reads.

## Preserved private evidence

The temporary output was copied to:

`local-inputs/device-recovery/20260804-213757-mac-readback/`

This directory is excluded by `.gitignore` because it contains device-unique
NVRAM/PROTECT data. Do not publish or share the raw files.

All nine dump files pass the SHA-256 values recorded in `manifest.json`.
`readback.log` is preserved beside them.

## Cross-checks

- `boot1_full.bin` SHA-256 is
  `81764D412B2FEE5C409FEA82E4E36B5266534F6F06A519AFA20CB012949BDE8A`.
  This exactly matches the earlier live `v33-mmcblk0boot0.bin` capture.
- `boot2_full.bin` SHA-256 is
  `BB9F8DF61474D25E71FA00722318CD387396CA1736605E1248821CC0DE3D3AF8`.
  This exactly matches the earlier live `v33-mmcblk0boot1.bin` capture.
- The captured user-area data contains exact V88 copies of `MBR`, `EBR1`,
  `boot.img`, `recovery.img`, `secro.img`, `logo.bin`, and `EBR2`.

## Important offset finding

The readback bytes are valid, but the current manifest's user-area coverage
labels are not yet safe for restoration or flash planning.

For the exact V88 members checked above, data appears in the captured
`user_head` file at:

`scatter physical_start_addr + 0xB80000`

The current readback manifest instead labels covered partitions using:

`scatter physical_start_addr + 0x800000`

Therefore the manifest can say a partition is covered while pointing to the
wrong location within the capture. Treat the raw capture as preserved evidence,
not as a restore-ready partition set.

Offline calibration is now preserved in:

`local-inputs/device-recovery/20260804-213757-mac-readback/address-map-validation.json`

The independent validator `00_tools/validate_y2_mac_readback.py` derived
`0xB80000` from eight exact V88 anchors: `MBR`, `EBR1`, `UBOOT`, `BOOTIMG`,
`RECOVERY`, `SEC_RO`, `LOGO`, and `EBR2`. A repeat run produced byte-identical
JSON, while the stock 3.1.7 package was rejected for insufficient matching
anchors.

## Qualification status

- Mac BROM entry: **passed**
- MT6582 identification and DA connection: **passed**
- eMMC boot-region readback: **passed and independently matched**
- eMMC user-area read transport: **passed**
- Preserved user-area address mapping: **passed offline with eight anchors**
- Initial 2026-08-04 updater manifest mapping: **incorrect; do not use**
- Corrected read-test launcher address calibration: **passed physically**
- Mac flashing or stock rollback: **not tested and not authorized**

## Launcher integration

`y2-rbox-toolchains/run_innioasis_readback_ui.py` now calibrates the physical
EMMC_USER bias after the header capture and before partition-level reads. It
requires unique `MBR`, `EBR1`, and `EBR2` payload matches spanning at least
`0x4000000`, requires all matching structural anchors to agree, corrects the
in-memory partition addresses, and records the evidence in the manifest. It
fails closed if those conditions are not met.

Offline tests against the preserved capture passed with both the stock 3.1.7
package selected during the physical session and the V88 package. Both derived
`0xB80000` from `MBR`, `EBR1`, `SEC_RO`, and `EBR2`. The hook corrected the
original MBR offset from `0x800000` to `0xB80000`, wrote a passing calibration
record to a temporary manifest, and rejected a truncated capture.

On 2026-08-05, a second physical read-only session showed that the compiled
updater had already reused the earlier evidence as an equivalent linear mapping:
`linear_start_addr - 0x880000`. This correctly resolved MBR to `0xB80000` and
EBR2 to `0x5280000`, but the first launcher hook rejected the `linear` mode name
after safely reading boot1, boot2, and the 93 MiB user header. No write operation
ran. The hook was corrected offline to normalize final partition offsets from
`physical_start_addr + calibrated_bias`, regardless of the updater's internal
physical/linear representation. Tests against the new capture passed for both
the existing linear mapping (zero adjustment) and the old physical fallback
(`+0x380000` adjustment).

## Corrected physical qualification

The corrected launcher completed a third physical read-only session on
2026-08-05 at 08:50 AEST. The live hook derived physical bias `0xB80000` from
unique `MBR`, `EBR1`, `SEC_RO`, and `EBR2` anchors. Its existing equivalent
linear mapping required zero adjustment. All nine configured dumps completed,
the final manifest has status `complete`, and its 15 covered-partition entries
use the calibrated addresses. No flash, erase, format, unlock, or eMMC write ran.

The completed private evidence is preserved at:

`local-inputs/device-recovery/20260805-085000-mac-calibrated-readback/`

The directory is ignored by Git and includes the terminal log, completed
manifest, nine dumps, and `address-map-validation.json`. Every manifest dump
hash passed. The boot-region hashes again exactly matched the earlier qualified
live captures. The independent V88 validator classified the manifest as
`already_calibrated` and confirmed eight exact anchors: `MBR`, `EBR1`, `UBOOT`,
`BOOTIMG`, `RECOVERY`, `SEC_RO`, `LOGO`, and `EBR2`.
