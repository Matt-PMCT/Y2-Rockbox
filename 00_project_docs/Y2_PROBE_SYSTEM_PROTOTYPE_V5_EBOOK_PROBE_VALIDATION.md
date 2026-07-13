# Y2 Firmware Package Dry-Run Validation

This report is offline only. No device was connected and no write command was executed.

## Superseded Notice

Do not use V5. A later offline audit found the V5 build script called `y2_sparse_compat.py` with the rewrite arguments in the wrong order. The V5 raw filesystem contained the intended patched `MyLauncher.apk`, but the flash zip retained a stale sparse `system.img` from the base package. The physical V5 result matched that finding: the device booted but `E-book` still opened the stock e-book UI.

V6 was later superseded after a physical logo-hang boot failure. Use `12_build_outputs/y2-probe-system-prototype-rom-v7-bootlog.zip` instead.

## Result

- Payload root: `C:\Users\<user>\AppData\Local\Temp\y2_fw_validate_tlv4ass7`
- MT6582 scatter: `True`
- eastaeon82 project marker: `True`
- Y1 marker hits: `none`
- Missing required files: `none`
- Valid Y2 package shape: `True`
- Y2 SP Flash config matches expected full-restore plan: `True`
- Changed files vs official: `system.img`
- Changed critical files vs official: `none`

## Required File Hashes

| File | Exists | Size | SHA-256 | Matches Official |
| --- | --- | ---: | --- | --- |
| `MT6582_Android_scatter.txt` | `True` | 7666 | `e5fe03e9f3219cc9b5ead27892f2ddb722acc16adce3306d27feb87893cd977e` | `True` |
| `preloader_eastaeon82_wet_kk.bin` | `True` | 120384 | `4621b206b4211bf6f4bc14b7a52564a54ec87b0386fed0e3f6679f3f34caa1e7` | `True` |
| `MBR` | `True` | 512 | `4be9c92be18ba4169d4b050e18811c6650eab27a487f1c67f4a49efa01cd32a1` | `True` |
| `EBR1` | `True` | 512 | `0eca0f26847ffd17426ffd7c9e976a7e28017cf6bc454d6478c68d3b2c52a64e` | `True` |
| `EBR2` | `True` | 512 | `699e1e33054e944e7b1776a539cd41551f4a066abc51535ccfc3d50b44c4ffc7` | `True` |
| `lk.bin` | `True` | 242440 | `bb1a93b4c1f02eab09ebad1314a8fdc25d94d3ca99771fc14e21cb18a289964a` | `True` |
| `boot.img` | `True` | 5654528 | `8131020fafddb864d252b13f6bc7e83584487bd182d371d7e51f6244e2412f02` | `True` |
| `recovery.img` | `True` | 6039552 | `1c14b5316bfc0542b4b3b3c6c75208ff6da99e7302ef7c397aaa77e33cc6292c` | `True` |
| `secro.img` | `True` | 135168 | `acaf48de55477d23437a81e27241ec4cfb59186369919fdd942eae41bc262fb6` | `True` |
| `logo.bin` | `True` | 102593 | `028d12afefef0a9b3b24879bbc95a6dfb179e55955625474d9528fd5263b105d` | `True` |
| `system.img` | `True` | 499218812 | `cec46ef34288c11339e19db98a7ebeb28612dcf4b8c9c12ae433e2c45f009a9f` | `False` |
| `cache.img` | `True` | 6316180 | `4aaf54d75eb29fd157c8d796bb8434fef94f8117b9d5c2736bc81ab4a1a6a76a` | `True` |
| `userdata.img` | `True` | 15290768 | `552e325ecf2faffeb9351022147bbfda3b7cebe25df491b2d732e85c5c68f27c` | `True` |

## Full Restore Write Plan

