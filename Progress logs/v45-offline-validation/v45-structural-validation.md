# Y2 V45 Structural Validation

Overall: `PASS`

ZIP SHA-256: `F4E5D532DC08AA72296472681BEA4294DDC0CC3A4B720906564186ED3D61778B`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_members` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_boot_and_recovery_changed_from_v42` | `PASS` | ["boot.img", "recovery.img"] |
| `only_system_changed_from_v44` | `PASS` | ["system.img"] |
| `system_is_exact_v42` | `PASS` | "D3D406C4839F48680C792E31B114384BF1CAE6BFA28B91DC3763A6FA761C4D4F" |
| `boot_and_recovery_are_exact_v44` | `PASS` | {"boot.img": "9E5FEE21C454BE01324D08AD97B16BA6848014AC55BFB06EEAD20ED0BB687FB4", "recovery.img": "E9FE80114357A1A01A554A153D4D0E2E5428DB68361C7A459C3C33FF893D7365"} |
| `all_other_firmware_identical_across_v42_v44_v45` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "secro.img", "userdata.img"] |
| `v42_system_sparse_no_fill_chunks` | `PASS` | {"block_size": 4096, "chunk_counts": {"0xcac1": 137, "0xcac3": 63}, "total_chunks": 200} |
| `boot.img_only_guard_changed_from_v42` | `PASS` | ["sbin/y2v40routeguard.sh"] |
| `boot.img_exact_v44_nonstopping_guard` | `PASS` | "AC021B04E680AFE3B9AFEF32D0BD58DAF07FF39B5B757BB9EDB38384078C354B" |
| `boot.img_kernel_label_and_route_hook_preserved` | `PASS` | {"changed_entries_from_v42": ["sbin/y2v40routeguard.sh"], "kernel_unchanged": true, "label": "ROOTFS"} |
| `recovery.img_only_guard_changed_from_v42` | `PASS` | ["sbin/y2v40routeguard.sh"] |
| `recovery.img_exact_v44_nonstopping_guard` | `PASS` | "AC021B04E680AFE3B9AFEF32D0BD58DAF07FF39B5B757BB9EDB38384078C354B" |
| `recovery.img_kernel_label_and_route_hook_preserved` | `PASS` | {"changed_entries_from_v42": ["sbin/y2v40routeguard.sh"], "kernel_unchanged": true, "label": "RECOVERY"} |
| `normal_stock_init_never_starts_guard` | `PASS` | "normal no-key init selects stock and contains no alternate-route guard hook" |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the V45 manifest" |
| `manifest_encodes_physical_boundary` | `PASS` | "Restore and re-prove official stock first. Gate A is no-key stock sleep/wake, idle timeout, and USB. Do not run Rockbox unless Gate A passes." |
