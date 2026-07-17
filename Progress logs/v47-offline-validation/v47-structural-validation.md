# Y2 V47 Structural Validation

Overall: `PASS`

ZIP SHA-256: `B1711DB75DC6CC94C6EBB22E52C9FCCCAAC891C0936289B4743B5568B0C0F3AF`

Changed files versus official stock: `system.img`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_has_no_duplicate_members` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "recovery.img", "secro.img", "system.img", "userdata.img", "y2-v47-full-stock-v42-system-isolation.json", "y2-v47-full-stock-v42-system-isolation.md"] |
| `zip_members_exact` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_system_differs_from_official` | `PASS` | ["system.img"] |
| `system_is_exact_verified_v42` | `PASS` | "D3D406C4839F48680C792E31B114384BF1CAE6BFA28B91DC3763A6FA761C4D4F" |
| `official_system_reference_verified` | `PASS` | "CA05F82CBB5374DC8C41163AA8C7276DE2F8AF4C56D7ADA7B6F2C581330A8455" |
| `all_nonsystem_files_are_exact_official` | `PASS` | ["MT6582_Android_scatter.txt", "preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2", "lk.bin", "boot.img", "recovery.img", "secro.img", "logo.bin", "cache.img", "userdata.img"] |
| `v42_source_zip_verified` | `PASS` | "EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A" |
| `v42_system_sparse_layout_valid` | `PASS` | {"block_size": 4096, "checksum": 0, "chunk_counts": {"0xcac1": 137, "0xcac3": 63}, "chunk_header_size": 12, "expanded_size": 859832320, "file_header_size": 28, "major": 1, "minor": 0, "total_blocks": 209920, "total_chunks": 200} |
| `v42_system_expanded_size_fits_official_partition` | `PASS` | {"expanded_size": 859832320, "partition_size": 859832320} |
| `scatter_is_exact_official` | `PASS` | "E5FE03E9F3219CC9B5EAD27892F2DDB722ACC16ADCE3306D27FEB87893CD977E" |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the manifest" |
| `manifest_encodes_scope_and_safety` | `PASS` | {"composition": {"all_other_required_files": "exact official Y2 v3.1.7-20260601 stock files", "changed_files_vs_official": ["system.img"], "system.img": "exact system.img from the verified original V42 ZIP"}, "flash_safety": "Use only the proven manual SP Flash Tool Download Only workflow. Never use the Innioasis automatic updater/CLI or Format All.", "physical_boundary": "On a no-button boot, stop at the first timeout, sleep/wake, or USB failure. Do not run Rockbox unless the complete stock gate passes."} |
