# Y2 V38 Structural Validation

Overall: `PASS`

ZIP SHA-256: `0AB502D65CAAC1C355F9DFE7F6A92362CE5CEA5DDA2BAFC07EF4D3B3A08B2AE4`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_members` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_boot_and_recovery_changed` | `PASS` | ["boot.img", "recovery.img"] |
| `all_other_firmware_exact_v37` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "secro.img", "system.img", "userdata.img"] |
| `mtk_labels_preserved` | `PASS` | {"boot": "ROOTFS", "recovery": "RECOVERY"} |
| `kernels_preserved` | `PASS` | {"boot": "B026B2859E9BF977ECA0B5F8506F67024143FBADB18E9C28C23F5E7B6A51118D", "recovery": "B026B2859E9BF977ECA0B5F8506F67024143FBADB18E9C28C23F5E7B6A51118D"} |
| `outer_headers_preserved` | `PASS` | "addresses, names, command lines, and page sizes match V37" |
| `boot_cpio_scope` | `PASS` | ["factory_init.rc"] |
| `recovery_cpio_scope` | `PASS` | ["init.rc"] |
| `normal_stock_init_unchanged` | `PASS` | "67AAF6520CEED03F9B5A853FCFE3C80853E2D5D27A00E69C44037BF62A341C64" |
| `route_script_unchanged` | `PASS` | "DBE0A9A6571F355A395629E02B29605E9968228A2A144F068A241EC736F475C7" |
| `short_settings_service_exact` | `PASS` | {"length": 13, "name": "y2v38setroute"} |
| `short_rockbox_service_exact` | `PASS` | {"length": 12, "name": "y2v38rbroute"} |
| `all_target_service_names_within_android44_limit` | `PASS` | {"limit": 16, "maximum_seen": 15, "v38_names": ["y2v38setroute", "y2v38rbroute"]} |
| `rockbox_route_semantics_preserved` | `PASS` | "recovery init starts the fixed Rockbox route" |
| `settings_route_semantics_preserved` | `PASS` | "factory init starts the fixed Settings route" |
| `images_fit_partitions` | `PASS` | {"boot": 5795840, "partition": 16777216, "recovery": 5787648} |
| `manifest_hashes_match` | `PASS` | "all firmware hashes match the V38 manifest" |
