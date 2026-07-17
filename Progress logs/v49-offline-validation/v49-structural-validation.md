# Y2 V49 Structural Validation

Overall: `PASS`

ZIP SHA-256: `0E6A6E1EF26F113BB87DE033572566604DBC30DFC662AAB59BDD1254CE818953`

Changed files versus official stock: `boot.img, system.img`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_has_no_duplicate_members` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "recovery.img", "secro.img", "system.img", "userdata.img", "y2-v49-full-stock-v42-boot-system-pair.json", "y2-v49-full-stock-v42-boot-system-pair.md"] |
| `zip_members_exact` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_boot_and_system_differ_from_official` | `PASS` | ["boot.img", "system.img"] |
| `boot_is_exact_verified_v42` | `PASS` | "1287BA77FE4E911CF47835032F0923E1E8623FC50369704E2F6DA955A7884940" |
| `system_is_exact_verified_v42` | `PASS` | "D3D406C4839F48680C792E31B114384BF1CAE6BFA28B91DC3763A6FA761C4D4F" |
| `official_boot_and_system_references_verified` | `PASS` | {"boot": "8131020FAFDDB864D252B13F6BC7E83584487BD182D371D7E51F6244E2412F02", "system": "CA05F82CBB5374DC8C41163AA8C7276DE2F8AF4C56D7ADA7B6F2C581330A8455"} |
| `all_other_files_are_exact_official` | `PASS` | ["MT6582_Android_scatter.txt", "preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2", "lk.bin", "recovery.img", "secro.img", "logo.bin", "cache.img", "userdata.img"] |
| `v42_source_zip_verified` | `PASS` | "EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A" |
| `v42_boot_fits_official_partition` | `PASS` | {"boot_size": 5797888, "partition_size": 16777216} |
| `v42_system_sparse_layout_valid` | `PASS` | {"block_size": 4096, "checksum": 0, "chunk_counts": {"0xcac1": 137, "0xcac3": 63}, "chunk_header_size": 12, "expanded_size": 859832320, "file_header_size": 28, "major": 1, "minor": 0, "total_blocks": 209920, "total_chunks": 200} |
| `v42_system_fits_official_partition` | `PASS` | {"expanded_size": 859832320, "partition_size": 859832320} |
| `scatter_lk_and_recovery_are_exact_official` | `PASS` | {"MT6582_Android_scatter.txt": "E5FE03E9F3219CC9B5EAD27892F2DDB722ACC16ADCE3306D27FEB87893CD977E", "lk.bin": "BB1A93B4C1F02EAB09EBAD1314A8FDC25D94D3CA99771FC14E21CB18A289964A", "recovery.img": "1C14B5316BFC0542B4B3B3C6C75208FF6DA99E7302EF7C397AAA77E33CC6292C"} |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the manifest" |
| `manifest_encodes_pair_and_safety` | `PASS` | {"composition": {"all_other_required_files": "exact official Y2 v3.1.7-20260601 stock files", "boot.img": "exact boot.img from the verified original V42 ZIP", "changed_files_vs_official": ["boot.img", "system.img"], "system.img": "exact system.img from the verified original V42 ZIP"}, "flash_safety": "Use only the proven manual SP Flash Tool Download Only workflow. Never use the Innioasis automatic updater/CLI or Format All.", "physical_boundary": "Require a newly restored and passing official-stock baseline first. Run only the no-button stock UI/power/USB gate, stop at the first failure, and do not run Rockbox or another alternate route."} |
