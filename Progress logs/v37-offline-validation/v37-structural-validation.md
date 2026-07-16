# Y2 V37 Structural Validation

Overall: `PASS`

ZIP SHA-256: `AC1E4A8DEC0A26AC156BD9CB86138A4BD62AA7AE66A26FEA6D5F494CAE321530`

Recovery SHA-256: `3DBF287605FA5659AE92DD45EE6C8FABA5811E314F364ECBB3556ADCE56D7CEA`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_members` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all ZIP members exactly match the output directory" |
| `only_recovery_changed_from_v36` | `PASS` | ["recovery.img"] |
| `all_other_firmware_exact_v36` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img", "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "secro.img", "system.img", "userdata.img"] |
| `v36_fault_reproduced` | `PASS` | "ROOTFS" |
| `v37_mtk_label_matches_stock_recovery` | `PASS` | {"stock": "RECOVERY", "v37": "RECOVERY"} |
| `v37_outer_name_matches_stock_recovery` | `PASS` | {"stock": "00000000000000000000000000000000", "v37": "00000000000000000000000000000000"} |
| `v36_payload_preserved_exactly` | `PASS` | "0FFE3C112E1118526DB854717EFBBEF9CDB5B07A223EF89921418553C01F9417" |
| `v36_cpio_preserved_exactly` | `PASS` | "8C41B4E76DA0FC10376E5DFF9223DDE4E82DF1A9885C05D1FEAAE0DB706AC34D" |
| `kernel_preserved` | `PASS` | "B026B2859E9BF977ECA0B5F8506F67024143FBADB18E9C28C23F5E7B6A51118D" |
| `boot_addresses_preserved` | `PASS` | {"kernel_addr": 268468224, "page_size": 2048, "ramdisk_addr": 285212672, "second_addr": 284164096, "tags_addr": 268435712} |
| `recovery_size_unchanged` | `PASS` | {"v36": 5787648, "v37": 5787648} |
| `recovery_fits_partition` | `PASS` | {"image": 5787648, "partition": 16777216} |
| `binary_diff_confined_to_container_identity` | `PASS` | {"diff_count": 37, "first": "0x30", "last": "0x4b780f", "unexpected": []} |
| `rockbox_route_still_present` | `PASS` | "fixed Rockbox route strings remain in the unchanged V36 cpio" |
| `v37_manifest_matches_image` | `PASS` | "3DBF287605FA5659AE92DD45EE6C8FABA5811E314F364ECBB3556ADCE56D7CEA" |
