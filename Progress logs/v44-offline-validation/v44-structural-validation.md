# Y2 V44 Structural Validation

Overall: `PASS`

ZIP SHA-256: `335EA54E0E90B14C0597924D9C01046C2BA494267ABD3672A51D9EEC8545987D`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_members` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_boot_and_recovery_changed_from_v43` | `PASS` | ["boot.img", "recovery.img"] |
| `all_other_firmware_exact_v43` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "secro.img", "system.img", "userdata.img"] |
| `v43_system_exact` | `PASS` | "8967CBD7BDA627F2B23CAE4A58E737AD277C516E8AF2DBF62E22CEDA25BC6AA7" |
| `system_sparse_no_fill_chunks` | `PASS` | {"block_size": 4096, "chunk_counts": {"0xcac1": 137, "0xcac3": 63}, "total_chunks": 200} |
| `boot_recovery_fit_partitions` | `PASS` | {"boot": 5797888, "partition": 16777216, "recovery": 5789696} |
| `boot.img_only_guard_script_changed` | `PASS` | ["sbin/y2v40routeguard.sh"] |
| `boot.img_kernel_and_route_hook_preserved` | `PASS` | {"changed_entries": ["sbin/y2v40routeguard.sh"], "kernel_unchanged": true, "label": "ROOTFS"} |
| `boot.img_nonstopping_guard_exact` | `PASS` | "AC021B04E680AFE3B9AFEF32D0BD58DAF07FF39B5B757BB9EDB38384078C354B" |
| `boot.img_no_package_state_mutation` | `PASS` | "guard contains no command that changes package stopped/enabled state" |
| `boot.img_exact_process_kill_scope` | `PASS` | "only the exact stock process name and its colon-suffixed child processes are killed" |
| `boot.img_fixed_route_guard` | `PASS` | "guard refuses stock/unknown routes and exits if the fixed route changes" |
| `recovery.img_only_guard_script_changed` | `PASS` | ["sbin/y2v40routeguard.sh"] |
| `recovery.img_kernel_and_route_hook_preserved` | `PASS` | {"changed_entries": ["sbin/y2v40routeguard.sh"], "kernel_unchanged": true, "label": "RECOVERY"} |
| `recovery.img_nonstopping_guard_exact` | `PASS` | "AC021B04E680AFE3B9AFEF32D0BD58DAF07FF39B5B757BB9EDB38384078C354B" |
| `recovery.img_no_package_state_mutation` | `PASS` | "guard contains no command that changes package stopped/enabled state" |
| `recovery.img_exact_process_kill_scope` | `PASS` | "only the exact stock process name and its colon-suffixed child processes are killed" |
| `recovery.img_fixed_route_guard` | `PASS` | "guard refuses stock/unknown routes and exits if the fixed route changes" |
| `normal_stock_init_has_no_route_guard` | `PASS` | "normal no-key init publishes stock and never starts the alternate-route guard" |
| `extracted_guard_matches_both_images` | `PASS` | "reviewable extracted guard is exact; POSIX shell syntax check passed" |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the V44 manifest" |
| `manifest_requires_clean_stock_baseline` | `PASS` | "Restore official stock and prove stock sleep/wake before V44. V44 deliberately does not attempt to repair already-persisted package state." |
