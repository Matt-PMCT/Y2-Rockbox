# Y2 Failed Prototype Flash Analysis

Date: 2026-07-13

## Status

The Y2 was recovered to stock after the failed v2 prototype flash. Further work should stay offline until the next package is reviewed.

## What Happened

The v2 probe package was selected in the Innioasis/SP Flash Tool path:

```text
12_build_outputs/y2-probe-system-prototype-rom-v2.zip
```

The flasher log showed:

```text
BROM connected
DA Connected
Formatting Flash(2)... addr(0x0), len(0x1d2880000)
Format Succeeded.
Downloading bootloader...
100% of bootloader has been sent
Downloading images...
Download failed.
ERROR : S_DA_SDMMC_WRITE_FAILED (3154)
```

The device was recovered by flashing the official stock Y2 package. The useful recovery/detection detail from the session is:

```text
Start flasher -> plug in Y2 -> press pinhole reset while still connected.
```

That sequence made the flasher see the device and complete the stock restore.

## Package Comparison

The failed v2 extracted package matched official stock for all required files except `system.img`:

```text
preloader_eastaeon82_wet_kk.bin  same as stock
MBR                              same as stock
EBR1                             same as stock
EBR2                             same as stock
lk.bin                           same as stock
boot.img                         same as stock
recovery.img                     same as stock
secro.img                        same as stock
logo.bin                         same as stock
cache.img                        same as stock
userdata.img                     same as stock
MT6582_Android_scatter.txt       same as stock
system.img                       changed
```

This makes wrong Y1 files, wrong scatter, wrong preloader, and changed partition tables unlikely as the primary cause.

## Sparse Image Finding

The stock Y2 `system.img` sparse structure:

```text
RAW chunks:       1672
DONT_CARE chunks: 13
FILL chunks:      0
raw size:         859832320
```

The failed v2 prototype `system.img` sparse structure:

```text
RAW chunks:       97
DONT_CARE chunks: 0
FILL chunks:      103
raw size:         859832320
```

The v2 image was valid Android sparse and round-tripped correctly, but it used FILL chunks that the stock package does not use. The old MT6582 SP Flash Tool/DA path may reject or mishandle that sparse chunk type during download.

## Offline Fix Built

Added:

```text
00_tools/y2_sparse_compat.py
```

Built a no-FILL sparse image and then corrected the inserted APK inode mode from `0777` to `0644`:

```text
12_build_outputs/y2-probe-system-prototype/system.mode0644.nofill.img
```

The rewrite converted:

```text
zero FILL chunks    -> DONT_CARE chunks
non-zero FILL chunks -> expanded RAW chunks
```

The resulting v4 no-fill/0644 `system.img` uses only stock-observed chunk types:

```text
RAW chunks:       137
DONT_CARE chunks: 63
FILL chunks:      0
```

Desparsed raw content is byte-identical across the corrected no-fill sparse round trip:

```text
c3d916cd8d18785766c59758cb0a2ebec57be76469d9a217decdae1155b7ea95  v4 corrected raw
c3d916cd8d18785766c59758cb0a2ebec57be76469d9a217decdae1155b7ea95  v4 no-fill round-trip raw
```

The probe APK still hashes identically to the source APK after the mode correction:

```text
964ab4ead140bb14d2be3b81f91a7e52bcc4b367b3e4666d40914063f66fcb56
```

## Current Offline Candidate

```text
12_build_outputs/y2-probe-system-prototype-rom-v4-nofill-0644.zip
```

SHA-256:

```text
1227D68CC1CE2DAA0CABB582BB2BD08C38241A856EB029D7AC2D7A5BE3469D71
```

Validation:

```text
00_project_docs/Y2_PROBE_SYSTEM_PROTOTYPE_V4_NOFILL_0644_ZIP_VALIDATION.md
```

Result:

```text
Valid Y2 package shape: true
Y2 SP Flash config matches expected full-restore plan: true
Changed critical files vs official: none
Changed files vs official: system.img
```

## Decision

Do not use these superseded packages again:

```text
12_build_outputs/y2-probe-system-prototype-rom.zip
12_build_outputs/y2-probe-system-prototype-rom-v2.zip
12_build_outputs/y2-probe-system-prototype-rom-v3-nofill.zip
```

If another physical prototype flash is attempted later, the only current candidate is the v4 no-fill/0644 package, and the session must begin with stock restore readiness.
