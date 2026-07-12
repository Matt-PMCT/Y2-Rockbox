# Y2 Key / Storage Probe

This is a minimal Android 4.4-compatible diagnostic APK for the Innioasis Y2.

It is intentionally boring:

- one Activity
- logs key events shown on screen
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
