# Y2 Key / Storage Probe

This is a minimal Android 4.4-compatible diagnostic APK for the Innioasis Y2.

It is intentionally boring:

- one Activity
- logs key events and motion events shown near the top of the screen
- writes input observations to `y2_probe_v9_input_marker.txt`
- listens for `ACTION_MEDIA_BUTTON` through a broadcast receiver
- checks visibility of `/storage/sdcard0`, `/storage/sdcard0/Music`, `/storage/sdcard1`, and `/storage/sdcard1/Music`
- no root permission
- no HOME launcher replacement
- no `/system` writes
- no `/proc` writes
- no firmware or partition access

## Build

From the repo root:

```powershell
powershell -ExecutionPolicy Bypass -File .\11_rockbox_android\y2_key_storage_probe\build.ps1
```

Output:

```text
12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk
```

The build script downloads Android command-line tools and SDK packages into ignored `00_tools/android-sdk` if they are not already present.

## Current V9 Scope

V9 is an input-capture probe created after V8 proved boot auto-launch. It keeps a compact last-input line at the top of the screen because V8 could not be scrolled by Y2 controls or touch. The storage marker file is the primary evidence source for the next physical test.
