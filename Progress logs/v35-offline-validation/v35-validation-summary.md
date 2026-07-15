# V35 Validation Summary

Date: 2026-07-15

## Artifact

```text
12_build_outputs/y2-v35-lk-dualkey-bootdiag.zip
SHA-256 4F3041CAC00BEA08B3D98683F613F51F2CD1D2E94E0A82067B635391775E87DE
```

## Package

- Valid Y2 package shape: true.
- ZIP integrity: passed.
- Consecutive builds produced the same ZIP SHA-256.
- Changed from stock: `lk.bin`, `boot.img` only.
- Stock-identical: preloader, MBR/EBR, recovery, secro, logo, system, cache, userdata.

## LK

- LK size unchanged: true.
- Changed byte count: 38.
- First changed offset: `0x1672`.
- Last changed offset: `0x1697`.
- Every changed byte is within the intended in-place range.
- No code cave is used.
- Route map: no key to normal, Volume Down to fastboot, Volume Up to recovery, both to fastboot.

## Boot Image

- Size: 5,787,648 bytes; fits the 16 MiB BOOTIMG partition.
- Kernel, second stage, and device tree are identical to V33.
- V33 `default.prop` is unchanged.
- V33 patched root `adbd` is unchanged.
- Existing ramdisk files changed: `init.rc` only.
- New ramdisk files: `sbin/y2v35diag.sh` only.
- Removed ramdisk files: none.
- Diagnostic service and boot-complete trigger each occur exactly once.

## Physical Collector Dry Run

The exact extracted V35 script was pushed to the normal V34 boot and run with the intended service context:

```text
uid=0(root) gid=0(root) context=u:r:init_shell:s0
SELinux: Enforcing
```

- Shell syntax check exit: 0.
- Execution exit: 0.
- Expected text files generated: 19 session files plus latest summary.
- Missing `last_kmsg`/apanic nodes are recorded as absent and are not build failures.
- Dry-run output: `device-dry-run/`.
- Temporary script and device-side dry-run directory were removed after capture.

## Device State After Work

- USB storage `D:`: not mounted.
- USB storage `F:`: not mounted.
- Root ADB remains online.