| Partition | File | Region | Parttype | Offset | Size |
| --- | --- | --- | --- | ---: | ---: |
| `PRELOADER` | `preloader_eastaeon82_wet_kk.bin` | `EMMC_BOOT_1` | `boot1` | `0x0` | `0x1400000` |
| `PRELOADER` | `preloader_eastaeon82_wet_kk.bin` | `EMMC_BOOT_1` | `boot2` | `0x0` | `0x1400000` |
| `MBR` | `MBR` | `EMMC_USER` | `user` | `0x0` | `0x80000` |
| `EBR1` | `EBR1` | `EMMC_USER` | `user` | `0x80000` | `0x80000` |
| `EBR2` | `EBR2` | `EMMC_USER` | `user` | `0x4700000` | `0x80000` |
| `UBOOT` | `lk.bin` | `EMMC_USER` | `user` | `0x1d20000` | `0x60000` |
| `BOOTIMG` | `boot.img` | `EMMC_USER` | `user` | `0x1d80000` | `0x1000000` |
| `RECOVERY` | `recovery.img` | `EMMC_USER` | `user` | `0x2d80000` | `0x1000000` |
| `SEC_RO` | `secro.img` | `EMMC_USER` | `user` | `0x3d80000` | `0x600000` |
| `LOGO` | `logo.bin` | `EMMC_USER` | `user` | `0x4400000` | `0x300000` |
| `ANDROID` | `system.img` | `EMMC_USER` | `user` | `0x5180000` | `0x33400000` |
| `CACHE` | `cache.img` | `EMMC_USER` | `user` | `0x38580000` | `0x7e00000` |
| `USRDATA` | `userdata.img` | `EMMC_USER` | `user` | `0x40380000` | `0x32000000` |

## Y2 SP Flash Config Check

- Config path: `13_external_tools\Innioasis-Updater\install_rom_sp_y2.xml`
- Exists: `True`
- Chip: `MT6582`
- Scatter: `MT6582_Android_scatter.txt`
- Download agent: `MTK_AllInOne_DA.bin`
- Enabled commands: `format-download`
- Auto-format flag: `FormatAll`

Enabled ROM files, in SP Flash order:

- `preloader_eastaeon82_wet_kk.bin`
- `MBR`
- `EBR1`
- `lk.bin`
- `boot.img`
- `recovery.img`
- `secro.img`
- `logo.bin`
- `system.img`
- `cache.img`
- `userdata.img`

## MTK Offset Script Preview

These are inert dry-run text lines only. This tool does not write this script to the firmware payload folder and does not run `mtk.py`.

```text
wo 0x0 0x1d640 preloader_eastaeon82_wet_kk.bin --parttype boot1
wo 0x0 0x1d640 preloader_eastaeon82_wet_kk.bin --parttype boot2
wo 0x0 0x200 MBR
wo 0x80000 0x200 EBR1
wo 0x4700000 0x200 EBR2
wo 0x1d20000 0x3b308 lk.bin
wo 0x1d80000 0x564800 boot.img
wo 0x2d80000 0x5c2800 recovery.img
wo 0x3d80000 0x21000 secro.img
wo 0x4400000 0x190c1 logo.bin
wo 0x5180000 0x1dc1797c system.img
wo 0x38580000 0x606094 cache.img
wo 0x40380000 0xe95190 userdata.img
```

## Package Diff Gate

When validating a future prototype against official stock:

- Critical file changes require a separate written reason and proven recovery path.
- Critical files are `preloader_eastaeon82_wet_kk.bin`, `MBR`, `EBR1`, `lk.bin`, `boot.img`, `recovery.img`, and `secro.img`.
- First prototype should avoid critical changes and prefer app/resource payload changes only.
- Current changed critical files: `none`
- Current changed app/payload files: `system.img`

## Command Plan

Do not run these commands yet. They are shown to document what a full restore tool would prepare.

SP Flash Tool mode:

```text
install_rom_sp_y2.xml -> format-download -> da-download-all
```

MTKClient script mode:

```text
mtk.py script --preloader preloader_eastaeon82_wet_kk.bin y2_mtk_install.script
```

Safety:

- This plan includes preloader, MBR, EBR, system, cache, and userdata writes.
- It is a whole-firmware restore path, not an APK install path.
- `FormatAll` is destructive and would erase/rewrite user data and partition tables.
- The MTK preview uses raw offset writes; sparse images may need conversion before a real script is valid.
- Keep this dry-run only until read-only backup/restore confidence is established.
