# Y2 V41 Structural Validation

Overall: `PASS`

ZIP SHA-256: `83D5DB334C569290DA2FF2EEEE13149E6094402352976A1E2FFDC2011B3790E2`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_members` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_system_changed_from_v40` | `PASS` | ["system.img"] |
| `all_other_firmware_exact_v40` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "recovery.img", "secro.img", "userdata.img"] |
| `boot_recovery_fit_partitions` | `PASS` | {"boot": 5797888, "partition": 16777216, "recovery": 5789696} |
| `system_matches_verified_v41_build` | `PASS` | "D6D53403A928964375A48A75C3C3E27295A982A4313C1005641FCA400DAD26C0" |
| `system_sparse_no_fill_chunks` | `PASS` | {"block_size": 4096, "chunk_counts": {"0xcac1": 137, "0xcac3": 63}, "total_chunks": 200} |
| `injected_apk_dump_exact` | `PASS` | "4B928E272A9EFE80BB9D58E309F84CFD34439A23687A7C168B1A9DA003117DA3" |
| `native_libraries_exact_v40` | `PASS` | {"library_count": 42} |
| `apk_route_shield_preserved` | `PASS` | {"home_category_count": 1, "priority_1000": true} |
| `apk_v41_stability_markers` | `PASS` | ["y2_rockbox_v41_usb_stability_marker.txt", "RelaunchGuard:block reason=rapid-process-loss", "DatabaseGuard: action=delete-empty-temp", "org.rockbox.y2.CANCEL_USB_RETURN", "scheduled stable USB return", "activity-storage-gate", "native-main-alive-20s"] |
| `apk_v40_marker_replaced` | `PASS` | "V41 uses a distinct evidence marker" |
| `user_config_ownership_contract` | `PASS` | "only outdated Y2-generated config/shortcut files are rewritten" |
| `default_tagcache_autoupdate_disabled` | `PASS` | "new or upgraded Y2 defaults do not start a background scan" |
| `empty_database_temp_only_contract` | `PASS` | "payload-bearing tagcache temp files are preserved; header-only files are removed" |
| `stable_storage_return_contract` | `PASS` | "hold broadcasts cancel return; mounted/scanner events use a five-second quiet gate" |
| `rapid_relaunch_circuit_breaker_contract` | `PASS` | "two rapid unhealthy process replacements hold the same-boot black shield" |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the V41 manifest" |
