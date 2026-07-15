# Y2 V26 Boot-Chain Key Analysis

This is offline static analysis of stock preloader/LK binaries.

## preloader

- Path: `Y2 - Stock\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin`
- Size: `120384` bytes
- Base candidates: 0x0, 0x201000, 0x100000, 0x200000

### Target Strings
- `Enter mtk_kpd_gpio_set!` at file offset `0x179c1`; literal xrefs: `0`
- `kpd debug column` at file offset `0x179db`; literal xrefs: `0`
- `kpd debug row` at file offset `0x17a0e`; literal xrefs: `0`
- `kpd write fail` at file offset `0x17a3e`; literal xrefs: `0`
- `kpd read addr` at file offset `0x17a5c`; literal xrefs: `0`
- `power key is pressed` at file offset `0x17aa4`; literal xrefs: `0`
- `key %d is pressed` at file offset `0x17aba`; literal xrefs: `0`
- `download keys are pressed` at file offset `0x17acd`; literal xrefs: `0`
- `boot mode: %d` at file offset `0x18b1f`; literal xrefs: `0`
- `MTK_BYPASS_KEY`: not found

### Candidate Disassembly Windows
## lk

- Path: `Y2 - Stock\y2_v3.1.7-20260601\y2_v3.1.7-20260601\lk.bin`
- Size: `242440` bytes
- Base candidates: 0x0, 0x81e00000, 0x80000000, 0x81f00000

### Target Strings
- `MT65XX_FACTORY_KEY` at file offset `0x287fc`; literal xrefs: `0`
- `MT65XX_BOOT_MENU_KEY` at file offset `0x28818`; literal xrefs: `0`
- `boot mode select` at file offset `0x2857e`; literal xrefs: `0`
- `[LK] boot mode is DOWNLOAD_BOOT` at file offset `0x285a8`; literal xrefs: `0`
- `=> FASTBOOT mode` at file offset `0x28321`; literal xrefs: `0`
- `RECOVERY` at file offset `0x2910c`; literal xrefs: `0`
- `RECOVERY` at file offset `0x396e8`; literal xrefs: `0`
- `RECOVERY` at file offset `0x3a8c8`; literal xrefs: `0`
- `RECOVERY` at file offset `0x3a908`; literal xrefs: `0`
- `kernel_charging_boot` at file offset `0x28308`; literal xrefs: `0`

### Candidate Disassembly Windows