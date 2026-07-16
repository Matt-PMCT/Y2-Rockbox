# Y2 V42 Structural Validation

Overall: `PASS`

ZIP SHA-256: `EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_members` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_system_changed_from_v41` | `PASS` | ["system.img"] |
| `all_other_firmware_exact_v41` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "recovery.img", "secro.img", "userdata.img"] |
| `boot_recovery_fit_partitions` | `PASS` | {"boot": 5797888, "partition": 16777216, "recovery": 5789696} |
| `system_matches_verified_v42_build` | `PASS` | "D3D406C4839F48680C792E31B114384BF1CAE6BFA28B91DC3763A6FA761C4D4F" |
| `system_sparse_no_fill_chunks` | `PASS` | {"block_size": 4096, "chunk_counts": {"0xcac1": 137, "0xcac3": 63}, "total_chunks": 200} |
| `injected_apk_dump_exact` | `PASS` | "4CA3BFA799449CB5A30D7DC652DD269A9723CE47868E74C779C2736A352B36BD" |
| `native_libraries_exact_v41` | `PASS` | {"library_count": 42} |
| `apk_route_shield_preserved` | `PASS` | {"home_category_count": 1, "priority_1000": true} |
| `apk_v42_boot_scope_markers` | `PASS` | ["y2_rockbox_v42_boot_scoped_usb_marker.txt", "BootState:beginFirmwareRouteSession", "action=clear-stale-usb-return", "rockboxUsbSessionReady", "ignore mounted event without USB return", "neutral UMS_DISCONNECTED", "native-main-begin"] |
| `apk_v41_marker_replaced` | `PASS` | "V42 uses a distinct evidence marker" |
| `firmware_boot_clears_stale_usb_state` | `PASS` | "kernel boot ID plus boot-time fallback bound state; each new route/boot clears V41 USB return before RockboxActivity" |
| `stock_and_settings_storage_isolation` | `PASS` | "non-Rockbox routes return before marker-file access, state mutation, or service launch" |
| `rockbox_session_eligibility_contract` | `PASS` | "only a current Rockbox session that reached native main may arm USB return" |
| `cold_mount_cannot_launch_rockbox` | `PASS` | "ordinary mounted/scanner broadcasts are ignored without a pending USB export" |
| `ums_disconnected_is_neutral` | `PASS` | "UMS_DISCONNECTED alone neither launches nor cancels a mounted return candidate" |
| `stock_home_does_not_force_screen_on` | `PASS` | "the route shield requests TURN_SCREEN_ON only for non-stock routes" |
| `v41_theme_and_database_fixes_preserved` | `PASS` | "V42 retains user-config ownership and conservative tagcache-temp handling" |
| `v41_relaunch_guard_preserved` | `PASS` | "the bounded same-boot rapid-process-loss guard remains present" |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the V42 manifest" |
