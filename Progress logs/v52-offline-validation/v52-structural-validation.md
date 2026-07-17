# Y2 V52 Structural Validation

Overall: PASS

Checks: 34

ZIP SHA-256: FB678C063B942F8F6EAC3A3F92D30A2A715E42E8B0DA87D87709BC17F18A1716

| Check | Result | Detail |
| --- | --- | --- |
| zip_integrity | PASS | {"bad_member": null} |
| zip_has_no_duplicate_members | PASS | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "recovery.img", "secro.img", "system.img", "userdata.img", "y2-v52-observable-routes.json", "y2-v52-observable-routes.md"] |
| zip_members_exact | PASS | {"extra": [], "missing": []} |
| zip_members_match_output | PASS | "all ZIP members exactly match the output directory" |
| expected_official_delta_only | PASS | ["lk.bin", "boot.img", "recovery.img", "system.img"] |
| all_nonroute_nonsystem_files_exact_official | PASS | ["MT6582_Android_scatter.txt", "preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2", "secro.img", "logo.bin", "cache.img", "userdata.img"] |
| verified_route_source_hashes | PASS | {"boot.img": "9E5FEE21C454BE01324D08AD97B16BA6848014AC55BFB06EEAD20ED0BB687FB4", "lk.bin": "C17FCD4F010F856CE6D0CA11F0D6E886DBAC1A996659C22E51F7B295E0C55E45", "recovery.img": "E9FE80114357A1A01A554A153D4D0E2E5428DB68361C7A459C3C33FF893D7365"} |
| lk_is_exact_v42_v44_route_lk | PASS | "C17FCD4F010F856CE6D0CA11F0D6E886DBAC1A996659C22E51F7B295E0C55E45" |
| v52_system_and_apk_hashes_verified | PASS | {"apk": "7B0AA2216F500BA5ED2558E786E5B2BF838A1442FC6C822029939223D8D56ADF", "system": "33839DFA1CB97AFD70A9E1C4EB9CF166F4B4FE239073F02A6B64380A7ADE3D79"} |
| injected_apk_dump_exact | PASS | "7B0AA2216F500BA5ED2558E786E5B2BF838A1442FC6C822029939223D8D56ADF" |
| all_42_native_libraries_exact_v42 | PASS | {"changed_count": 0, "library_count": 42} |
| apk_changes_only_dex_and_signatures_from_v51 | PASS | ["META-INF/ANDROIDD.RSA", "META-INF/ANDROIDD.SF", "META-INF/MANIFEST.MF", "classes.dex"] |
| compiled_class_delta_exact | PASS | {"changed_classes": ["org/rockbox/Y2FirmwareRouteReceiver.smali", "org/rockbox/Y2Marker.smali"], "v51_class_count": 148, "v52_class_count": 148} |
| compiled_home_activity_exact_v51 | PASS | "Y2FirmwareHomeActivity compiled code is unchanged from V51" |
| compiled_v52_diagnostic_identity | PASS | "V52 marker names and accurate no-HOME route message are compiled" |
| firmware_home_registration_still_absent | PASS | {"home_category_count": 0} |
| boot.img_cpio_delta_exact | PASS | {"changed_entries": ["sbin/y2v36route.sh", "sbin/y2v40routeguard.sh"], "kernel_unchanged": true, "label": "ROOTFS"} |
| boot.img_y2v36route.sh_exact | PASS | "8C84DD07A829539C7E8482E52BF9C01869C8EF329FA812470D0CF44E164E6EE2" |
| boot.img_y2v40routeguard.sh_exact | PASS | "CB7CF70AF7770A28A08A5FDF99612D5F91FB987A0152E94E1A47129612058E7D" |
| recovery.img_cpio_delta_exact | PASS | {"changed_entries": ["sbin/y2v36route.sh", "sbin/y2v39usbguard.sh", "sbin/y2v40routeguard.sh"], "kernel_unchanged": true, "label": "RECOVERY"} |
| recovery.img_y2v36route.sh_exact | PASS | "8C84DD07A829539C7E8482E52BF9C01869C8EF329FA812470D0CF44E164E6EE2" |
| recovery.img_y2v40routeguard.sh_exact | PASS | "CB7CF70AF7770A28A08A5FDF99612D5F91FB987A0152E94E1A47129612058E7D" |
| recovery_usb_guard_script_exact | PASS | "F34C7A0344911CEB583B1432DC1F625A579D812B3F466634A3A88C449DA221C5" |
| diagnostic_contract_complete | PASS | "bounded continuous logs, timed state snapshots, and both storage targets" |
| route_guard_is_process_only | PASS | "alternate routes terminate only exact running stock processes" |
| usb_guard_logs_state_changes | PASS | "Rockbox USB guard records state transitions and launch results" |
| diagnostic_scripts_posix_syntax | PASS | {"y2v52route.sh": {"returncode": 0, "stderr": ""}, "y2v52routeguard.sh": {"returncode": 0, "stderr": ""}, "y2v52usbguard.sh": {"returncode": 0, "stderr": ""}} |
| route_hooks_preserved | PASS | "stock, settings, Rockbox, guard, and USB hooks remain in their original scopes" |
| all_changed_images_fit_partitions | PASS | {"boot": {"partition": 16777216, "size": 5797888}, "lk": {"partition": 393216, "size": 242440}, "recovery": {"partition": 16777216, "size": 5789696}, "system": {"partition": 859832320, "size": 859832320}} |
| system_sparse_layout_valid_no_fill | PASS | {"block_size": 4096, "checksum": 0, "chunk_counts": {"0xcac1": 137, "0xcac3": 63}, "chunk_header_size": 12, "expanded_size": 859832320, "file_header_size": 28, "major": 1, "minor": 0, "total_blocks": 209920, "total_chunks": 200} |
| ext4_check_clean | PASS | "/mnt/c/Users/bryce/OneDrive/Documents/Github/Y2_RockBox/12_build_outputs/y2-rockbox-system-prototype-v52-observable-routes/system.raw.img: 1789/52528 files (0.1% non-contiguous), 134206/209920 blocks" |
| fixed_ext4_build_timestamp | PASS | "all four APK inode timestamps use the fixed V52 epoch" |
| manifest_hashes_match | PASS | "all firmware hashes match the package manifest" |
| manifest_encodes_scope_logging_and_safety | PASS | {"diagnostics": {"bounded": true, "captures": ["continuous logcat", "continuous kernel input events", "fifteen-second power/USB/activity/process timeline", "timed full power/display/window/activity/USB/storage/wakelock/dmesg snapshots", "route dispatch result", "process-only stock guard events", "Rockbox USB guard state changes", "shared-storage copy success/failure history"], "duration_seconds": 1200, "internal_primary": "/data/local/tmp/Y2_V52_DEBUG/<session>/", "sample_interval_seconds": 15, "shared_copy_schedule_seconds": [15, 60, 120, 180, 300, 600, 900, 1200], "shared_retries": ["/storage/sdcard0/Y2_V52_DEBUG/<session>/", "/storage/sdcard1/Y2_V52_DEBUG/<session>/"]}, "flash_safety": "Use only the proven manual SP Flash Tool Download Only full-ZIP workflow. Never use the Innioasis automatic updater/CLI or Format All.", "physical_boundary": "After a complete passing stock baseline, flash V52 by manual Download Only. Gate A rechecks no-button stock because boot diagnostics changed. Only after Gate A passes may Gate B cold-boot Volume Down into Rockbox. Do not test Rockbox USB or Boot Settings until Rockbox launch, sleep, and return-to-stock power behavior pass."} |
