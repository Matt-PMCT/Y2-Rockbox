# Y2 V43 Structural Validation

Overall: `PASS`

ZIP SHA-256: `D24D9887397A822BDD1616DB565DA8D4F9346C46BE11DC261A59BC71F0DD131E`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_members` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_system_changed_from_v42` | `PASS` | ["system.img"] |
| `all_other_firmware_exact_v42` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "recovery.img", "secro.img", "userdata.img"] |
| `boot_recovery_fit_partitions` | `PASS` | {"boot": 5797888, "partition": 16777216, "recovery": 5789696} |
| `v40_route_guards_unchanged` | `PASS` | "normal and alternate boot images are byte-identical to V42" |
| `system_matches_verified_v43_build` | `PASS` | "8967CBD7BDA627F2B23CAE4A58E737AD277C516E8AF2DBF62E22CEDA25BC6AA7" |
| `system_sparse_no_fill_chunks` | `PASS` | {"block_size": 4096, "chunk_counts": {"0xcac1": 137, "0xcac3": 63}, "total_chunks": 200} |
| `injected_apk_dump_exact` | `PASS` | "9968266FE855059531EA31D868C96BB073DBACD9DCF53AD057482B486B8FCC06" |
| `native_libraries_exact_v42` | `PASS` | {"library_count": 42} |
| `apk_route_shield_preserved` | `PASS` | {"home_category_count": 1, "priority_1000": true} |
| `apk_v43_power_isolation_markers` | `PASS` | ["y2_rockbox_v43_stock_power_isolation_marker.txt", "RockboxActivity:clear wake window flags reason=", "RockboxActivity:finish route denied reason=", "FirmwareHome:stock isolation", "RockboxService:onStartCommand return=START_NOT_STICKY", "BootState:beginFirmwareRouteSession", "ignore mounted event without USB return"] |
| `apk_v42_marker_replaced` | `PASS` | "V43 uses a distinct evidence marker" |
| `no_window_wake_flag_acquisition` | `PASS` | "no Java activity acquires SHOW_WHEN_LOCKED, TURN_SCREEN_ON, or KEEP_SCREEN_ON" |
| `no_java_wake_lock_or_global_timeout` | `PASS` | "audit found no Java wake lock or global display-timeout mutation" |
| `rockbox_activity_clears_wake_flags` | `PASS` | "Rockbox clears all relevant window wake flags across its lifecycle" |
| `rockbox_activity_reentry_route_guard` | `PASS` | "storage waits, service start, new intent, and resume all revalidate firmware authority" |
| `rockbox_service_non_sticky` | `PASS` | "Android cannot recreate RockboxService after process loss without a new explicit start" |
| `stock_route_cleanup_order` | `PASS` | "block launch, cancel delayed work, start stock, then stop any existing Rockbox runtime" |
| `firmware_home_never_forces_wake` | `PASS` | "the high-priority HOME shield only clears display wake flags" |
| `v43_marker_contract` | `PASS` | "V43 evidence files are uniquely named" |
| `v42_boot_scoped_usb_state_preserved` | `PASS` | "V42 boot/session scoping remains intact" |
| `stock_and_settings_storage_isolation_preserved` | `PASS` | "non-Rockbox routes return before marker-file access, state mutation, or service launch" |
| `rockbox_usb_session_eligibility_preserved` | `PASS` | "only a current Rockbox session that reached native main may arm USB return" |
| `cold_mount_cannot_launch_rockbox` | `PASS` | "ordinary mounted/scanner broadcasts are ignored without a pending USB export" |
| `ums_disconnected_is_neutral` | `PASS` | "UMS_DISCONNECTED alone neither launches nor cancels a mounted return candidate" |
| `v41_theme_and_database_fixes_preserved` | `PASS` | "user config ownership and conservative tagcache-temp handling remain intact" |
| `v41_relaunch_guard_preserved` | `PASS` | "the bounded same-boot rapid-process-loss guard remains present" |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the V43 manifest" |
| `manifest_records_v42_physical_failure` | `PASS` | {"v42_initial_pass": "Stock and Rockbox cold boots, Rockbox sleep/wake, and one USB return passed", "v42_stock_power_failure": "After a Rockbox session and restart, stock power-button sleep/wake failed; a later full no-key stock boot still failed"} |
