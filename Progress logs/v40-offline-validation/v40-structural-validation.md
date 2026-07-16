# Y2 V40 Structural Validation

Overall: `PASS`

ZIP SHA-256: `B232D654E0A6AF28671F3926426678B05BD43C91623BC0A2E8DB36D377B9729B`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_members` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_boot_recovery_system_changed` | `PASS` | ["boot.img", "recovery.img", "system.img"] |
| `all_other_firmware_exact_v39` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "secro.img", "userdata.img"] |
| `mtk_labels_preserved` | `PASS` | {"boot": "ROOTFS", "recovery": "RECOVERY"} |
| `kernels_preserved` | `PASS` | {"boot": "B026B2859E9BF977ECA0B5F8506F67024143FBADB18E9C28C23F5E7B6A51118D", "recovery": "B026B2859E9BF977ECA0B5F8506F67024143FBADB18E9C28C23F5E7B6A51118D"} |
| `outer_headers_preserved` | `PASS` | "addresses, outer names, command lines, and page sizes match V39" |
| `boot_cpio_scope` | `PASS` | ["factory_init.rc", "sbin/y2v40routeguard.sh"] |
| `recovery_cpio_scope` | `PASS` | ["init.rc", "sbin/y2v40routeguard.sh"] |
| `normal_stock_init_byte_exact_v39` | `PASS` | "817AB90D7A598BA6EAB013109A33A6BC1258C36E151EF3ACFF1E0C44E55D6F6F" |
| `existing_route_and_usb_helpers_preserved` | `PASS` | "V36 fixed-route and V39 USB helpers are byte-identical" |
| `fixed_routes_preserved` | `PASS` | "stock/settings/rockbox route properties remain present" |
| `route_guard_before_dispatch` | `PASS` | "root guard is requested before alternate-route activity dispatch" |
| `route_guard_absent_from_normal_stock_init` | `PASS` | "no-key stock init has no route-guard service or trigger" |
| `route_guard_service_scope` | `PASS` | {"length": 15, "service": "y2v40routeguard"} |
| `route_guard_payload_identical` | `PASS` | "DA1561BE048C2B72202B93B9E08815A11E3966DE5DE3252631BD8DF9654DCF04" |
| `route_guard_mode` | `PASS` | {"gid": 0, "mode": "0o100750", "uid": 0} |
| `route_guard_refuses_stock_and_unknown_routes` | `PASS` | "guard runs only while the fixed route remains rockbox or settings" |
| `route_guard_targets_only_innioasis_package` | `PASS` | "force-stop target is only com.innioasis.y2; packages are not disabled" |
| `route_guard_reasserts_on_stock_restart` | `PASS` | "initial cleanup plus one-second stock-process monitoring" |
| `v39_usb_guard_still_rockbox_only` | `PASS` | "USB storage prompt guard remains exclusive to Rockbox recovery init" |
| `all_target_service_names_within_android44_limit` | `PASS` | {"limit": 16, "maximum_seen": 15} |
| `images_fit_partitions` | `PASS` | {"boot": 5797888, "partition": 16777216, "recovery": 5789696} |
| `system_matches_verified_v40_build` | `PASS` | "B8219CEC02AF0B22C7ECE981E3205D75203E64B897230F98BC812ED579C5E89B" |
| `system_sparse_no_fill_chunks` | `PASS` | {"block_size": 4096, "chunk_counts": {"0xcac1": 137, "0xcac3": 63}, "total_chunks": 200} |
| `injected_apk_dump_exact` | `PASS` | "7A9C0B5283A2204FE2532CF7D3CAE1C1B750189A25ED62A519A87D8C792AD096" |
| `native_libraries_exact_v39` | `PASS` | {"library_count": 42} |
| `apk_high_priority_home_shield_preserved` | `PASS` | {"home_category_count": 1, "priority_1000": true} |
| `apk_v40_foreground_reassert_dex` | `PASS` | "V40 marker, existing-task foreground request, storage reassert, and HOME shield are in classes.dex" |
| `apk_faulty_already_active_skip_removed` | `PASS` | "the V39 paused-task early return is absent from classes.dex" |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the V40 manifest" |
