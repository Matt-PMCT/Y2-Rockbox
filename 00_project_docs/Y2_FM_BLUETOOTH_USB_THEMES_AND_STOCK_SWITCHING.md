# Y2 FM, Bluetooth, USB Themes, And Stock Switching

Date: 2026-07-14

## Summary

The Y2 stock firmware contains real FM and Bluetooth firmware/software payloads, even though the visible stock Y2 menu does not expose FM radio and the current Rockbox Bluetooth settings path is not useful yet.

Recommended direction:

- Treat FM radio as likely present, but hidden/untested. Do not add it to the public Rockbox main menu until a physical probe proves the FM stack opens and can tune.
- Treat Bluetooth as a release blocker. Rockbox should launch the Android Bluetooth settings screen directly, and the Y2 package must preserve the stock Bluetooth apps, libs, permissions, and firmware.
- Keep user-changeable Rockbox themes under `/storage/sdcard0/.rockbox`, because this is the internal storage exposed to a PC by the stock Y2 USB storage mode.
- Add a Rockbox-visible "Switch to Stock" route. The current default-boot code can boot stock, but after Rockbox is the remembered default there is no obvious user-facing way back from inside Rockbox.

## FM Radio Evidence

The firmware inventory strongly suggests FM support is present:

- `app/FMRadio.apk`
- `app/FMRadio.odex`
- `etc/fmr/mt6627_fm_cust.cfg`
- `etc/firmware/mt6627/mt6627_fm_v1_coeff.bin`
- `etc/firmware/mt6627/mt6627_fm_v1_patch.bin`
- `lib/libfmcust.so`
- `lib/libfmjni.so`
- `lib/libfmmt6620.so`
- `lib/libfmmt6627.so`
- `lib/libfmmt6628.so`
- `lib/libfmmt6630.so`
- `build.prop`: `fmradio.driver.enable=1`

Stock launcher decompile evidence also references FM classes:

- `com.innioasis.y1.fm.FMMainActivity`
- `com.innioasis.y1.fm.FmRadioService`
- Key handling paths include next/previous FM frequency behavior.

Interpretation: this is more than a stray string. The stock image includes the MTK FM app, MT6627 FM firmware/config, and native libraries. It is reasonable to assume the combo chip path can support FM, but the Y2 visible launcher probably hides or omits the entry.

Do not claim public FM support yet. FM still needs a physical test because FM chips often depend on headphone/antenna state, audio routing, region config, and device nodes.

## FM Radio Plan

Lowest-risk validation:

1. Add a diagnostic Android-side launcher or temporary Rockbox shortcut that starts the stock FM activity/package if present.
2. Log whether `com.mediatek.FMRadio` or the firmware's actual FM package/activity resolves.
3. If the app opens, test tune/seek, volume, output path, headphone requirement, and whether it can coexist with Rockbox audio.
4. If stock FM works, decide whether public builds should expose:
   - a shortcut to the stock FM app, or
   - a Rockbox FM menu backed by Android/MTK FM calls.

Pragmatic first version: expose "FM Radio" as an Android app shortcut only after the stock FM app works. A native Rockbox FM driver for Android-hosted Y2 is a separate project and should not block Bluetooth/storage/theme work.

## Bluetooth Evidence

The firmware inventory strongly supports Bluetooth hardware/software presence:

- `app/Bluetooth.apk`
- `app/Bluetooth.odex`
- `app/MtkBt.apk`
- `app/MtkBt.odex`
- `bin/mtkbt`
- `bin/btconfig`
- `bin/btlogmask`
- `etc/bluetooth/*`
- `lib/hw/bluetooth.default.so`
- `vendor/lib/hw/bluetooth.blueangel.so`
- `vendor/lib/hw/audio.a2dp.blueangel.so`
- `lib/libbluetooth_jni.so`
- `lib/libbluetooth_mtk.so`
- `lib/libbluetoothdrv.so`
- `lib/libbt-hci.so`
- `usr/keylayout/AVRCP.kl`
- `etc/permissions/android.hardware.bluetooth.xml`
- `etc/permissions/android.hardware.bluetooth_le.xml`
- `build.prop`: `ro.btstack=blueangel`
- `custom.conf`: `bluetooth.HostName = Y2`

The extracted Settings manifest contains:

- `android.settings.BLUETOOTH_SETTINGS`
- `Settings$BluetoothSettingsActivity`
- exported alias `com.android.settings.bluetooth.BluetoothSettings`
- `com.android.settings.bluetooth.DevicePickerActivity`

