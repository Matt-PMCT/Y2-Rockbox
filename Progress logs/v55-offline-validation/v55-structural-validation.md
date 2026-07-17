# Y2 V55 Structural Validation

Overall: PASS

Checks: 20/20

- PASS `zip_integrity`
- PASS `zip_has_no_duplicates`
- PASS `zip_members_exact`
- PASS `zip_matches_output`
- PASS `firmware_delta_recovery_only`
- PASS `v54_base_zip_exact`
- PASS `recovery_cpio_delta_route_script_only`
- PASS `recovery_kernel_static_header_label_exact_v54`
- PASS `recovery_init_guard_early_usb_exact_v54`
- PASS `embedded_route_script_exact_source`
- PASS `native_readiness_and_dispatch_contract`
- PASS `early_java_pm_probe_absent`
- PASS `readiness_precedes_broadcast`
- PASS `fail_safe_paths_copy_before_exit`
- PASS `route_shell_source_parses`
- PASS `boot_lk_system_exact_v54`
- PASS `all_changed_images_fit_partitions`
- PASS `inherited_system_sparse_valid_no_fill`
- PASS `generic_firmware_shape_passes`
- PASS `packaged_manifest_reports_recovery_only`
