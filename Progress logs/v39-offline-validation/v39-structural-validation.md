# Y2 V39 Structural Validation

Overall: `PASS`

ZIP SHA-256: `2794F5553C321AB42714117360725A14DA3E8202953261A0D9C92126F086FDCF`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_members` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_boot_recovery_system_changed` | `PASS` | ["boot.img", "recovery.img", "system.img"] |
| `all_other_firmware_exact_v38` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "secro.img", "userdata.img"] |
| `mtk_labels_preserved` | `PASS` | {"boot": "ROOTFS", "recovery": "RECOVERY"} |
| `kernels_preserved` | `PASS` | {"boot": "B026B2859E9BF977ECA0B5F8506F67024143FBADB18E9C28C23F5E7B6A51118D", "recovery": "B026B2859E9BF977ECA0B5F8506F67024143FBADB18E9C28C23F5E7B6A51118D"} |
| `outer_headers_preserved` | `PASS` | "addresses, outer names, command lines, and page sizes match V38" |
| `boot_cpio_scope` | `PASS` | ["factory_init.rc", "init.rc"] |
| `recovery_cpio_scope` | `PASS` | ["init.rc", "sbin/y2v39usbguard.sh"] |
| `v38_route_script_preserved` | `PASS` | "DBE0A9A6571F355A395629E02B29605E9968228A2A144F068A241EC736F475C7" |
| `early_route_isolation` | `PASS` | "stock/settings/rockbox appear only in their selected init files" |
| `early_init_trigger_exact` | `PASS` | "each selected init publishes its route during early-init" |
| `v38_route_services_preserved` | `PASS` | "V38 fixed handoff services remain present" |
| `usb_guard_mode` | `PASS` | {"gid": 0, "mode": "0o100750", "uid": 0} |
| `usb_guard_semantics` | `PASS` | "guard opens the SystemUI storage activity only while the fixed route is rockbox" |
| `usb_guard_init_service` | `PASS` | {"length": 13, "name": "y2v39usbguard"} |
| `all_target_service_names_within_android44_limit` | `PASS` | {"limit": 16, "maximum_seen": 15} |
| `usb_guard_absent_from_stock_and_settings` | `PASS` | "USB root helper exists only in the recovery/Rockbox ramdisk" |
| `images_fit_partitions` | `PASS` | {"boot": 5795840, "partition": 16777216, "recovery": 5787648} |
| `system_matches_verified_v39_build` | `PASS` | "61848CC0DD38A9D7A4E72891AFBCBF37992C1D954F04FC9029CFB941C907470A" |
| `system_sparse_no_fill_chunks` | `PASS` | {"block_size": 4096, "chunk_counts": {"0xcac1": 137, "0xcac3": 63}, "total_chunks": 200} |
| `injected_apk_dump_exact` | `PASS` | "D5B596AB522F35D49CB85E9867FB627047C29B9CF487C71C6B78EC0B855833B3" |
| `native_libraries_exact_v36` | `PASS` | {"library_count": 42} |
| `apk_high_priority_home_shield` | `PASS` | {"home_category_count": 1, "priority_1000": true} |
| `old_android_key_selector_not_home` | `PASS` | "the only HOME filter belongs to Y2FirmwareHomeActivity" |
| `apk_route_shield_dex` | `PASS` | "V39 HOME, fixed-property guard, USB return, and marker strings are in classes.dex" |
| `apk_no_app_level_stock_disable_on_firmware_route` | `PASS` | "firmware receiver uses HOME shielding rather than rejected app-level pm disable" |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the V39 manifest" |