Interpretation: Bluetooth should be treated as real and important. The current issue is likely reachability from Rockbox/UI integration, not missing hardware.

## Bluetooth Fix Direction

Rockbox's built-in Bluetooth settings are not the right first fix for Android-hosted Y2. The Y2 should delegate pairing/device management to Android's stock Bluetooth settings.

Implementation direction:

1. Add an Android-side helper in the Rockbox app that can launch:
   - `android.settings.BLUETOOTH_SETTINGS`, falling back to
   - component `com.android.settings/.Settings$BluetoothSettingsActivity`, falling back to
   - alias `com.android.settings.bluetooth.BluetoothSettings`.
2. Add a user-visible Rockbox shortcut/menu item named `Bluetooth`.
3. When selected, pause or background Rockbox cleanly, launch Android Bluetooth settings, then restore Rockbox when the user backs out.
4. Add marker logging for:
   - intent resolution,
   - settings launch success/failure,
   - adapter state,
   - paired devices count if accessible through public Android APIs.
5. Preserve all stock Bluetooth apps/libs/configs in package validation. The public packager should fail if Bluetooth files are missing from the official firmware input.

Acceptance test:

- Open Bluetooth from Rockbox.
- Turn Bluetooth on/off.
- Pair with a speaker/headphones.
- Audio routes to A2DP.
- AVRCP play/pause/next/previous from the Bluetooth device behaves acceptably or is explicitly documented.
- Disconnect/reconnect survives reboot and Rockbox default boot.

## Theme Access Over USB

Current Rockbox code writes the live Rockbox directory here:

```text
/storage/sdcard0/.rockbox
```

V18 markers confirmed:

```text
/storage/sdcard0/.rockbox/config.cfg
/storage/sdcard0/.rockbox/shortcuts.txt
```

The stock Y2 USB storage mode exposes internal storage and microSD to the PC. Therefore users should be able to add themes by copying normal Rockbox theme files into:

```text
.rockbox/themes/
.rockbox/wps/
.rockbox/backdrops/
.rockbox/fonts/
.rockbox/icons/
```

Recommended public behavior:

- Ship default Rockbox themes in the initial `.rockbox` payload.
- Keep `/storage/sdcard0/.rockbox` user-writable.
- Do not overwrite user-added files on normal boot.
- Only refresh bundled files when the Rockbox resource version changes.
- Keep Rockbox's normal `Settings -> Theme Settings -> Browse Themes` path working.

The current V19 resource-cache work is aligned with this. It should be extended with a clear "do not delete user themes" rule.

## USB Storage Mode Interaction

When USB storage is active, Android may unmount or partially remove Rockbox's view of internal/microSD storage. The current app already listens for storage mounted/scanner/UMS disconnect events and relaunches/reasserts Rockbox when Rockbox was selected for the session.

Expected user workflow:

1. In stock or Rockbox, start the Y2 USB storage mode.
2. On PC, copy music and themes into the exposed storage.
3. Eject safely.
4. Disconnect or stop USB storage on the Y2.
5. Rockbox sees storage remount and returns to foreground.
6. User opens `Settings -> Theme Settings -> Browse Themes` and selects the new theme.

## Switching Back To Stock

Current state:

- Boot chooser supports `Rockbox`, `Stock`, and `Boot Settings`.
- Boot Settings supports `Boot Rockbox by default` and `Boot Stock by default`.
- V18/V19 suppress the chooser after Rockbox is selected/defaulted.

Problem:

Once Rockbox is default and the chooser is suppressed, users need an obvious way to switch back to stock without reflashing.

Recommended fix:

1. Add an Android activity/action in the Rockbox package:
   - "Switch to Stock"
   - sets `Y2BootState` default/selected firmware to `stock`
   - stops Rockbox service/activity
   - returns to the stock launcher
2. Expose it from Rockbox as a shortcut/menu item.
3. Add a second action:
   - "Boot Settings"
   - opens the existing `Y2BootSettingsActivity`
4. Keep a physical fallback for development builds:
   - show boot chooser when a specific hardware key is held during Android-level boot, if reliable.

Expected public behavior:

- If the user chooses `Boot Stock by default`, the next reboot stays in stock.
- From stock, a visible Rockbox entry or boot chooser route should still allow returning to Rockbox.
- If no stock-side entry exists yet, public docs must tell users how to reset the default before leaving Rockbox.

## Priority

For public readiness:

1. Bluetooth launch/settings flow.
2. Switch-to-stock escape hatch.
3. Theme access documentation and no-overwrite resource extraction.
4. FM physical validation.
5. Optional FM Rockbox shortcut if the stock FM app works.
