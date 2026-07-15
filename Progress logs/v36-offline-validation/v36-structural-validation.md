# Y2 V36 Structural Validation

Overall: `PASS`

ZIP SHA-256: `ffee50a1ec7ee34987c890d4cfaf25cdd63c9a571c9f4bf4724fde516d157e5d`

| Check | Result | Detail |
| --- | --- | --- |
| `zip_integrity` | `PASS` | {"bad_member": null} |
| `zip_members` | `PASS` | {"extra": [], "missing": []} |
| `zip_members_match_output` | `PASS` | "all extracted build files match ZIP members" |
| `unchanged_stock_files` | `PASS` | ["EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "cache.img", "logo.bin", "preloader_eastaeon82_wet_kk.bin", "secro.img", "userdata.img"] |
| `intentional_changed_files` | `PASS` | ["boot.img", "lk.bin", "recovery.img", "system.img"] |
| `lk_size_unchanged` | `PASS` | 242440 |
| `lk_diff_confined` | `PASS` | {"diff_count": 48, "first": "0x1672", "last": "0x16a1"} |
| `lk_patch_exact` | `PASS` | "41f20403c1f20103188810f0030003280bd0d0f103025200002808bf63224cf21443c8f2e3131a6038bd15f06cf938bd" |
| `boot_kernel_preserved` | `PASS` | "b026b2859e9bf977eca0b5f8506f67024143fbadb18e9c28c23f5e7b6a51118d" |
| `boot_second_preserved` | `PASS` | 0 |
| `boot_dt_preserved` | `PASS` | "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" |
| `boot_fits_partition` | `PASS` | 5795840 |
| `boot_root_properties_preserved` | `PASS` | "default.prop equals V33 root-ADB image" |
| `boot_root_adbd_preserved` | `PASS` | "4e56087778e322b5b35e0708f1a6c4604b5dc0c3d64bfdadc1ce22b9d759aa17" |
| `boot_route_script_exact` | `PASS` | "dbe0a9a6571f355a395629e02b29605e9968228a2a144f068a241ec736f475c7" |
| `recovery_kernel_preserved` | `PASS` | "b026b2859e9bf977eca0b5f8506f67024143fbadb18e9c28c23f5e7b6a51118d" |
| `recovery_second_preserved` | `PASS` | 0 |
| `recovery_dt_preserved` | `PASS` | "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" |
| `recovery_fits_partition` | `PASS` | 5787648 |
| `recovery_root_properties_preserved` | `PASS` | "default.prop equals V33 root-ADB image" |
| `recovery_root_adbd_preserved` | `PASS` | "4e56087778e322b5b35e0708f1a6c4604b5dc0c3d64bfdadc1ce22b9d759aa17" |
| `recovery_route_script_exact` | `PASS` | "dbe0a9a6571f355a395629e02b29605e9968228a2a144f068a241ec736f475c7" |
| `normal_init_stock_only` | `PASS` | "normal boot image dispatches stock" |
| `factory_init_settings_only` | `PASS` | "factory boot dispatches settings" |
| `factory_project_promoted` | `PASS` | 3774 |
| `recovery_init_rockbox_only` | `PASS` | "recovery image dispatches Rockbox" |
| `system_sparse_no_fill` | `PASS` | {"0xcac1": 137, "0xcac3": 63} |
| `system_sparse_hash` | `PASS` | "8830a5decfd9875ef8421e5046cf2df5e2a9d2f7ddc2f5c82fce4e0cad1ba5db" |
| `system_apk_exact` | `PASS` | "2a1f9bcf94759f9ace0597c6dbce94b95e1ea66b7d00c239b3b8c0615fc6dd26" |
| `native_library_inventory_stable` | `PASS` | "library_count=42\nchanged_count=0" |
| `apk_firmware_receiver_present` | `PASS` | "receiver class and route action found in classes.dex" |
| `v36_manifest_source_disables_android_selector` | `PASS` | "BOOT_COMPLETED receiver disabled and Rockbox HOME filter removed" |
