# Y2 V50 Structural Validation

Overall: `PASS`

Checks: `26`

ZIP SHA-256: `8CE425C02C73E356D8B0F03BD4D840BE7F1DD6E7D6475CFD4BEB0BE74AE36EB0`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_has_no_duplicate_members` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "recovery.img", "secro.img", "system.img", "userdata.img", "y2-v50-full-stock-v42-boot-resident-home.json", "y2-v50-full-stock-v42-boot-resident-home.md"] |
| `zip_members_exact` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_boot_and_system_differ_from_official` | `PASS` | ["boot.img", "system.img"] |
| `boot_is_exact_verified_v42` | `PASS` | "1287BA77FE4E911CF47835032F0923E1E8623FC50369704E2F6DA955A7884940" |
| `system_is_exact_verified_v50` | `PASS` | "3AAF4DD8F90D4F6F1B07E02BF5DBB7D5CA50FCD78B769AFA3172CD2383BD53D6" |
| `all_other_files_are_exact_official` | `PASS` | ["MT6582_Android_scatter.txt", "preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2", "lk.bin", "recovery.img", "secro.img", "logo.bin", "cache.img", "userdata.img"] |
| `verified_source_hashes` | `PASS` | {"official_boot": "8131020FAFDDB864D252B13F6BC7E83584487BD182D371D7E51F6244E2412F02", "official_system": "CA05F82CBB5374DC8C41163AA8C7276DE2F8AF4C56D7ADA7B6F2C581330A8455", "v42_zip": "EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A"} |
| `v50_apk_hash_verified` | `PASS` | "B72C524639AA4E6205F6046FA7108D87081F9B57702DE2A51ACD16F843AA3E18" |
| `injected_apk_dump_exact` | `PASS` | "B72C524639AA4E6205F6046FA7108D87081F9B57702DE2A51ACD16F843AA3E18" |
| `apk_only_dex_and_signatures_changed_from_v42` | `PASS` | ["META-INF/ANDROIDD.RSA", "META-INF/ANDROIDD.SF", "META-INF/MANIFEST.MF", "classes.dex"] |
| `all_42_native_libraries_exact_v42` | `PASS` | {"changed_count": 0, "library_count": 42} |
| `compiled_class_delta_exact` | `PASS` | {"changed_classes": ["org/rockbox/Y2FirmwareHomeActivity.smali", "org/rockbox/Y2Marker.smali"], "v42_class_count": 148, "v50_class_count": 148} |
| `compiled_home_finish_removed` | `PASS` | "V42 finishes after stock launch; V50 remains resident behind stock" |
| `compiled_v50_marker_unique` | `PASS` | "V50 diagnostic filenames and build version are present in compiled code" |
| `priority_home_manifest_preserved` | `PASS` | {"home_category_count": 1, "priority": 1000} |
| `source_is_exact_v42_except_home_and_marker` | `PASS` | ["android/src/org/rockbox/Y2FirmwareHomeActivity.java", "android/src/org/rockbox/Y2Marker.java"] |
| `boot_fits_partition` | `PASS` | {"partition": 16777216, "size": 5797888} |
| `system_sparse_layout_valid_no_fill` | `PASS` | {"block_size": 4096, "checksum": 0, "chunk_counts": {"0xcac1": 137, "0xcac3": 63}, "chunk_header_size": 12, "expanded_size": 859832320, "file_header_size": 28, "major": 1, "minor": 0, "total_blocks": 209920, "total_chunks": 200} |
| `system_fits_partition` | `PASS` | {"expanded_size": 859832320, "partition": 859832320} |
| `lk_recovery_and_scatter_exact_official` | `PASS` | {"MT6582_Android_scatter.txt": "E5FE03E9F3219CC9B5EAD27892F2DDB722ACC16ADCE3306D27FEB87893CD977E", "lk.bin": "BB1A93B4C1F02EAB09EBAD1314A8FDC25D94D3CA99771FC14E21CB18A289964A", "recovery.img": "1C14B5316BFC0542B4B3B3C6C75208FF6DA99E7302EF7C397AAA77E33CC6292C"} |
| `ext4_check_clean` | `PASS` | "/mnt/c/Users/bryce/OneDrive/Documents/Github/Y2_RockBox/12_build_outputs/y2-rockbox-system-prototype-v50-resident-stock-home/system.raw.img: 1789/52528 files (0.1% non-contiguous), 134206/209920 blocks" |
| `fixed_ext4_build_timestamp` | `PASS` | "ctime/atime/mtime/crtime use the fixed 2026-07-16 11:00:00 UTC epoch" |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the package manifest" |
| `manifest_encodes_correction_and_safety` | `PASS` | {"correction": "On the stock route, Y2FirmwareHomeActivity starts the exact stock splash but remains resident behind it instead of finishing and becoming eligible for repeated HOME resolution.", "flash_safety": "Use only the proven manual SP Flash Tool Download Only full-ZIP workflow. Never use the Innioasis automatic updater/CLI or Format All.", "physical_boundary": "Restore and completely re-prove official stock first. With the SD installed, run only the normal no-button stock UI/power/USB gate, stop at the first failure, and do not test Rockbox or another boot-button route."} |
