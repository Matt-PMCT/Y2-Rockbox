# Y2 Rockbox System Prototype V25 USB Boot-Key Validation

Date: 2026-07-14

This is an offline validation report. No device write command was run.

## Commands

```text
wsl bash -lc "cd '/mnt/c/Users/bryce/OneDrive/Documents/Github/Y2 RockBox' && bash 00_tools/build_rockbox_y2_v25_usb_bootkey_wsl.sh"
wsl bash -lc "cd '/mnt/c/Users/bryce/OneDrive/Documents/Github/Y2 RockBox' && bash 00_tools/build_y2_rockbox_v25_usb_bootkey.sh"
python 00_tools\y2_firmware_validator.py 12_build_outputs\y2-rockbox-system-prototype-rom-v25-usb-bootkey.zip --out-md 12_build_outputs\y2-rockbox-system-prototype-v25-usb-bootkey-validation.md --out-json 12_build_outputs\y2-rockbox-system-prototype-v25-usb-bootkey-validation.json
wsl bash -lc "cd '/mnt/c/Users/bryce/OneDrive/Documents/Github/Y2 RockBox' && python3 00_tools/y2_sparse_compat.py 12_build_outputs/y2-rockbox-system-prototype-v25-usb-bootkey-fullraw/system.img"
```

## Results

- Rockbox APK build: passed.
- Firmware repack: passed.
- Y2 package shape: valid.
- Sparse image check: passed.
- Fill chunks: none.

## Artifacts

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v25-usb-bootkey.zip
12_build_outputs/rockbox-android-y2-v25/rockbox-y2-v25-usb-bootkey.apk
12_build_outputs/rockbox-android-y2-v25/rockbox-y2-v25-usb-bootkey-full.zip
12_build_outputs/y2-rockbox-system-prototype-v25-usb-bootkey-validation.md
12_build_outputs/y2-rockbox-system-prototype-v25-usb-bootkey-validation.json
```

## Sparse Image Summary

```text
system.img size: 519010684
raw size: 859832320
chunk count: 200
raw chunks: 137
dont-care chunks: 63
fill chunks: 0
sha256: 533daac3f759e18c24f1a60ad91d399ff87b40d9b624eee2cf4362bddcb1b659
```

## Notes

The package validator was run without an official-root comparison argument, so its generated report validates package shape and write-plan metadata rather than producing a stock diff. The v25 repack intentionally changes the firmware payload by replacing `/system/app/Rockbox.apk` and the extracted `/system/lib` Rockbox libraries inside `system.img`.
