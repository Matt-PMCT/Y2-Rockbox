# Y2 V56 Structural Validation

Overall: PASS

Checks: 30/30

- PASS `zip_integrity`
- PASS `zip_has_no_duplicates`
- PASS `zip_members_exact`
- PASS `zip_matches_output`
- PASS `firmware_delta_recovery_only`
- PASS `v55_base_zip_exact`
- PASS `recovery_cpio_delta_three_scripts_only`
- PASS `recovery_kernel_static_header_label_exact_v55`
- PASS `recovery_init_environment_usb_exact_v55`
- PASS `embedded_scripts_exact_sources`
- PASS `external_expr_absent_from_all_changed_scripts`
- PASS `builtin_counter_arithmetic_present`
- PASS `canonical_bootclasspath_exact_recovery_init_environment`
- PASS `environment_repaired_before_am_clients`
- PASS `environment_and_command_audit_contract`
- PASS `native_receiver_readiness_precedes_dispatch`
- PASS `storage_observed_not_early_dispatch_blocker`
- PASS `bounded_output_validated_dispatch_and_fallback`
- PASS `wrapper_exit_code_not_treated_as_success`
- PASS `expanded_route_diagnostic_contract`
- PASS `staged_copy_avoids_continuous_large_file_storm`
- PASS `route_capture_window_bounded`
- PASS `early_capture_window_bounded`
- PASS `guard_fail_safe_and_counter_diagnostics`
- PASS `all_changed_shell_sources_parse`
- PASS `boot_lk_system_exact_v55`
- PASS `all_images_fit_partitions`
- PASS `inherited_system_sparse_valid_no_fill`
- PASS `generic_firmware_shape_passes`
- PASS `packaged_manifest_reports_exact_delta`
