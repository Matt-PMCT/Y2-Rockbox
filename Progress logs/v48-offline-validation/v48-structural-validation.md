# Y2 V48 Structural Validation

Overall: `PASS`

ZIP SHA-256: `9DB7AA190C5D433D9AB6690184DEF5C7520F469E8DBB0F360281AF30FCA1FCBD`

Changed files versus official stock: `lk.bin`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_has_no_duplicate_members` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "recovery.img", "secro.img", "system.img", "userdata.img", "y2-v48-full-stock-v42-lk-isolation.json", "y2-v48-full-stock-v42-lk-isolation.md"] |
| `zip_members_exact` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_lk_differs_from_official` | `PASS` | ["lk.bin"] |
| `lk_is_exact_verified_v42` | `PASS` | "C17FCD4F010F856CE6D0CA11F0D6E886DBAC1A996659C22E51F7B295E0C55E45" |
| `official_lk_reference_verified` | `PASS` | "BB1A93B4C1F02EAB09EBAD1314A8FDC25D94D3CA99771FC14E21CB18A289964A" |
| `all_nonlk_files_are_exact_official` | `PASS` | ["MT6582_Android_scatter.txt", "preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2", "boot.img", "recovery.img", "secro.img", "logo.bin", "system.img", "cache.img", "userdata.img"] |
| `v42_source_zip_verified` | `PASS` | "EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A" |
| `v42_lk_fits_official_uboot_partition` | `PASS` | {"lk_size": 242440, "partition_size": 393216} |
| `scatter_is_exact_official` | `PASS` | "E5FE03E9F3219CC9B5EAD27892F2DDB722ACC16ADCE3306D27FEB87893CD977E" |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the manifest" |
| `manifest_encodes_scope_and_safety` | `PASS` | {"composition": {"all_other_required_files": "exact official Y2 v3.1.7-20260601 stock files", "changed_files_vs_official": ["lk.bin"], "lk.bin": "exact lk.bin from the verified original V42 ZIP"}, "flash_safety": "Use only the proven manual SP Flash Tool Download Only workflow. Never use the Innioasis automatic updater/CLI or Format All.", "physical_boundary": "Require a newly restored and passing official-stock baseline first. On a no-button boot, stop at the first UI, timeout, sleep/wake, or USB failure. Do not run Rockbox or another alternate route."} |
