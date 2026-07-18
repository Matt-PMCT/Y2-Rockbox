# Y2 V64 Structural Validation

Overall: PASS

Checks: 20/20

- PASS `zip_crc_clean`
- PASS `zip_members_unique_and_exact`
- PASS `zip_matches_output`
- PASS `v63_base_zip_exact`
- PASS `firmware_delta_recovery_only`
- PASS `recovery_cpio_delta_three_scripts_only`
- PASS `recovery_kernel_static_header_label_exact_v63`
- PASS `recovery_init_environment_usb_launcher_exact_v63`
- PASS `embedded_scripts_exact_generated_sources`
- PASS `v64_identity_and_debug_roots_exact`
- PASS `usb_session_latch_and_disconnect_rearm_present`
- PASS `disconnect_rearm_is_bounded_and_idle_cadence_retained`
- PASS `early_diagnostics_cover_twenty_minutes`
- PASS `v63_boot_sleep_usb_and_idle_contract_retained`
- PASS `no_stock_process_kill_package_mutation_or_boot_forgery`
- PASS `all_exact_embedded_shell_scripts_parse`
- PASS `lk_boot_system_userdata_exact_v63`
- PASS `all_images_fit_partitions`
- PASS `generic_firmware_shape_official_reference_and_flash_config_pass`
- PASS `packaged_manifest_reports_exact_delta_and_physical_gate`
