# Y2 System Repack Smoke Test

Date: 2026-07-13

## Purpose

Test whether a harmless APK can be inserted into a disposable raw ext4 copy of the Y2 `system.img` contents.

This was an offline filesystem test only. It did not create a flashable firmware package, did not touch the Y2 device, and did not modify the official stock firmware files.

## Inputs

- Source raw image copy: `12_build_outputs/y2-system-repack-smoke/system_probe_test.raw.img`
- Source APK: `12_build_outputs/y2-key-storage-probe/probe.apk`
- APK SHA-256: `964AB4EAD140BB14D2BE3B81F91A7E52BCC4B367B3E4666D40914063F66FCB56`
- Target path inside image: `/system/app/Y2Probe.apk` as represented by `/app/Y2Probe.apk` from the filesystem root

## Method

Used WSL `debugfs` against a copied raw ext4 image:

```text
debugfs -w -R 'write /tmp/y2_probe.apk /app/Y2Probe.apk' /tmp/y2_system_probe_test.raw.img
debugfs -R 'stat /app/Y2Probe.apk' /tmp/y2_system_probe_test.raw.img
debugfs -R 'dump /app/Y2Probe.apk /tmp/y2_probe_dump.apk' /tmp/y2_system_probe_test.raw.img
sha256sum /tmp/y2_probe.apk /tmp/y2_probe_dump.apk
e2fsck -n -f /tmp/y2_system_probe_test.raw.img
```

Temporary WSL symlinks were used only to avoid quoting problems from spaces in the Windows workspace path.

## Result

The APK insertion succeeded.

`debugfs stat` reported:

```text
Inode: 1747
Type: regular
Mode: 0777
Size: 12698
Path: /app/Y2Probe.apk
```

Dumping the inserted APK back out produced the same SHA-256 as the source APK:

```text
964ab4ead140bb14d2be3b81f91a7e52bcc4b367b3e4666d40914063f66fcb56  /tmp/y2_probe.apk
964ab4ead140bb14d2be3b81f91a7e52bcc4b367b3e4666d40914063f66fcb56  /tmp/y2_probe_dump.apk
```

Read-only filesystem check on the modified copy completed without repair:

```text
/tmp/y2_system_probe_test.raw.img: 1747/52528 files (0.1% non-contiguous), 129373/209920 blocks
```

The modified disposable raw image hash is:

```text
7A2A1B30BE5E46E3D64BE773C20FD84DD59D143537169ADD4988FEDAB651D419
```

## Interpretation

Variant B, the probe system-app prototype, is technically viable at the raw ext4 filesystem layer.

This does not mean it is ready to flash. The remaining gaps are:

- no read-only physical backup has been completed from the Y2;
- no restore path has been proven on this exact device;
- `img2simg`/`simg2img` are now available through the project-local user-space toolchain;
- the modified raw ext4 image has been converted back to Android sparse `system.img` and round-tripped cleanly;
- the official package XML still describes a destructive `FormatAll` restore flow.

## Next Logical Build Work

1. Keep the first prototype limited to `system.img` with `/system/app/Y2Probe.apk`; do not include Rockbox yet.
2. Do not flash anything until read-only physical backup and restore confidence exist.
3. Prepare the next device session around MBR/EBR-aware read-only backup only.
