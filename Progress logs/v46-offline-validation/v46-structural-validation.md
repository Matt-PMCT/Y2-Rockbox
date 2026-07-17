# Y2 V46 Structural Validation

Overall: `PASS`

ZIP SHA-256: `68B1EC37EC149B1F57C178BBE83FC4A089C600D800F14FE6BE1CAB02FD365262`

Changed files versus official stock: `boot.img`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_has_no_duplicate_members` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "recovery.img", "secro.img", "system.img", "userdata.img", "y2-v46-full-stock-v42-boot-isolation.json", "y2-v46-full-stock-v42-boot-isolation.md"] |
| `zip_members_exact` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_boot_differs_from_official` | `PASS` | ["boot.img"] |
| `boot_is_exact_verified_v42` | `PASS` | "1287BA77FE4E911CF47835032F0923E1E8623FC50369704E2F6DA955A7884940" |
| `official_boot_reference_verified` | `PASS` | "8131020FAFDDB864D252B13F6BC7E83584487BD182D371D7E51F6244E2412F02" |
| `all_nonboot_files_are_exact_official` | `PASS` | ["MT6582_Android_scatter.txt", "preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2", "lk.bin", "recovery.img", "secro.img", "logo.bin", "system.img", "cache.img", "userdata.img"] |
| `v42_source_zip_verified` | `PASS` | "EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A" |
| `v42_boot_fits_official_boot_partition` | `PASS` | {"boot_size": 5797888, "partition_size": 16777216} |
| `scatter_is_exact_official` | `PASS` | "E5FE03E9F3219CC9B5EAD27892F2DDB722ACC16ADCE3306D27FEB87893CD977E" |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the manifest" |
| `manifest_encodes_scope_and_safety` | `PASS` | {"composition": {"all_other_required_files": "exact official Y2 v3.1.7-20260601 stock files", "boot.img": "exact boot.img from the verified original V42 ZIP", "changed_files_vs_official": ["boot.img"]}, "flash_safety": "Use only the proven manual SP Flash Tool Download Only workflow. Never use the Innioasis automatic updater/CLI or Format All.", "physical_boundary": "The official-stock factory power/USB baseline passed immediately before this test. On a no-button boot, stop at the first timeout, sleep/wake, or USB failure. Do not run Rockbox unless the complete stock gate passes."} |
