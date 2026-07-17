# Y2 V59 Reproducibility

Date: 2026-07-17 (Australia/Sydney)

Overall: PASS

## Complete artifact

```text
12_build_outputs/y2-v59-boot-completion-bridge.zip
size=363891919
sha256=CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB
```

## Recovery image

```text
size=5795840
sha256=43BE4755D999A1F0F5AB98BB4A9B490261777121A39E2720A185E31906A2BC34
partition_limit=16777216
```

## Consecutive complete builds

Three consecutive executions of
`00_tools/build_y2_v59_boot_completion_bridge.py` produced:

```text
build_1_zip=CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB
build_2_zip=CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB
build_3_zip=CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB

build_1_recovery=43BE4755D999A1F0F5AB98BB4A9B490261777121A39E2720A185E31906A2BC34
build_2_recovery=43BE4755D999A1F0F5AB98BB4A9B490261777121A39E2720A185E31906A2BC34
build_3_recovery=43BE4755D999A1F0F5AB98BB4A9B490261777121A39E2720A185E31906A2BC34
```

Result:

```text
zip_match=true
recovery_match=true
```

The final package contains 15 unique members, has clean ZIP CRCs, and every member
matches the final output directory.

## Exact delta

Against the exact V58 complete ZIP:

```text
changed_firmware_members:
  recovery.img
```

Within the recovery CPIO:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

Verified unchanged from V58:

- LK;
- normal-stock boot image;
- system image, Rockbox APK, and native payload;
- recovery kernel and static boot-image fields;
- MediaTek `RECOVERY` ramdisk label;
- recovery `init.rc` and `init.environ.rc`;
- recovery USB guard;
- every unrelated recovery CPIO entry;
- all other complete-package members.

## Embedded script hashes

```text
sbin/y2v36route.sh
3A77201D0C689C5519E65BD5F278E1A305C742726B4268BD0F9151E37C04E759

sbin/y2v40routeguard.sh
FE8596B1CB20BAA2A8FF56CAFEC7FBC3F7C4E7FE15C9C26F14EF8F76E8D7B776

sbin/y2v54earlydiag.sh
7B32ECEEB7EB285A3802DC73772E1DCEA21B3AB980912E4C381F88A1E542ABCE
```

All three exact embedded scripts pass POSIX `sh -n`. ShellCheck is not installed in
the available WSL environment, so no ShellCheck result is claimed.

## Validation

```text
dedicated structural/safety checks=41/41 PASS
generic Y2 package shape=PASS
official comparison reference=complete
SP Flash configuration=PASS
missing required members=none
all images fit partitions=PASS
```

Reports:

```text
Progress logs/v59-offline-validation/v59-structural-validation.md
Progress logs/v59-offline-validation/v59-structural-validation.json
Progress logs/v59-offline-validation/v59-generic-firmware-validation.md
Progress logs/v59-offline-validation/v59-generic-firmware-validation.json
```
