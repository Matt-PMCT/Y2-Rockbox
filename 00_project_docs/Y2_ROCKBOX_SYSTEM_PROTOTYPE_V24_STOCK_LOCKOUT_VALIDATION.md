# Y2 Rockbox System Prototype V24 Stock Lockout Validation

Date: 2026-07-14

## Result

Offline validation passed.

## Checks

- Firmware package exists:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v24-stock-lockout.zip
```

- Required package entries present:

```text
MT6582_Android_scatter.txt
system.img
boot.img
recovery.img
logo.bin
lk.bin
```

- Package does not contain raw or fill system images:

```text
has_raw=False
has_fill=False
```

- Injected APK hash matches source APK and dumped `/system/app/Rockbox.apk`:

```text
B984745214435E96768CCB76C5561307079439BE4E959938CB29FEDE0DD1F9CA
```

- Native libraries injected into `/system/lib`:

```text
42 checked
0 mismatches
```

- `e2fsck` completed cleanly:

```text
1789/52528 files
134203/209920 blocks
```

- Sparse image compatibility:

```text
has_fill_chunks: false
total_chunks: 200
system.img sha256: 5c1e2a2d8153ccfd62c8b308f6d1ec5821078cdcec3baa11bc0f6fdec6bc0f9e
```

## Physical Test Focus

After flashing V24, inspect the first visible screen and then the marker:

```text
y2_rockbox_v24_stock_lockout_marker.txt
```

Critical marker lines:

```text
Y2BootLaunchService:launched Y2BootKeyCaptureActivity mode=forced-router-no-chooser
BootKey:onCreate mode=quiet-android-level-capture timeoutMs=6000
RawInput:start label=normal-getevent
RawInput:start label=root-getevent
RawInput:detected button=...
BootKey:onKeyDown keyCode=...
SystemControl:suppressStockForRockbox begin
SystemControl:enableStockForStockRoute begin
```

If the route is wrong, the marker should now show whether Android key capture failed, raw input capture failed, or stock package suppression failed.
