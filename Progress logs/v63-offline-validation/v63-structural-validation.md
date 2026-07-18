# Y2 V63 Structural Validation

Overall: PASS

Checks: 21/21

- PASS `zip_crc_clean`
- PASS `zip_members_unique_and_exact`
- PASS `zip_matches_output`
- PASS `v62_base_zip_exact`
- PASS `firmware_delta_recovery_only`
- PASS `recovery_cpio_delta_three_scripts_only`
- PASS `recovery_kernel_static_header_label_exact_v62`
- PASS `recovery_init_environment_usb_launcher_exact_v62`
- PASS `embedded_scripts_exact_generated_sources`
- PASS `route_and_early_scripts_identity_only`
- PASS `guard_exact_bounded_post_usb_patch`
- PASS `v63_identity_and_debug_roots_exact`
- PASS `bounded_eight_second_post_usb_window_present`
- PASS `rapid_window_has_no_unconditional_sleep`
- PASS `v62_boot_sleep_usb_and_idle_contract_retained`
- PASS `no_stock_process_kill_package_mutation_or_boot_forgery`
- PASS `all_exact_embedded_shell_scripts_parse`
- PASS `boot_lk_system_exact_v62`
- PASS `all_images_fit_partitions`
- PASS `generic_firmware_shape_official_reference_and_flash_config_pass`
- PASS `packaged_manifest_reports_exact_delta_and_usb_return_gate`
