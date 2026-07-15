# Y2 V36 Firmware Route Build and Test

Date: 2026-07-15

## Goal

V36 attaches the LK button detection proven by V34/V35 to fixed stock, Rockbox, and Boot Settings payloads. This is the first Unlaunch-style payload integration build.

```text
power on -> LK reads held volume state -> LK selects boot mode/image
         -> selected init file dispatches one fixed payload
```

Android does not inspect power-on buttons or decide which route wins.

## Artifact

```text
12_build_outputs/y2-v36-firmware-routes.zip
SHA-256 FFEE50A1EC7EE34987C890D4CFAF25CDD63C9A571C9F4BF4724FDE516D157E5D
```

Builders:

```text
00_tools/build_rockbox_y2_v36_firmware_route_wsl.sh
00_tools/build_y2_rockbox_v36_system.sh
00_tools/build_y2_v36_firmware_routes.py
00_tools/validate_y2_v36_firmware_routes.py
```

## Fixed V36 Map

| Held before power | Matrix value | LK mode | Selected route |
| --- | ---: | ---: | --- |
| No volume key | `3` | normal | `boot.img` normal `init.rc` -> stock UI |
| Volume Down | `2` | `RECOVERY_BOOT=2` | `recovery.img` normal `init.rc` -> Rockbox |
| Volume Up | `1` | `FACTORY_BOOT=4` | `boot.img` `factory_init.rc` -> Boot Settings |
| Both volume keys | `0` | `FASTBOOT=99` | stock LK fastboot |

Volume bits are active low. Both keys deliberately retain fastboot as a recovery escape.

## LK Patch

The patch occupies exactly 48 bytes at `lk.bin` offsets `0x1672..0x16a1`. It is assembled in place, does not use a code cave, and does not change LK's size.

The two single-key states are converted without a lookup table:

```text
mode = (3 - matrix_state) << 1
matrix 2 -> mode 2 (recovery)
matrix 1 -> mode 4 (factory)
```

Matrix state `0` is overridden to mode `99` for fastboot. State `3` calls the original kernel power-off charging detection before returning to normal boot.

## Payload Layout

### Normal / Stock

`boot.img` is based on the proven V33 root-ADB image. Its normal `init.rc` runs the fixed `stock` route. That route resets Rockbox launch state but starts no replacement activity, leaving the Innioasis launcher in control.

### Volume Down / Rockbox

LK mode `2` loads `recovery.img`. V36 replaces the stock recovery payload with a second V33-derived Android boot image. Its `init.rc` runs the fixed `rockbox` route after `sys.boot_completed=1`.

This intentionally consumes the recovery partition as the alternate Android-hosted Rockbox boot image. Both-volume fastboot and the official full stock restore remain the recovery paths during this prototype.

### Volume Up / Boot Settings

LK mode `4` starts MTK factory mode. The stock init binary explicitly selects `/factory_init.rc` for this boot mode. V36 replaces that reduced factory-test configuration with the full normal Android `init.rc`, adds the fixed `settings` route, and copies `init.project.rc` to `factory_init.project.rc`.

This should boot the normal Android framework and then open `Y2BootSettingsActivity`. This is the most important new physical uncertainty in V36 and must be tested only after no-key and Rockbox routes.

## Android Authority Removed

The V29 APK could independently start a key-capture selector from `BOOT_COMPLETED`. That would make a V36 result ambiguous, so V36 changes the manifest:

- `Y2BootReceiver` is disabled.
- `Y2BootKeyCaptureActivity` is no longer a HOME activity.
- `Y2FirmwareRouteReceiver` accepts only the explicit `org.rockbox.y2.FIRMWARE_ROUTE` handoff.
- No Android component samples held power-on buttons.

The route receiver executes `stock`, `rockbox`, or `settings`; it does not resolve a key or a saved default.

## Diagnostics

Every Android route writes:

```text
/data/local/tmp/Y2_V36_DEBUG/<session>/
/storage/sdcard0/Y2_V36_DEBUG/<session>/
/storage/sdcard1/Y2_V36_DEBUG/<session>/
```

Mounted storage roots also receive:

```text
y2_v36_stock_boot_marker.txt
y2_v36_rockbox_boot_marker.txt
y2_v36_settings_boot_marker.txt
```

The text files record the selected route, boot mode, factory property, kernel command line, LK environment, route broadcast result, foreground activities, package state, logcat, and dmesg.

## Offline Validation

- Reproducible ZIP hash across consecutive package builds: pass.
- Generic Y2 package shape: pass.
- V36 structural checks: 32/32 pass.
- Changed files: `lk.bin`, `boot.img`, `recovery.img`, `system.img` only.
- LK 48-byte patch and exact diff range: pass.
- Boot/recovery partition size limits: pass.
- V33 kernel, root properties, and root `adbd` preserved in both route images: pass.
- Normal/factory/recovery init route isolation: pass.
- Sparse system image has no fill chunks: pass.
- Injected APK dump exactly matches built APK: pass.
- All 42 Rockbox native libraries remain byte-identical to V29: pass.
- APK manifest inspection: old boot receiver disabled, no Rockbox HOME filter, explicit firmware receiver present.

Evidence: `Progress logs/v36-offline-validation/`.

## Flash Instructions

Use SP Flash Tool:

```text
Mode: Download Only
```

Select exactly:

```text
UBOOT    -> lk.bin
BOOTIMG  -> boot.img
RECOVERY -> recovery.img
ANDROID  -> system.img
```

Do not select preloader, MBR, EBR, secro, logo, cache, or userdata. Never use `Format All` for V36.

## Physical Test Order

Do not combine these tests.

### Test 1: No Key

1. Disconnect the flashing cable and cold boot with no volume key held.
2. Confirm the stock Y2 UI appears smoothly.
3. Connect USB only after boot completes.
4. Confirm root ADB and collect `y2_v36_stock_boot_marker.txt` plus `Y2_V36_DEBUG`.
5. Stop if Rockbox or Boot Settings appears.

### Test 2: Volume Down

1. Fully power off.
2. Hold Volume Down before Power and keep it held through the first screen change.
3. Expected result: Rockbox, not the `FASTBOOT mode` text used by V35.
4. Connect USB after Rockbox is stable and collect the Rockbox marker/debug folder.
5. Stop if stock recovery, stock UI, or fastboot appears.

### Test 3: Volume Up

1. Fully power off.
2. Hold Volume Up before Power and keep it held through the first screen change.
3. Expected result: Boot Settings, not the stock red-triangle recovery used by V35.
4. Do not save mapping changes during this first route test; the current LK map is fixed.
5. Connect USB after the screen is stable and collect the Settings marker/debug folder.

### Test 4: Both Volumes

1. Fully power off.
2. Hold both volume keys before Power.
3. Expected result: on-screen `FASTBOOT mode`.
4. Use the pinhole reset or long Power hold to leave fastboot.

## Known Boundary

V36 is not the final configurable selector. Boot Settings preferences are still Android shared preferences and LK does not read them. Front MENU/Centre/Left/Right/Play inputs require an LK driver for the APT32F controller at I2C bus 0 address `0x51`.

Do not claim saved Unlaunch-style mappings until LK can read a durable boot configuration before selecting a route. V36's purpose is to prove that the fixed firmware-owned routes themselves work.
