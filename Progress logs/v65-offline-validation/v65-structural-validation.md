# Y2 V65 Structural Validation

Overall: PASS

Checks: 20/20

- PASS `zip_crc_clean`
- PASS `zip_members_unique_and_exact`
- PASS `published_zip_hash_exact`
- PASS `v64_base_zip_exact`
- PASS `firmware_delta_system_and_recovery_only`
- PASS `recovery_cpio_delta_three_diagnostic_scripts_only`
- PASS `recovery_kernel_static_header_label_exact_v64`
- PASS `recovery_init_environment_usb_launcher_exact_v64`
- PASS `embedded_scripts_exact_generated_sources`
- PASS `v65_identity_and_debug_roots_exact`
- PASS `source_has_bounded_route_and_screen_checked_unplug_reassert`
- PASS `source_has_no_stock_kill_or_persistent_package_mutation`
- PASS `apk_crc_inventory_and_change_scope`
- PASS `apk_dex_contains_v65_unplug_logic`
- PASS `all_42_apk_native_libraries_exact_v54_v64`
- PASS `apk_and_system_hashes_exact_build_inputs`
- PASS `all_exact_embedded_shell_scripts_parse`
- PASS `all_images_fit_partitions_and_sparse_has_no_fill_chunks`
- PASS `generic_firmware_shape_official_reference_and_flash_config_pass`
- PASS `packaged_manifest_reports_exact_scope_and_test_gate`
