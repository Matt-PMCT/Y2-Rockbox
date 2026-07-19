# Y2 V66 Structural Validation

Overall: PASS

Checks: 20/20

- PASS `zip_crc_clean`
- PASS `zip_members_unique_and_exact`
- PASS `published_zip_hash_exact`
- PASS `v65_base_zip_exact`
- PASS `firmware_delta_recovery_only`
- PASS `recovery_cpio_delta_three_diagnostic_scripts_only`
- PASS `recovery_kernel_static_header_label_exact_v65`
- PASS `recovery_init_environment_usb_launcher_exact_v65`
- PASS `embedded_scripts_exact_generated_sources`
- PASS `v66_identity_and_debug_roots_exact`
- PASS `route_guard_has_exact_service_scoped_quiescence`
- PASS `quiescence_is_bounded_and_real_boot_gated`
- PASS `no_package_process_platform_or_persistent_mutation`
- PASS `v65_lk_boot_system_userdata_exact`
- PASS `packaged_and_output_system_exact_v65`
- PASS `v65_android_unplug_logic_preserved`
- PASS `all_exact_embedded_shell_scripts_parse`
- PASS `all_images_fit_partitions_and_sparse_has_no_fill_chunks`
- PASS `generic_firmware_shape_official_reference_and_flash_config_pass`
- PASS `packaged_manifest_reports_exact_scope_safety_and_gate`
