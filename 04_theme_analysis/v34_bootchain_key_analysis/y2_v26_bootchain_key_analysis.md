# Y2 V26 Boot-Chain Key Analysis

This is offline static analysis of stock preloader/LK binaries.

## preloader

- Path: `Y2 - Stock\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin`
- Size: `120384` bytes
- Base candidates: 0x0, 0x201000, 0x100000, 0x200000

### Target Strings
- `Enter mtk_kpd_gpio_set!` at file offset `0x179c1`; literal xrefs: `5`
  - `thumb` offset `0x5d84` base `0x0` op `pool=0x5e34 rel=0x11c33; add@0x5d8a -> 0x179c1`
  - `thumb` offset `0x5d84` base `0x201000` op `pool=0x5e34 rel=0x11c33; add@0x5d8a -> 0x179c1`
  - `thumb` offset `0x5d84` base `0x100000` op `pool=0x5e34 rel=0x11c33; add@0x5d8a -> 0x179c1`
  - `thumb` offset `0x5d84` base `0x200000` op `pool=0x5e34 rel=0x11c33; add@0x5d8a -> 0x179c1`
  - `thumb-restart` offset `0x5d84` base `0x0` op `pool=0x5e34 rel=0x11c33; add@0x5d8a -> 0x179c1`
- `kpd debug column` at file offset `0x179db`; literal xrefs: `5`
  - `thumb` offset `0x5d9e` base `0x0` op `pool=0x5e38 rel=0x11c31; add@0x5da6 -> 0x179db`
  - `thumb` offset `0x5d9e` base `0x201000` op `pool=0x5e38 rel=0x11c31; add@0x5da6 -> 0x179db`
  - `thumb` offset `0x5d9e` base `0x100000` op `pool=0x5e38 rel=0x11c31; add@0x5da6 -> 0x179db`
  - `thumb` offset `0x5d9e` base `0x200000` op `pool=0x5e38 rel=0x11c31; add@0x5da6 -> 0x179db`
  - `thumb-restart` offset `0x5d9e` base `0x0` op `pool=0x5e38 rel=0x11c31; add@0x5da6 -> 0x179db`
- `kpd debug row` at file offset `0x17a0e`; literal xrefs: `5`
  - `thumb` offset `0x5dc2` base `0x0` op `pool=0x5e3c rel=0x11c44; add@0x5dc6 -> 0x17a0e`
  - `thumb` offset `0x5dc2` base `0x201000` op `pool=0x5e3c rel=0x11c44; add@0x5dc6 -> 0x17a0e`
  - `thumb` offset `0x5dc2` base `0x100000` op `pool=0x5e3c rel=0x11c44; add@0x5dc6 -> 0x17a0e`
  - `thumb` offset `0x5dc2` base `0x200000` op `pool=0x5e3c rel=0x11c44; add@0x5dc6 -> 0x17a0e`
  - `thumb-restart` offset `0x5dc2` base `0x0` op `pool=0x5e3c rel=0x11c44; add@0x5dc6 -> 0x17a0e`
- `kpd write fail` at file offset `0x17a3e`; literal xrefs: `10`
  - `thumb` offset `0x5e4c` base `0x0` op `pool=0x5ea8 rel=0x11bec; add@0x5e4e -> 0x17a3e`
  - `thumb` offset `0x5e70` base `0x0` op `pool=0x5eb0 rel=0x11bc8; add@0x5e72 -> 0x17a3e`
  - `thumb` offset `0x5e4c` base `0x201000` op `pool=0x5ea8 rel=0x11bec; add@0x5e4e -> 0x17a3e`
  - `thumb` offset `0x5e70` base `0x201000` op `pool=0x5eb0 rel=0x11bc8; add@0x5e72 -> 0x17a3e`
  - `thumb` offset `0x5e4c` base `0x100000` op `pool=0x5ea8 rel=0x11bec; add@0x5e4e -> 0x17a3e`
  - `thumb` offset `0x5e70` base `0x100000` op `pool=0x5eb0 rel=0x11bc8; add@0x5e72 -> 0x17a3e`
- `kpd read addr` at file offset `0x17a5c`; literal xrefs: `5`
  - `thumb` offset `0x5e54` base `0x0` op `pool=0x5eac rel=0x11c00; add@0x5e58 -> 0x17a5c`
  - `thumb` offset `0x5e54` base `0x201000` op `pool=0x5eac rel=0x11c00; add@0x5e58 -> 0x17a5c`
  - `thumb` offset `0x5e54` base `0x100000` op `pool=0x5eac rel=0x11c00; add@0x5e58 -> 0x17a5c`
  - `thumb` offset `0x5e54` base `0x200000` op `pool=0x5eac rel=0x11c00; add@0x5e58 -> 0x17a5c`
  - `thumb-restart` offset `0x5e54` base `0x0` op `pool=0x5eac rel=0x11c00; add@0x5e58 -> 0x17a5c`
- `power key is pressed` at file offset `0x17aa4`; literal xrefs: `5`
  - `thumb` offset `0x5ede` base `0x0` op `pool=0x5f18 rel=0x11bc0; add@0x5ee0 -> 0x17aa4`
  - `thumb` offset `0x5ede` base `0x201000` op `pool=0x5f18 rel=0x11bc0; add@0x5ee0 -> 0x17aa4`
  - `thumb` offset `0x5ede` base `0x100000` op `pool=0x5f18 rel=0x11bc0; add@0x5ee0 -> 0x17aa4`
  - `thumb` offset `0x5ede` base `0x200000` op `pool=0x5f18 rel=0x11bc0; add@0x5ee0 -> 0x17aa4`
  - `thumb-restart` offset `0x5ede` base `0x0` op `pool=0x5f18 rel=0x11bc0; add@0x5ee0 -> 0x17aa4`
- `key %d is pressed` at file offset `0x17aba`; literal xrefs: `1`
  - `thumb-restart` offset `0x5f02` base `0x0` op `pool=0x5f1c rel=0x11bb0; add@0x5f06 -> 0x17aba`
- `download keys are pressed` at file offset `0x17acd`; literal xrefs: `5`
  - `thumb` offset `0x5f46` base `0x0` op `pool=0x5f54 rel=0x11b81; add@0x5f48 -> 0x17acd`
  - `thumb` offset `0x5f46` base `0x201000` op `pool=0x5f54 rel=0x11b81; add@0x5f48 -> 0x17acd`
  - `thumb` offset `0x5f46` base `0x100000` op `pool=0x5f54 rel=0x11b81; add@0x5f48 -> 0x17acd`
  - `thumb` offset `0x5f46` base `0x200000` op `pool=0x5f54 rel=0x11b81; add@0x5f48 -> 0x17acd`
  - `thumb-restart` offset `0x5f46` base `0x0` op `pool=0x5f54 rel=0x11b81; add@0x5f48 -> 0x17acd`
- `boot mode: %d` at file offset `0x18b1f`; literal xrefs: `0`
- `MTK_BYPASS_KEY`: not found

### Candidate Disassembly Windows
#### Enter mtk_kpd_gpio_set! literal@0x5d84 base=0x0 (arm)

```asm
00005d04 00005d04: 99 1d 01 00    muleq r1, sb, sp
00005d08 00005d08: 59 1c 01 00    andeq r1, r1, sb, asr ip
00005d0c 00005d0c: 18 1d 01 00    andeq r1, r1, r8, lsl sp
00005d10 00005d10: 3d 1c 01 00    andeq r1, r1, sp, lsr ip
00005d14 00005d14: 9b 1d 01 00    muleq r1, fp, sp
00005d18 00005d18: ae 1d 01 00    andeq r1, r1, lr, lsr #27
00005d1c 00005d1c: d8 59 01 00    ldrdeq r5, r6, [r1], -r8
00005d20 00005d20: f1 1b 01 00    strdeq r1, r2, [r1], -r1
00005d24 00005d24: be 1b 01 00    strheq r1, [r1], -lr
00005d28 00005d28: b0 1d 01 00    strheq r1, [r1], -r0
00005d2c 00005d2c: bd 1d 01 00    strheq r1, [r1], -sp
00005d30 00005d30: b1 1b 01 00    strheq r1, [r1], -r1
00005d34 00005d34: 48 1d 01 00    andeq r1, r1, r8, asr #26
00005d38 00005d38: 57 1d 01 00    andeq r1, r1, r7, asr sp
00005d3c 00005d3c: 3f 1b 01 00    andeq r1, r1, pc, lsr fp
00005d40 00005d40: 0c 1d 01 00    andeq r1, r1, ip, lsl #26
```

#### Enter mtk_kpd_gpio_set! literal@0x5d84 base=0x0 (thumb)

```asm
00005d04 00005d04: 99 1d          adds r1, r3, #6
00005d06 00005d06: 01 00          movs r1, r0
00005d08 00005d08: 59 1c          adds r1, r3, #1
00005d0a 00005d0a: 01 00          movs r1, r0
00005d0c 00005d0c: 18 1d          adds r0, r3, #4
00005d0e 00005d0e: 01 00          movs r1, r0
00005d10 00005d10: 3d 1c          adds r5, r7, #0
00005d12 00005d12: 01 00          movs r1, r0
00005d14 00005d14: 9b 1d          adds r3, r3, #6
00005d16 00005d16: 01 00          movs r1, r0
00005d18 00005d18: ae 1d          adds r6, r5, #6
00005d1a 00005d1a: 01 00          movs r1, r0
00005d1c 00005d1c: d8 59          ldr r0, [r3, r7]
00005d1e 00005d1e: 01 00          movs r1, r0
00005d20 00005d20: f1 1b          subs r1, r6, r7
00005d22 00005d22: 01 00          movs r1, r0
00005d24 00005d24: be 1b          subs r6, r7, r6
00005d26 00005d26: 01 00          movs r1, r0
00005d28 00005d28: b0 1d          adds r0, r6, #6
00005d2a 00005d2a: 01 00          movs r1, r0
00005d2c 00005d2c: bd 1d          adds r5, r7, #6
00005d2e 00005d2e: 01 00          movs r1, r0
00005d30 00005d30: b1 1b          subs r1, r6, r6
00005d32 00005d32: 01 00          movs r1, r0
00005d34 00005d34: 48 1d          adds r0, r1, #5
00005d36 00005d36: 01 00          movs r1, r0
00005d38 00005d38: 57 1d          adds r7, r2, #5
00005d3a 00005d3a: 01 00          movs r1, r0
00005d3c 00005d3c: 3f 1b          subs r7, r7, r4
00005d3e 00005d3e: 01 00          movs r1, r0
00005d40 00005d40: 0c 1d          adds r4, r1, #4
00005d42 00005d42: 01 00          movs r1, r0
```

#### Enter mtk_kpd_gpio_set! literal@0x5d84 base=0x201000 (arm)

```asm
00005d04 00206d04: 99 1d 01 00    muleq r1, sb, sp
00005d08 00206d08: 59 1c 01 00    andeq r1, r1, sb, asr ip
00005d0c 00206d0c: 18 1d 01 00    andeq r1, r1, r8, lsl sp
00005d10 00206d10: 3d 1c 01 00    andeq r1, r1, sp, lsr ip
00005d14 00206d14: 9b 1d 01 00    muleq r1, fp, sp
00005d18 00206d18: ae 1d 01 00    andeq r1, r1, lr, lsr #27
00005d1c 00206d1c: d8 59 01 00    ldrdeq r5, r6, [r1], -r8
00005d20 00206d20: f1 1b 01 00    strdeq r1, r2, [r1], -r1
00005d24 00206d24: be 1b 01 00    strheq r1, [r1], -lr
00005d28 00206d28: b0 1d 01 00    strheq r1, [r1], -r0
00005d2c 00206d2c: bd 1d 01 00    strheq r1, [r1], -sp
00005d30 00206d30: b1 1b 01 00    strheq r1, [r1], -r1
00005d34 00206d34: 48 1d 01 00    andeq r1, r1, r8, asr #26
00005d38 00206d38: 57 1d 01 00    andeq r1, r1, r7, asr sp
00005d3c 00206d3c: 3f 1b 01 00    andeq r1, r1, pc, lsr fp
00005d40 00206d40: 0c 1d 01 00    andeq r1, r1, ip, lsl #26
```

#### Enter mtk_kpd_gpio_set! literal@0x5d84 base=0x201000 (thumb)

```asm
00005d04 00206d04: 99 1d          adds r1, r3, #6
00005d06 00206d06: 01 00          movs r1, r0
00005d08 00206d08: 59 1c          adds r1, r3, #1
00005d0a 00206d0a: 01 00          movs r1, r0
00005d0c 00206d0c: 18 1d          adds r0, r3, #4
00005d0e 00206d0e: 01 00          movs r1, r0
00005d10 00206d10: 3d 1c          adds r5, r7, #0
00005d12 00206d12: 01 00          movs r1, r0
00005d14 00206d14: 9b 1d          adds r3, r3, #6
00005d16 00206d16: 01 00          movs r1, r0
00005d18 00206d18: ae 1d          adds r6, r5, #6
00005d1a 00206d1a: 01 00          movs r1, r0
00005d1c 00206d1c: d8 59          ldr r0, [r3, r7]
00005d1e 00206d1e: 01 00          movs r1, r0
00005d20 00206d20: f1 1b          subs r1, r6, r7
00005d22 00206d22: 01 00          movs r1, r0
00005d24 00206d24: be 1b          subs r6, r7, r6
00005d26 00206d26: 01 00          movs r1, r0
00005d28 00206d28: b0 1d          adds r0, r6, #6
00005d2a 00206d2a: 01 00          movs r1, r0
00005d2c 00206d2c: bd 1d          adds r5, r7, #6
00005d2e 00206d2e: 01 00          movs r1, r0
00005d30 00206d30: b1 1b          subs r1, r6, r6
00005d32 00206d32: 01 00          movs r1, r0
00005d34 00206d34: 48 1d          adds r0, r1, #5
00005d36 00206d36: 01 00          movs r1, r0
00005d38 00206d38: 57 1d          adds r7, r2, #5
00005d3a 00206d3a: 01 00          movs r1, r0
00005d3c 00206d3c: 3f 1b          subs r7, r7, r4
00005d3e 00206d3e: 01 00          movs r1, r0
00005d40 00206d40: 0c 1d          adds r4, r1, #4
00005d42 00206d42: 01 00          movs r1, r0
```

#### Enter mtk_kpd_gpio_set! literal@0x5d84 base=0x100000 (arm)

```asm
00005d04 00105d04: 99 1d 01 00    muleq r1, sb, sp
00005d08 00105d08: 59 1c 01 00    andeq r1, r1, sb, asr ip
00005d0c 00105d0c: 18 1d 01 00    andeq r1, r1, r8, lsl sp
00005d10 00105d10: 3d 1c 01 00    andeq r1, r1, sp, lsr ip
00005d14 00105d14: 9b 1d 01 00    muleq r1, fp, sp
00005d18 00105d18: ae 1d 01 00    andeq r1, r1, lr, lsr #27
00005d1c 00105d1c: d8 59 01 00    ldrdeq r5, r6, [r1], -r8
00005d20 00105d20: f1 1b 01 00    strdeq r1, r2, [r1], -r1
00005d24 00105d24: be 1b 01 00    strheq r1, [r1], -lr
00005d28 00105d28: b0 1d 01 00    strheq r1, [r1], -r0
00005d2c 00105d2c: bd 1d 01 00    strheq r1, [r1], -sp
00005d30 00105d30: b1 1b 01 00    strheq r1, [r1], -r1
00005d34 00105d34: 48 1d 01 00    andeq r1, r1, r8, asr #26
00005d38 00105d38: 57 1d 01 00    andeq r1, r1, r7, asr sp
00005d3c 00105d3c: 3f 1b 01 00    andeq r1, r1, pc, lsr fp
00005d40 00105d40: 0c 1d 01 00    andeq r1, r1, ip, lsl #26
```

#### Enter mtk_kpd_gpio_set! literal@0x5d84 base=0x100000 (thumb)

```asm
00005d04 00105d04: 99 1d          adds r1, r3, #6
00005d06 00105d06: 01 00          movs r1, r0
00005d08 00105d08: 59 1c          adds r1, r3, #1
00005d0a 00105d0a: 01 00          movs r1, r0
00005d0c 00105d0c: 18 1d          adds r0, r3, #4
00005d0e 00105d0e: 01 00          movs r1, r0
00005d10 00105d10: 3d 1c          adds r5, r7, #0
00005d12 00105d12: 01 00          movs r1, r0
00005d14 00105d14: 9b 1d          adds r3, r3, #6
00005d16 00105d16: 01 00          movs r1, r0
00005d18 00105d18: ae 1d          adds r6, r5, #6
00005d1a 00105d1a: 01 00          movs r1, r0
00005d1c 00105d1c: d8 59          ldr r0, [r3, r7]
00005d1e 00105d1e: 01 00          movs r1, r0
00005d20 00105d20: f1 1b          subs r1, r6, r7
00005d22 00105d22: 01 00          movs r1, r0
00005d24 00105d24: be 1b          subs r6, r7, r6
00005d26 00105d26: 01 00          movs r1, r0
00005d28 00105d28: b0 1d          adds r0, r6, #6
00005d2a 00105d2a: 01 00          movs r1, r0
00005d2c 00105d2c: bd 1d          adds r5, r7, #6
00005d2e 00105d2e: 01 00          movs r1, r0
00005d30 00105d30: b1 1b          subs r1, r6, r6
00005d32 00105d32: 01 00          movs r1, r0
00005d34 00105d34: 48 1d          adds r0, r1, #5
00005d36 00105d36: 01 00          movs r1, r0
00005d38 00105d38: 57 1d          adds r7, r2, #5
00005d3a 00105d3a: 01 00          movs r1, r0
00005d3c 00105d3c: 3f 1b          subs r7, r7, r4
00005d3e 00105d3e: 01 00          movs r1, r0
00005d40 00105d40: 0c 1d          adds r4, r1, #4
00005d42 00105d42: 01 00          movs r1, r0
```

#### Enter mtk_kpd_gpio_set! literal@0x5d84 base=0x200000 (arm)

```asm
00005d04 00205d04: 99 1d 01 00    muleq r1, sb, sp
00005d08 00205d08: 59 1c 01 00    andeq r1, r1, sb, asr ip
00005d0c 00205d0c: 18 1d 01 00    andeq r1, r1, r8, lsl sp
00005d10 00205d10: 3d 1c 01 00    andeq r1, r1, sp, lsr ip
00005d14 00205d14: 9b 1d 01 00    muleq r1, fp, sp
00005d18 00205d18: ae 1d 01 00    andeq r1, r1, lr, lsr #27
00005d1c 00205d1c: d8 59 01 00    ldrdeq r5, r6, [r1], -r8
00005d20 00205d20: f1 1b 01 00    strdeq r1, r2, [r1], -r1
00005d24 00205d24: be 1b 01 00    strheq r1, [r1], -lr
00005d28 00205d28: b0 1d 01 00    strheq r1, [r1], -r0
00005d2c 00205d2c: bd 1d 01 00    strheq r1, [r1], -sp
00005d30 00205d30: b1 1b 01 00    strheq r1, [r1], -r1
00005d34 00205d34: 48 1d 01 00    andeq r1, r1, r8, asr #26
00005d38 00205d38: 57 1d 01 00    andeq r1, r1, r7, asr sp
00005d3c 00205d3c: 3f 1b 01 00    andeq r1, r1, pc, lsr fp
00005d40 00205d40: 0c 1d 01 00    andeq r1, r1, ip, lsl #26
```

#### Enter mtk_kpd_gpio_set! literal@0x5d84 base=0x200000 (thumb)

```asm
00005d04 00205d04: 99 1d          adds r1, r3, #6
00005d06 00205d06: 01 00          movs r1, r0
00005d08 00205d08: 59 1c          adds r1, r3, #1
00005d0a 00205d0a: 01 00          movs r1, r0
00005d0c 00205d0c: 18 1d          adds r0, r3, #4
00005d0e 00205d0e: 01 00          movs r1, r0
00005d10 00205d10: 3d 1c          adds r5, r7, #0
00005d12 00205d12: 01 00          movs r1, r0
00005d14 00205d14: 9b 1d          adds r3, r3, #6
00005d16 00205d16: 01 00          movs r1, r0
00005d18 00205d18: ae 1d          adds r6, r5, #6
00005d1a 00205d1a: 01 00          movs r1, r0
00005d1c 00205d1c: d8 59          ldr r0, [r3, r7]
00005d1e 00205d1e: 01 00          movs r1, r0
00005d20 00205d20: f1 1b          subs r1, r6, r7
00005d22 00205d22: 01 00          movs r1, r0
00005d24 00205d24: be 1b          subs r6, r7, r6
00005d26 00205d26: 01 00          movs r1, r0
00005d28 00205d28: b0 1d          adds r0, r6, #6
00005d2a 00205d2a: 01 00          movs r1, r0
00005d2c 00205d2c: bd 1d          adds r5, r7, #6
00005d2e 00205d2e: 01 00          movs r1, r0
00005d30 00205d30: b1 1b          subs r1, r6, r6
00005d32 00205d32: 01 00          movs r1, r0
00005d34 00205d34: 48 1d          adds r0, r1, #5
00005d36 00205d36: 01 00          movs r1, r0
00005d38 00205d38: 57 1d          adds r7, r2, #5
00005d3a 00205d3a: 01 00          movs r1, r0
00005d3c 00205d3c: 3f 1b          subs r7, r7, r4
00005d3e 00205d3e: 01 00          movs r1, r0
00005d40 00205d40: 0c 1d          adds r4, r1, #4
00005d42 00205d42: 01 00          movs r1, r0
```

#### Enter mtk_kpd_gpio_set! literal@0x5d84 base=0x0 (arm)

```asm
00005d04 00005d04: 99 1d 01 00    muleq r1, sb, sp
00005d08 00005d08: 59 1c 01 00    andeq r1, r1, sb, asr ip
00005d0c 00005d0c: 18 1d 01 00    andeq r1, r1, r8, lsl sp
00005d10 00005d10: 3d 1c 01 00    andeq r1, r1, sp, lsr ip
00005d14 00005d14: 9b 1d 01 00    muleq r1, fp, sp
00005d18 00005d18: ae 1d 01 00    andeq r1, r1, lr, lsr #27
00005d1c 00005d1c: d8 59 01 00    ldrdeq r5, r6, [r1], -r8
00005d20 00005d20: f1 1b 01 00    strdeq r1, r2, [r1], -r1
00005d24 00005d24: be 1b 01 00    strheq r1, [r1], -lr
00005d28 00005d28: b0 1d 01 00    strheq r1, [r1], -r0
00005d2c 00005d2c: bd 1d 01 00    strheq r1, [r1], -sp
00005d30 00005d30: b1 1b 01 00    strheq r1, [r1], -r1
00005d34 00005d34: 48 1d 01 00    andeq r1, r1, r8, asr #26
00005d38 00005d38: 57 1d 01 00    andeq r1, r1, r7, asr sp
00005d3c 00005d3c: 3f 1b 01 00    andeq r1, r1, pc, lsr fp
00005d40 00005d40: 0c 1d 01 00    andeq r1, r1, ip, lsl #26
```

#### Enter mtk_kpd_gpio_set! literal@0x5d84 base=0x0 (thumb)

```asm
00005d04 00005d04: 99 1d          adds r1, r3, #6
00005d06 00005d06: 01 00          movs r1, r0
00005d08 00005d08: 59 1c          adds r1, r3, #1
00005d0a 00005d0a: 01 00          movs r1, r0
00005d0c 00005d0c: 18 1d          adds r0, r3, #4
00005d0e 00005d0e: 01 00          movs r1, r0
00005d10 00005d10: 3d 1c          adds r5, r7, #0
00005d12 00005d12: 01 00          movs r1, r0
00005d14 00005d14: 9b 1d          adds r3, r3, #6
00005d16 00005d16: 01 00          movs r1, r0
00005d18 00005d18: ae 1d          adds r6, r5, #6
00005d1a 00005d1a: 01 00          movs r1, r0
00005d1c 00005d1c: d8 59          ldr r0, [r3, r7]
00005d1e 00005d1e: 01 00          movs r1, r0
00005d20 00005d20: f1 1b          subs r1, r6, r7
00005d22 00005d22: 01 00          movs r1, r0
00005d24 00005d24: be 1b          subs r6, r7, r6
00005d26 00005d26: 01 00          movs r1, r0
00005d28 00005d28: b0 1d          adds r0, r6, #6
00005d2a 00005d2a: 01 00          movs r1, r0
00005d2c 00005d2c: bd 1d          adds r5, r7, #6
00005d2e 00005d2e: 01 00          movs r1, r0
00005d30 00005d30: b1 1b          subs r1, r6, r6
00005d32 00005d32: 01 00          movs r1, r0
00005d34 00005d34: 48 1d          adds r0, r1, #5
00005d36 00005d36: 01 00          movs r1, r0
00005d38 00005d38: 57 1d          adds r7, r2, #5
00005d3a 00005d3a: 01 00          movs r1, r0
00005d3c 00005d3c: 3f 1b          subs r7, r7, r4
00005d3e 00005d3e: 01 00          movs r1, r0
00005d40 00005d40: 0c 1d          adds r4, r1, #4
00005d42 00005d42: 01 00          movs r1, r0
```

#### kpd debug column literal@0x5d9e base=0x0 (arm)

```asm
00005d1e 00005d1e: 01 00 f1 1b    blne #0xffc45d2a
00005d22 00005d22: 01 00 be 1b    blne #0xfef85d2e
00005d26 00005d26: 01 00 b0 1d    ldcne p0, c0, [r0, #4]!
00005d2a 00005d2a: 01 00 bd 1d    ldcne p0, c0, [sp, #4]!
00005d2e 00005d2e: 01 00 b1 1b    blne #0xfec45d3a
00005d32 00005d32: 01 00 48 1d    stclne p0, c0, [r8, #-4]
00005d36 00005d36: 01 00 57 1d    ldclne p0, c0, [r7, #-4]
00005d3a 00005d3a: 01 00 3f 1b    blne #0xfc5d46
00005d3e 00005d3e: 01 00 0c 1d    stcne p0, c0, [ip, #-4]
```

#### kpd debug column literal@0x5d9e base=0x0 (thumb)

```asm
00005d1e 00005d1e: 01 00          movs r1, r0
00005d20 00005d20: f1 1b          subs r1, r6, r7
00005d22 00005d22: 01 00          movs r1, r0
00005d24 00005d24: be 1b          subs r6, r7, r6
00005d26 00005d26: 01 00          movs r1, r0
00005d28 00005d28: b0 1d          adds r0, r6, #6
00005d2a 00005d2a: 01 00          movs r1, r0
00005d2c 00005d2c: bd 1d          adds r5, r7, #6
00005d2e 00005d2e: 01 00          movs r1, r0
00005d30 00005d30: b1 1b          subs r1, r6, r6
00005d32 00005d32: 01 00          movs r1, r0
00005d34 00005d34: 48 1d          adds r0, r1, #5
00005d36 00005d36: 01 00          movs r1, r0
00005d38 00005d38: 57 1d          adds r7, r2, #5
00005d3a 00005d3a: 01 00          movs r1, r0
00005d3c 00005d3c: 3f 1b          subs r7, r7, r4
00005d3e 00005d3e: 01 00          movs r1, r0
00005d40 00005d40: 0c 1d          adds r4, r1, #4
00005d42 00005d42: 01 00          movs r1, r0
```

#### kpd debug column literal@0x5d9e base=0x201000 (arm)

```asm
00005d1e 00206d1e: 01 00 f1 1b    blne #0xffe46d2a
00005d22 00206d22: 01 00 be 1b    blne #0xff186d2e
00005d26 00206d26: 01 00 b0 1d    ldcne p0, c0, [r0, #4]!
00005d2a 00206d2a: 01 00 bd 1d    ldcne p0, c0, [sp, #4]!
00005d2e 00206d2e: 01 00 b1 1b    blne #0xfee46d3a
00005d32 00206d32: 01 00 48 1d    stclne p0, c0, [r8, #-4]
00005d36 00206d36: 01 00 57 1d    ldclne p0, c0, [r7, #-4]
00005d3a 00206d3a: 01 00 3f 1b    blne #0x11c6d46
00005d3e 00206d3e: 01 00 0c 1d    stcne p0, c0, [ip, #-4]
```

#### kpd debug column literal@0x5d9e base=0x201000 (thumb)

```asm
00005d1e 00206d1e: 01 00          movs r1, r0
00005d20 00206d20: f1 1b          subs r1, r6, r7
00005d22 00206d22: 01 00          movs r1, r0
00005d24 00206d24: be 1b          subs r6, r7, r6
00005d26 00206d26: 01 00          movs r1, r0
00005d28 00206d28: b0 1d          adds r0, r6, #6
00005d2a 00206d2a: 01 00          movs r1, r0
00005d2c 00206d2c: bd 1d          adds r5, r7, #6
00005d2e 00206d2e: 01 00          movs r1, r0
00005d30 00206d30: b1 1b          subs r1, r6, r6
00005d32 00206d32: 01 00          movs r1, r0
00005d34 00206d34: 48 1d          adds r0, r1, #5
00005d36 00206d36: 01 00          movs r1, r0
00005d38 00206d38: 57 1d          adds r7, r2, #5
00005d3a 00206d3a: 01 00          movs r1, r0
00005d3c 00206d3c: 3f 1b          subs r7, r7, r4
00005d3e 00206d3e: 01 00          movs r1, r0
00005d40 00206d40: 0c 1d          adds r4, r1, #4
00005d42 00206d42: 01 00          movs r1, r0
```

#### kpd debug column literal@0x5d9e base=0x100000 (arm)

```asm
00005d1e 00105d1e: 01 00 f1 1b    blne #0xffd45d2a
00005d22 00105d22: 01 00 be 1b    blne #0xff085d2e
00005d26 00105d26: 01 00 b0 1d    ldcne p0, c0, [r0, #4]!
00005d2a 00105d2a: 01 00 bd 1d    ldcne p0, c0, [sp, #4]!
00005d2e 00105d2e: 01 00 b1 1b    blne #0xfed45d3a
00005d32 00105d32: 01 00 48 1d    stclne p0, c0, [r8, #-4]
00005d36 00105d36: 01 00 57 1d    ldclne p0, c0, [r7, #-4]
00005d3a 00105d3a: 01 00 3f 1b    blne #0x10c5d46
00005d3e 00105d3e: 01 00 0c 1d    stcne p0, c0, [ip, #-4]
```

#### kpd debug column literal@0x5d9e base=0x100000 (thumb)

```asm
00005d1e 00105d1e: 01 00          movs r1, r0
00005d20 00105d20: f1 1b          subs r1, r6, r7
00005d22 00105d22: 01 00          movs r1, r0
00005d24 00105d24: be 1b          subs r6, r7, r6
00005d26 00105d26: 01 00          movs r1, r0
00005d28 00105d28: b0 1d          adds r0, r6, #6
00005d2a 00105d2a: 01 00          movs r1, r0
00005d2c 00105d2c: bd 1d          adds r5, r7, #6
00005d2e 00105d2e: 01 00          movs r1, r0
00005d30 00105d30: b1 1b          subs r1, r6, r6
00005d32 00105d32: 01 00          movs r1, r0
00005d34 00105d34: 48 1d          adds r0, r1, #5
00005d36 00105d36: 01 00          movs r1, r0
00005d38 00105d38: 57 1d          adds r7, r2, #5
00005d3a 00105d3a: 01 00          movs r1, r0
00005d3c 00105d3c: 3f 1b          subs r7, r7, r4
00005d3e 00105d3e: 01 00          movs r1, r0
00005d40 00105d40: 0c 1d          adds r4, r1, #4
00005d42 00105d42: 01 00          movs r1, r0
```

#### kpd debug column literal@0x5d9e base=0x200000 (arm)

```asm
00005d1e 00205d1e: 01 00 f1 1b    blne #0xffe45d2a
00005d22 00205d22: 01 00 be 1b    blne #0xff185d2e
00005d26 00205d26: 01 00 b0 1d    ldcne p0, c0, [r0, #4]!
00005d2a 00205d2a: 01 00 bd 1d    ldcne p0, c0, [sp, #4]!
00005d2e 00205d2e: 01 00 b1 1b    blne #0xfee45d3a
00005d32 00205d32: 01 00 48 1d    stclne p0, c0, [r8, #-4]
00005d36 00205d36: 01 00 57 1d    ldclne p0, c0, [r7, #-4]
00005d3a 00205d3a: 01 00 3f 1b    blne #0x11c5d46
00005d3e 00205d3e: 01 00 0c 1d    stcne p0, c0, [ip, #-4]
```

#### kpd debug column literal@0x5d9e base=0x200000 (thumb)

```asm
00005d1e 00205d1e: 01 00          movs r1, r0
00005d20 00205d20: f1 1b          subs r1, r6, r7
00005d22 00205d22: 01 00          movs r1, r0
00005d24 00205d24: be 1b          subs r6, r7, r6
00005d26 00205d26: 01 00          movs r1, r0
00005d28 00205d28: b0 1d          adds r0, r6, #6
00005d2a 00205d2a: 01 00          movs r1, r0
00005d2c 00205d2c: bd 1d          adds r5, r7, #6
00005d2e 00205d2e: 01 00          movs r1, r0
00005d30 00205d30: b1 1b          subs r1, r6, r6
00005d32 00205d32: 01 00          movs r1, r0
00005d34 00205d34: 48 1d          adds r0, r1, #5
00005d36 00205d36: 01 00          movs r1, r0
00005d38 00205d38: 57 1d          adds r7, r2, #5
00005d3a 00205d3a: 01 00          movs r1, r0
00005d3c 00205d3c: 3f 1b          subs r7, r7, r4
00005d3e 00205d3e: 01 00          movs r1, r0
00005d40 00205d40: 0c 1d          adds r4, r1, #4
00005d42 00205d42: 01 00          movs r1, r0
```

#### kpd debug column literal@0x5d9e base=0x0 (arm)

```asm
00005d1e 00005d1e: 01 00 f1 1b    blne #0xffc45d2a
00005d22 00005d22: 01 00 be 1b    blne #0xfef85d2e
00005d26 00005d26: 01 00 b0 1d    ldcne p0, c0, [r0, #4]!
00005d2a 00005d2a: 01 00 bd 1d    ldcne p0, c0, [sp, #4]!
00005d2e 00005d2e: 01 00 b1 1b    blne #0xfec45d3a
00005d32 00005d32: 01 00 48 1d    stclne p0, c0, [r8, #-4]
00005d36 00005d36: 01 00 57 1d    ldclne p0, c0, [r7, #-4]
00005d3a 00005d3a: 01 00 3f 1b    blne #0xfc5d46
00005d3e 00005d3e: 01 00 0c 1d    stcne p0, c0, [ip, #-4]
```

#### kpd debug column literal@0x5d9e base=0x0 (thumb)

```asm
00005d1e 00005d1e: 01 00          movs r1, r0
00005d20 00005d20: f1 1b          subs r1, r6, r7
00005d22 00005d22: 01 00          movs r1, r0
00005d24 00005d24: be 1b          subs r6, r7, r6
00005d26 00005d26: 01 00          movs r1, r0
00005d28 00005d28: b0 1d          adds r0, r6, #6
00005d2a 00005d2a: 01 00          movs r1, r0
00005d2c 00005d2c: bd 1d          adds r5, r7, #6
00005d2e 00005d2e: 01 00          movs r1, r0
00005d30 00005d30: b1 1b          subs r1, r6, r6
00005d32 00005d32: 01 00          movs r1, r0
00005d34 00005d34: 48 1d          adds r0, r1, #5
00005d36 00005d36: 01 00          movs r1, r0
00005d38 00005d38: 57 1d          adds r7, r2, #5
00005d3a 00005d3a: 01 00          movs r1, r0
00005d3c 00005d3c: 3f 1b          subs r7, r7, r4
00005d3e 00005d3e: 01 00          movs r1, r0
00005d40 00005d40: 0c 1d          adds r4, r1, #4
00005d42 00005d42: 01 00          movs r1, r0
```

#### kpd debug row literal@0x5dc2 base=0x0 (arm)

```asm
```

#### kpd debug row literal@0x5dc2 base=0x0 (thumb)

```asm
00005d42 00005d42: 01 00          movs r1, r0
```

#### kpd debug row literal@0x5dc2 base=0x201000 (arm)

```asm
```

#### kpd debug row literal@0x5dc2 base=0x201000 (thumb)

```asm
00005d42 00206d42: 01 00          movs r1, r0
```

#### kpd debug row literal@0x5dc2 base=0x100000 (arm)

```asm
```

#### kpd debug row literal@0x5dc2 base=0x100000 (thumb)

```asm
00005d42 00105d42: 01 00          movs r1, r0
```

#### kpd debug row literal@0x5dc2 base=0x200000 (arm)

```asm
```

#### kpd debug row literal@0x5dc2 base=0x200000 (thumb)

```asm
00005d42 00205d42: 01 00          movs r1, r0
```

#### kpd debug row literal@0x5dc2 base=0x0 (arm)

```asm
```

#### kpd debug row literal@0x5dc2 base=0x0 (thumb)

```asm
00005d42 00005d42: 01 00          movs r1, r0
```

- Additional windows omitted from markdown; see JSON for all 78.

## lk

- Path: `Y2 - Stock\y2_v3.1.7-20260601\y2_v3.1.7-20260601\lk.bin`
- Size: `242440` bytes
- Base candidates: 0x0, 0x81e00000, 0x80000000, 0x81f00000

### Target Strings
- `MT65XX_FACTORY_KEY` at file offset `0x287fc`; literal xrefs: `1`
  - `thumb-restart` offset `0x167a` base `0x0` op `pool=0x16f8 rel=0x2717a; add@0x167e -> 0x287fc`
- `MT65XX_BOOT_MENU_KEY` at file offset `0x28818`; literal xrefs: `1`
  - `thumb-restart` offset `0x1684` base `0x0` op `pool=0x16fc rel=0x2718c; add@0x1688 -> 0x28818`
- `MT65XX_RECOVERY_KEY`: not found
- `eng build` at file offset `0x287f0`; literal xrefs: `0`
- `[FACTORY]` at file offset `0x287e4`; literal xrefs: `1`
  - `thumb-restart` offset `0x16b4` base `0x0` op `pool=0x1708 rel=0x27128; add@0x16b8 -> 0x287e4`
- `Check boot menu`: not found
- `Wait 50ms for special keys`: not found
- `Enable factory mode`: not found
- `Enable recovery mode`: not found
- `Detect key`: not found
- `Detect cal key`: not found
- `mtk detect key function key = %d` at file offset `0x2a658`; literal xrefs: `0`
- `key %d is pressed` at file offset `0x2a67c`; literal xrefs: `0`
- `boot mode select` at file offset `0x2857e`; literal xrefs: `0`
- `[LK] boot mode is DOWNLOAD_BOOT` at file offset `0x285a8`; literal xrefs: `0`
- `=> FASTBOOT mode` at file offset `0x28321`; literal xrefs: `5`
  - `thumb` offset `0x4b0` base `0x0` op `pool=0x4c0 rel=0x27e6a; add@0x4b2 -> 0x28320`
  - `thumb` offset `0x4b0` base `0x81e00000` op `pool=0x4c0 rel=0x27e6a; add@0x4b2 -> 0x28320`
  - `thumb` offset `0x4b0` base `0x80000000` op `pool=0x4c0 rel=0x27e6a; add@0x4b2 -> 0x28320`
  - `thumb` offset `0x4b0` base `0x81f00000` op `pool=0x4c0 rel=0x27e6a; add@0x4b2 -> 0x28320`
  - `thumb-restart` offset `0x4b0` base `0x0` op `pool=0x4c0 rel=0x27e6a; add@0x4b2 -> 0x28320`
- `RECOVERY` at file offset `0x2910c`; literal xrefs: `16`
  - `thumb` offset `0x1fee` base `0x0` op `pool=0x2058 rel=0x27116; add@0x1ff2 -> 0x2910c`
  - `thumb` offset `0x186a6` base `0x0` op `pool=0x187a0 rel=0x10a5c; add@0x186ac -> 0x2910c`
  - `thumb` offset `0x186b6` base `0x0` op `pool=0x187a4 rel=0x10a4c; add@0x186bc -> 0x2910c`
  - `thumb` offset `0x1fee` base `0x81e00000` op `pool=0x2058 rel=0x27116; add@0x1ff2 -> 0x2910c`
  - `thumb` offset `0x186a6` base `0x81e00000` op `pool=0x187a0 rel=0x10a5c; add@0x186ac -> 0x2910c`
  - `thumb` offset `0x186b6` base `0x81e00000` op `pool=0x187a4 rel=0x10a4c; add@0x186bc -> 0x2910c`
- `RECOVERY` at file offset `0x396e8`; literal xrefs: `0`
- `RECOVERY` at file offset `0x3a8c8`; literal xrefs: `0`
- `RECOVERY` at file offset `0x3a908`; literal xrefs: `0`
- `kernel_charging_boot` at file offset `0x28308`; literal xrefs: `2`
  - `thumb-restart` offset `0x61e` base `0x0` op `pool=0x64c rel=0x27ce2; add@0x622 -> 0x28308`
  - `thumb-restart` offset `0x630` base `0x0` op `pool=0x654 rel=0x27cd0; add@0x634 -> 0x28308`

### Candidate Disassembly Windows
#### MT65XX_FACTORY_KEY literal@0x167a base=0x0 (arm)

```asm
000015fa 000015fa: 9b 58 1b 68    ldmdavs fp, {r0, r1, r3, r4, r7, fp, ip, lr}
000015fe 000015fe: 23 f0 04 00    andeq pc, r4, r3, lsr #32
00001602 00001602: 01 28 06 d0    andle r2, r6, r1, lsl #16
00001606 00001606: 06 2b 03 d0    andle r2, r3, r6, lsl #22
0000160a 0000160a: 04 3b 58 42    subsmi r3, r8, #4, #22
```

#### MT65XX_FACTORY_KEY literal@0x167a base=0x0 (thumb)

```asm
000015fa 000015fa: 9b 58          ldr r3, [r3, r2]
000015fc 000015fc: 1b 68          ldr r3, [r3]
000015fe 000015fe: 23 f0 04 00    bic r0, r3, #4
00001602 00001602: 01 28          cmp r0, #1
00001604 00001604: 06 d0          beq #0x1614
00001606 00001606: 06 2b          cmp r3, #6
00001608 00001608: 03 d0          beq #0x1612
0000160a 0000160a: 04 3b          subs r3, #4
0000160c 0000160c: 58 42          rsbs r0, r3, #0
0000160e 0000160e: 58 41          adcs r0, r3
00001610 00001610: 70 47          bx lr
00001612 00001612: 01 20          movs r0, #1
00001614 00001614: 70 47          bx lr
00001616 00001616: 00 bf          nop
00001618 00001618: fc 9a          ldr r2, [sp, #0x3f0]
0000161a 0000161a: 03 00          movs r3, r0
0000161c 0000161c: 58 01          lsls r0, r3, #5
0000161e 0000161e: 00 00          movs r0, r0
00001620 00001620: 38 b5          push {r3, r4, r5, lr}
00001622 00001622: 31 4c          ldr r4, [pc, #0xc4]
00001624 00001624: 7c 44          add r4, pc
00001626 00001626: 10 f0 3b f9    bl #0x118a0
0000162a 0000162a: 00 b1          cbz r0, #0x162e
0000162c 0000162c: 38 bd          pop {r3, r4, r5, pc}
0000162e 0000162e: 19 f0 d7 fa    bl #0x1abe0
00001632 00001632: 05 46          mov r5, r0
00001634 00001634: 00 28          cmp r0, #0
00001636 00001636: f9 d1          bne #0x162c
00001638 00001638: 07 f0 96 fd    bl #0x9168
0000163c 0000163c: 00 28          cmp r0, #0
0000163e 0000163e: 3f d1          bne #0x16c0
00001640 00001640: 2a 4b          ldr r3, [pc, #0xa8]
00001642 00001642: e3 58          ldr r3, [r4, r3]
00001644 00001644: 1b 68          ldr r3, [r3]
00001646 00001646: 1a 6d          ldr r2, [r3, #0x50]
00001648 00001648: b2 f1 4c 3f    cmp.w r2, #0x4c4c4c4c
0000164c 0000164c: 2e d0          beq #0x16ac
0000164e 0000164e: 08 f0 87 ff    bl #0xa560
00001652 00001652: 07 f0 91 fd    bl #0x9178
00001656 00001656: 20 b1          cbz r0, #0x1662
00001658 00001658: 25 4b          ldr r3, [pc, #0x94]
0000165a 0000165a: 02 22          movs r2, #2
0000165c 0000165c: e3 58          ldr r3, [r4, r3]
0000165e 0000165e: 1a 60          str r2, [r3]
00001660 00001660: 38 bd          pop {r3, r4, r5, pc}
00001662 00001662: 10 f0 8b fd    bl #0x1217c
00001666 00001666: 05 46          mov r5, r0
00001668 00001668: 00 28          cmp r0, #0
0000166a 0000166a: df d1          bne #0x162c
0000166c 0000166c: 07 f0 92 fb    bl #0x8d94
00001670 00001670: 04 46          mov r4, r0
00001672 00001672: 20 48          ldr r0, [pc, #0x80]
00001674 00001674: 78 44          add r0, pc
00001676 00001676: 1a f0 6d f9    bl #0x1b954
0000167a 0000167a: 1f 48          ldr r0, [pc, #0x7c]
0000167c 0000167c: 29 46          mov r1, r5
0000167e 0000167e: 78 44          add r0, pc
00001680 00001680: 1a f0 68 f9    bl #0x1b954
00001684 00001684: 1d 48          ldr r0, [pc, #0x74]
00001686 00001686: 29 46          mov r1, r5
00001688 00001688: 78 44          add r0, pc
0000168a 0000168a: 1a f0 63 f9    bl #0x1b954
0000168e 0000168e: 20 46          mov r0, r4
00001690 00001690: 07 f0 80 fb    bl #0x8d94
00001694 00001694: 31 28          cmp r0, #0x31
00001696 00001696: fa d9          bls #0x168e
00001698 00001698: 15 f0 6e f9    bl #0x16978
0000169c 0000169c: 00 28          cmp r0, #0
0000169e 0000169e: 1c d1          bne #0x16da
000016a0 000016a0: 17 48          ldr r0, [pc, #0x5c]
000016a2 000016a2: 78 44          add r0, pc
000016a4 000016a4: bd e8 38 40    pop.w {r3, r4, r5, lr}
000016a8 000016a8: 1a f0 54 b9    b.w #0x1b954
000016ac 000016ac: 5b 6d          ldr r3, [r3, #0x54]
000016ae 000016ae: 01 2b          cmp r3, #1
000016b0 000016b0: cd d1          bne #0x164e
000016b2 000016b2: 14 48          ldr r0, [pc, #0x50]
000016b4 000016b4: 14 49          ldr r1, [pc, #0x50]
000016b6 000016b6: 78 44          add r0, pc
000016b8 000016b8: 79 44          add r1, pc
```

#### MT65XX_BOOT_MENU_KEY literal@0x1684 base=0x0 (arm)

```asm
00001604 00001604: 06 d0 06 2b    blhs #0x1b5624
00001608 00001608: 03 d0 04 3b    bllo #0x13561c
0000160c 0000160c: 58 42 58 41    cmpmi r8, r8, asr r2
00001610 00001610: 70 47 01 20    andhs r4, r1, r0, ror r7
00001614 00001614: 70 47 00 bf    svclt #0x4770
00001618 00001618: fc 9a 03 00    strdeq sb, sl, [r3], -ip
0000161c 0000161c: 58 01 00 00    andeq r0, r0, r8, asr r1
00001620 00001620: 38 b5 31 4c    ldcmi p5, c11, [r1], #-0xe0
```

#### MT65XX_BOOT_MENU_KEY literal@0x1684 base=0x0 (thumb)

```asm
00001604 00001604: 06 d0          beq #0x1614
00001606 00001606: 06 2b          cmp r3, #6
00001608 00001608: 03 d0          beq #0x1612
0000160a 0000160a: 04 3b          subs r3, #4
0000160c 0000160c: 58 42          rsbs r0, r3, #0
0000160e 0000160e: 58 41          adcs r0, r3
00001610 00001610: 70 47          bx lr
00001612 00001612: 01 20          movs r0, #1
00001614 00001614: 70 47          bx lr
00001616 00001616: 00 bf          nop
00001618 00001618: fc 9a          ldr r2, [sp, #0x3f0]
0000161a 0000161a: 03 00          movs r3, r0
0000161c 0000161c: 58 01          lsls r0, r3, #5
0000161e 0000161e: 00 00          movs r0, r0
00001620 00001620: 38 b5          push {r3, r4, r5, lr}
00001622 00001622: 31 4c          ldr r4, [pc, #0xc4]
00001624 00001624: 7c 44          add r4, pc
00001626 00001626: 10 f0 3b f9    bl #0x118a0
0000162a 0000162a: 00 b1          cbz r0, #0x162e
0000162c 0000162c: 38 bd          pop {r3, r4, r5, pc}
0000162e 0000162e: 19 f0 d7 fa    bl #0x1abe0
00001632 00001632: 05 46          mov r5, r0
00001634 00001634: 00 28          cmp r0, #0
00001636 00001636: f9 d1          bne #0x162c
00001638 00001638: 07 f0 96 fd    bl #0x9168
0000163c 0000163c: 00 28          cmp r0, #0
0000163e 0000163e: 3f d1          bne #0x16c0
00001640 00001640: 2a 4b          ldr r3, [pc, #0xa8]
00001642 00001642: e3 58          ldr r3, [r4, r3]
00001644 00001644: 1b 68          ldr r3, [r3]
00001646 00001646: 1a 6d          ldr r2, [r3, #0x50]
00001648 00001648: b2 f1 4c 3f    cmp.w r2, #0x4c4c4c4c
0000164c 0000164c: 2e d0          beq #0x16ac
0000164e 0000164e: 08 f0 87 ff    bl #0xa560
00001652 00001652: 07 f0 91 fd    bl #0x9178
00001656 00001656: 20 b1          cbz r0, #0x1662
00001658 00001658: 25 4b          ldr r3, [pc, #0x94]
0000165a 0000165a: 02 22          movs r2, #2
0000165c 0000165c: e3 58          ldr r3, [r4, r3]
0000165e 0000165e: 1a 60          str r2, [r3]
00001660 00001660: 38 bd          pop {r3, r4, r5, pc}
00001662 00001662: 10 f0 8b fd    bl #0x1217c
00001666 00001666: 05 46          mov r5, r0
00001668 00001668: 00 28          cmp r0, #0
0000166a 0000166a: df d1          bne #0x162c
0000166c 0000166c: 07 f0 92 fb    bl #0x8d94
00001670 00001670: 04 46          mov r4, r0
00001672 00001672: 20 48          ldr r0, [pc, #0x80]
00001674 00001674: 78 44          add r0, pc
00001676 00001676: 1a f0 6d f9    bl #0x1b954
0000167a 0000167a: 1f 48          ldr r0, [pc, #0x7c]
0000167c 0000167c: 29 46          mov r1, r5
0000167e 0000167e: 78 44          add r0, pc
00001680 00001680: 1a f0 68 f9    bl #0x1b954
00001684 00001684: 1d 48          ldr r0, [pc, #0x74]
00001686 00001686: 29 46          mov r1, r5
00001688 00001688: 78 44          add r0, pc
0000168a 0000168a: 1a f0 63 f9    bl #0x1b954
0000168e 0000168e: 20 46          mov r0, r4
00001690 00001690: 07 f0 80 fb    bl #0x8d94
00001694 00001694: 31 28          cmp r0, #0x31
00001696 00001696: fa d9          bls #0x168e
00001698 00001698: 15 f0 6e f9    bl #0x16978
0000169c 0000169c: 00 28          cmp r0, #0
0000169e 0000169e: 1c d1          bne #0x16da
000016a0 000016a0: 17 48          ldr r0, [pc, #0x5c]
000016a2 000016a2: 78 44          add r0, pc
000016a4 000016a4: bd e8 38 40    pop.w {r3, r4, r5, lr}
000016a8 000016a8: 1a f0 54 b9    b.w #0x1b954
000016ac 000016ac: 5b 6d          ldr r3, [r3, #0x54]
000016ae 000016ae: 01 2b          cmp r3, #1
000016b0 000016b0: cd d1          bne #0x164e
000016b2 000016b2: 14 48          ldr r0, [pc, #0x50]
000016b4 000016b4: 14 49          ldr r1, [pc, #0x50]
000016b6 000016b6: 78 44          add r0, pc
000016b8 000016b8: 79 44          add r1, pc
000016ba 000016ba: 1a f0 4b f9    bl #0x1b954
000016be 000016be: c6 e7          b #0x164e
000016c0 000016c0: 12 48          ldr r0, [pc, #0x48]
000016c2 000016c2: 78 44          add r0, pc
```

#### [FACTORY] literal@0x16b4 base=0x0 (arm)

```asm
00001634 00001634: 00 28 f9 d1    mvnsle r2, r0, lsl #16
00001638 00001638: 07 f0 96 fd    ldc2 p0, c15, [r6, #0x1c]
0000163c 0000163c: 00 28 3f d1    teqle pc, r0, lsl #16
00001640 00001640: 2a 4b e3 58    stmpl r3!, {r1, r3, r5, r8, sb, fp, lr} ^
00001644 00001644: 1b 68 1a 6d    ldcvs p8, c6, [sl, #-0x6c]
00001648 00001648: b2 f1 4c 3f    svclo #0x4cf1b2
```

#### [FACTORY] literal@0x16b4 base=0x0 (thumb)

```asm
00001634 00001634: 00 28          cmp r0, #0
00001636 00001636: f9 d1          bne #0x162c
00001638 00001638: 07 f0 96 fd    bl #0x9168
0000163c 0000163c: 00 28          cmp r0, #0
0000163e 0000163e: 3f d1          bne #0x16c0
00001640 00001640: 2a 4b          ldr r3, [pc, #0xa8]
00001642 00001642: e3 58          ldr r3, [r4, r3]
00001644 00001644: 1b 68          ldr r3, [r3]
00001646 00001646: 1a 6d          ldr r2, [r3, #0x50]
00001648 00001648: b2 f1 4c 3f    cmp.w r2, #0x4c4c4c4c
0000164c 0000164c: 2e d0          beq #0x16ac
0000164e 0000164e: 08 f0 87 ff    bl #0xa560
00001652 00001652: 07 f0 91 fd    bl #0x9178
00001656 00001656: 20 b1          cbz r0, #0x1662
00001658 00001658: 25 4b          ldr r3, [pc, #0x94]
0000165a 0000165a: 02 22          movs r2, #2
0000165c 0000165c: e3 58          ldr r3, [r4, r3]
0000165e 0000165e: 1a 60          str r2, [r3]
00001660 00001660: 38 bd          pop {r3, r4, r5, pc}
00001662 00001662: 10 f0 8b fd    bl #0x1217c
00001666 00001666: 05 46          mov r5, r0
00001668 00001668: 00 28          cmp r0, #0
0000166a 0000166a: df d1          bne #0x162c
0000166c 0000166c: 07 f0 92 fb    bl #0x8d94
00001670 00001670: 04 46          mov r4, r0
00001672 00001672: 20 48          ldr r0, [pc, #0x80]
00001674 00001674: 78 44          add r0, pc
00001676 00001676: 1a f0 6d f9    bl #0x1b954
0000167a 0000167a: 1f 48          ldr r0, [pc, #0x7c]
0000167c 0000167c: 29 46          mov r1, r5
0000167e 0000167e: 78 44          add r0, pc
00001680 00001680: 1a f0 68 f9    bl #0x1b954
00001684 00001684: 1d 48          ldr r0, [pc, #0x74]
00001686 00001686: 29 46          mov r1, r5
00001688 00001688: 78 44          add r0, pc
0000168a 0000168a: 1a f0 63 f9    bl #0x1b954
0000168e 0000168e: 20 46          mov r0, r4
00001690 00001690: 07 f0 80 fb    bl #0x8d94
00001694 00001694: 31 28          cmp r0, #0x31
00001696 00001696: fa d9          bls #0x168e
00001698 00001698: 15 f0 6e f9    bl #0x16978
0000169c 0000169c: 00 28          cmp r0, #0
0000169e 0000169e: 1c d1          bne #0x16da
000016a0 000016a0: 17 48          ldr r0, [pc, #0x5c]
000016a2 000016a2: 78 44          add r0, pc
000016a4 000016a4: bd e8 38 40    pop.w {r3, r4, r5, lr}
000016a8 000016a8: 1a f0 54 b9    b.w #0x1b954
000016ac 000016ac: 5b 6d          ldr r3, [r3, #0x54]
000016ae 000016ae: 01 2b          cmp r3, #1
000016b0 000016b0: cd d1          bne #0x164e
000016b2 000016b2: 14 48          ldr r0, [pc, #0x50]
000016b4 000016b4: 14 49          ldr r1, [pc, #0x50]
000016b6 000016b6: 78 44          add r0, pc
000016b8 000016b8: 79 44          add r1, pc
000016ba 000016ba: 1a f0 4b f9    bl #0x1b954
000016be 000016be: c6 e7          b #0x164e
000016c0 000016c0: 12 48          ldr r0, [pc, #0x48]
000016c2 000016c2: 78 44          add r0, pc
000016c4 000016c4: 1a f0 46 f9    bl #0x1b954
000016c8 000016c8: 09 4b          ldr r3, [pc, #0x24]
000016ca 000016ca: 63 22          movs r2, #0x63
000016cc 000016cc: 28 46          mov r0, r5
000016ce 000016ce: e3 58          ldr r3, [r4, r3]
000016d0 000016d0: 1a 60          str r2, [r3]
000016d2 000016d2: bd e8 38 40    pop.w {r3, r4, r5, lr}
000016d6 000016d6: 07 f0 2b bd    b.w #0x9130
000016da 000016da: 0d 48          ldr r0, [pc, #0x34]
000016dc 000016dc: 78 44          add r0, pc
000016de 000016de: bd e8 38 40    pop.w {r3, r4, r5, lr}
000016e2 000016e2: 1a f0 37 b9    b.w #0x1b954
000016e6 000016e6: 00 bf          nop
000016e8 000016e8: d0 9a          ldr r2, [sp, #0x340]
000016ea 000016ea: 03 00          movs r3, r0
000016ec 000016ec: 80 01          lsls r0, r0, #6
000016ee 000016ee: 00 00          movs r0, r0
000016f0 000016f0: 58 01          lsls r0, r3, #5
000016f2 000016f2: 00 00          movs r0, r0
000016f4 000016f4: 78 71          strb r0, [r7, #5]
000016f6 000016f6: 02 00          movs r2, r0
000016f8 000016f8: 7a 71          strb r2, [r7, #5]
```

#### => FASTBOOT mode literal@0x4b0 base=0x0 (arm)

```asm
00000430 00000430: d1 60 15 61    ldrsbvs r6, [r5, -r1]
00000434 00000434: 54 61 f8 bd    ldcllt p1, c6, [r8, #0x150]!
```

#### => FASTBOOT mode literal@0x4b0 base=0x0 (thumb)

```asm
00000430 00000430: d1 60          str r1, [r2, #0xc]
00000432 00000432: 15 61          str r5, [r2, #0x10]
00000434 00000434: 54 61          str r4, [r2, #0x14]
00000436 00000436: f8 bd          pop {r3, r4, r5, r6, r7, pc}
00000438 00000438: 1a 68          ldr r2, [r3]
0000043a 0000043a: 4f f0 00 41    mov.w r1, #-0x80000000
0000043e 0000043e: 09 4b          ldr r3, [pc, #0x24]
00000440 00000440: 00 20          movs r0, #0
00000442 00000442: e3 58          ldr r3, [r4, r3]
00000444 00000444: 83 e8 06 00    stm.w r3, {r1, r2}
00000448 00000448: f8 bd          pop {r3, r4, r5, r6, r7, pc}
0000044a 0000044a: 00 bf          nop
0000044c 0000044c: 78 ad          add r5, sp, #0x1e0
0000044e 0000044e: 03 00          movs r3, r0
00000450 00000450: 80 01          lsls r0, r0, #6
00000452 00000452: 00 00          movs r0, r0
00000454 00000454: 78 00          lsls r0, r7, #1
00000456 00000456: 00 00          movs r0, r0
00000458 00000458: 78 01          lsls r0, r7, #5
0000045a 0000045a: 00 00          movs r0, r0
0000045c 0000045c: f0 00          lsls r0, r6, #3
0000045e 0000045e: 00 00          movs r0, r0
00000460 00000460: b8 01          lsls r0, r7, #6
00000462 00000462: 00 00          movs r0, r0
00000464 00000464: 38 00          movs r0, r7
00000466 00000466: 00 00          movs r0, r0
00000468 00000468: 0a 4a          ldr r2, [pc, #0x28]
0000046a 0000046a: 00 20          movs r0, #0
0000046c 0000046c: 0a 4b          ldr r3, [pc, #0x28]
0000046e 0000046e: 10 b4          push {r4}
00000470 00000470: 7a 44          add r2, pc
00000472 00000472: d3 58          ldr r3, [r2, r3]
00000474 00000474: 1c 68          ldr r4, [r3]
00000476 00000476: 00 2c          cmp r4, #0
00000478 00000478: 0a dd          ble #0x490
0000047a 0000047a: 08 49          ldr r1, [pc, #0x20]
0000047c 0000047c: 00 23          movs r3, #0
0000047e 0000047e: e4 00          lsls r4, r4, #3
00000480 00000480: 18 46          mov r0, r3
00000482 00000482: 51 58          ldr r1, [r2, r1]
00000484 00000484: ca 18          adds r2, r1, r3
00000486 00000486: 08 33          adds r3, #8
00000488 00000488: 52 68          ldr r2, [r2, #4]
0000048a 0000048a: a3 42          cmp r3, r4
0000048c 0000048c: 10 44          add r0, r2
0000048e 0000048e: f9 d1          bne #0x484
00000490 00000490: 10 bc          pop {r4}
00000492 00000492: 70 47          bx lr
00000494 00000494: 84 ac          add r4, sp, #0x210
00000496 00000496: 03 00          movs r3, r0
00000498 00000498: f0 00          lsls r0, r6, #3
0000049a 0000049a: 00 00          movs r0, r0
0000049c 0000049c: 38 00          movs r0, r7
0000049e 0000049e: 00 00          movs r0, r0
000004a0 000004a0: 05 4b          ldr r3, [pc, #0x14]
000004a2 000004a2: 06 4a          ldr r2, [pc, #0x18]
000004a4 000004a4: 7b 44          add r3, pc
000004a6 000004a6: 9b 58          ldr r3, [r3, r2]
000004a8 000004a8: 1b 68          ldr r3, [r3]
000004aa 000004aa: 63 2b          cmp r3, #0x63
000004ac 000004ac: 00 d0          beq #0x4b0
000004ae 000004ae: 70 47          bx lr
000004b0 000004b0: 03 48          ldr r0, [pc, #0xc]
000004b2 000004b2: 78 44          add r0, pc
000004b4 000004b4: 1a f0 2a be    b.w #0x1b10c
000004b8 000004b8: 50 ac          add r4, sp, #0x140
000004ba 000004ba: 03 00          movs r3, r0
000004bc 000004bc: 58 01          lsls r0, r3, #5
000004be 000004be: 00 00          movs r0, r0
000004c0 000004c0: 6a 7e          ldrb r2, [r5, #0x19]
000004c2 000004c2: 02 00          movs r2, r0
000004c4 000004c4: 70 b5          push {r4, r5, r6, lr}
000004c6 000004c6: ff f7 55 ff    bl #0x374
000004ca 000004ca: ff f7 cd ff    bl #0x468
000004ce 000004ce: 09 4b          ldr r3, [pc, #0x24]
000004d0 000004d0: 05 46          mov r5, r0
000004d2 000004d2: 7b 44          add r3, pc
000004d4 000004d4: 68 b1          cbz r0, #0x4f2
000004d6 000004d6: 08 4a          ldr r2, [pc, #0x20]
000004d8 000004d8: 00 24          movs r4, #0
```

#### => FASTBOOT mode literal@0x4b0 base=0x81e00000 (arm)

```asm
00000430 81e00430: d1 60 15 61    ldrsbvs r6, [r5, -r1]
00000434 81e00434: 54 61 f8 bd    ldcllt p1, c6, [r8, #0x150]!
```

#### => FASTBOOT mode literal@0x4b0 base=0x81e00000 (thumb)

```asm
00000430 81e00430: d1 60          str r1, [r2, #0xc]
00000432 81e00432: 15 61          str r5, [r2, #0x10]
00000434 81e00434: 54 61          str r4, [r2, #0x14]
00000436 81e00436: f8 bd          pop {r3, r4, r5, r6, r7, pc}
00000438 81e00438: 1a 68          ldr r2, [r3]
0000043a 81e0043a: 4f f0 00 41    mov.w r1, #-0x80000000
0000043e 81e0043e: 09 4b          ldr r3, [pc, #0x24]
00000440 81e00440: 00 20          movs r0, #0
00000442 81e00442: e3 58          ldr r3, [r4, r3]
00000444 81e00444: 83 e8 06 00    stm.w r3, {r1, r2}
00000448 81e00448: f8 bd          pop {r3, r4, r5, r6, r7, pc}
0000044a 81e0044a: 00 bf          nop
0000044c 81e0044c: 78 ad          add r5, sp, #0x1e0
0000044e 81e0044e: 03 00          movs r3, r0
00000450 81e00450: 80 01          lsls r0, r0, #6
00000452 81e00452: 00 00          movs r0, r0
00000454 81e00454: 78 00          lsls r0, r7, #1
00000456 81e00456: 00 00          movs r0, r0
00000458 81e00458: 78 01          lsls r0, r7, #5
0000045a 81e0045a: 00 00          movs r0, r0
0000045c 81e0045c: f0 00          lsls r0, r6, #3
0000045e 81e0045e: 00 00          movs r0, r0
00000460 81e00460: b8 01          lsls r0, r7, #6
00000462 81e00462: 00 00          movs r0, r0
00000464 81e00464: 38 00          movs r0, r7
00000466 81e00466: 00 00          movs r0, r0
00000468 81e00468: 0a 4a          ldr r2, [pc, #0x28]
0000046a 81e0046a: 00 20          movs r0, #0
0000046c 81e0046c: 0a 4b          ldr r3, [pc, #0x28]
0000046e 81e0046e: 10 b4          push {r4}
00000470 81e00470: 7a 44          add r2, pc
00000472 81e00472: d3 58          ldr r3, [r2, r3]
00000474 81e00474: 1c 68          ldr r4, [r3]
00000476 81e00476: 00 2c          cmp r4, #0
00000478 81e00478: 0a dd          ble #0x81e00490
0000047a 81e0047a: 08 49          ldr r1, [pc, #0x20]
0000047c 81e0047c: 00 23          movs r3, #0
0000047e 81e0047e: e4 00          lsls r4, r4, #3
00000480 81e00480: 18 46          mov r0, r3
00000482 81e00482: 51 58          ldr r1, [r2, r1]
00000484 81e00484: ca 18          adds r2, r1, r3
00000486 81e00486: 08 33          adds r3, #8
00000488 81e00488: 52 68          ldr r2, [r2, #4]
0000048a 81e0048a: a3 42          cmp r3, r4
0000048c 81e0048c: 10 44          add r0, r2
0000048e 81e0048e: f9 d1          bne #0x81e00484
00000490 81e00490: 10 bc          pop {r4}
00000492 81e00492: 70 47          bx lr
00000494 81e00494: 84 ac          add r4, sp, #0x210
00000496 81e00496: 03 00          movs r3, r0
00000498 81e00498: f0 00          lsls r0, r6, #3
0000049a 81e0049a: 00 00          movs r0, r0
0000049c 81e0049c: 38 00          movs r0, r7
0000049e 81e0049e: 00 00          movs r0, r0
000004a0 81e004a0: 05 4b          ldr r3, [pc, #0x14]
000004a2 81e004a2: 06 4a          ldr r2, [pc, #0x18]
000004a4 81e004a4: 7b 44          add r3, pc
000004a6 81e004a6: 9b 58          ldr r3, [r3, r2]
000004a8 81e004a8: 1b 68          ldr r3, [r3]
000004aa 81e004aa: 63 2b          cmp r3, #0x63
000004ac 81e004ac: 00 d0          beq #0x81e004b0
000004ae 81e004ae: 70 47          bx lr
000004b0 81e004b0: 03 48          ldr r0, [pc, #0xc]
000004b2 81e004b2: 78 44          add r0, pc
000004b4 81e004b4: 1a f0 2a be    b.w #0x81e1b10c
000004b8 81e004b8: 50 ac          add r4, sp, #0x140
000004ba 81e004ba: 03 00          movs r3, r0
000004bc 81e004bc: 58 01          lsls r0, r3, #5
000004be 81e004be: 00 00          movs r0, r0
000004c0 81e004c0: 6a 7e          ldrb r2, [r5, #0x19]
000004c2 81e004c2: 02 00          movs r2, r0
000004c4 81e004c4: 70 b5          push {r4, r5, r6, lr}
000004c6 81e004c6: ff f7 55 ff    bl #0x81e00374
000004ca 81e004ca: ff f7 cd ff    bl #0x81e00468
000004ce 81e004ce: 09 4b          ldr r3, [pc, #0x24]
000004d0 81e004d0: 05 46          mov r5, r0
000004d2 81e004d2: 7b 44          add r3, pc
000004d4 81e004d4: 68 b1          cbz r0, #0x81e004f2
000004d6 81e004d6: 08 4a          ldr r2, [pc, #0x20]
000004d8 81e004d8: 00 24          movs r4, #0
```

#### => FASTBOOT mode literal@0x4b0 base=0x80000000 (arm)

```asm
00000430 80000430: d1 60 15 61    ldrsbvs r6, [r5, -r1]
00000434 80000434: 54 61 f8 bd    ldcllt p1, c6, [r8, #0x150]!
```

#### => FASTBOOT mode literal@0x4b0 base=0x80000000 (thumb)

```asm
00000430 80000430: d1 60          str r1, [r2, #0xc]
00000432 80000432: 15 61          str r5, [r2, #0x10]
00000434 80000434: 54 61          str r4, [r2, #0x14]
00000436 80000436: f8 bd          pop {r3, r4, r5, r6, r7, pc}
00000438 80000438: 1a 68          ldr r2, [r3]
0000043a 8000043a: 4f f0 00 41    mov.w r1, #-0x80000000
0000043e 8000043e: 09 4b          ldr r3, [pc, #0x24]
00000440 80000440: 00 20          movs r0, #0
00000442 80000442: e3 58          ldr r3, [r4, r3]
00000444 80000444: 83 e8 06 00    stm.w r3, {r1, r2}
00000448 80000448: f8 bd          pop {r3, r4, r5, r6, r7, pc}
0000044a 8000044a: 00 bf          nop
0000044c 8000044c: 78 ad          add r5, sp, #0x1e0
0000044e 8000044e: 03 00          movs r3, r0
00000450 80000450: 80 01          lsls r0, r0, #6
00000452 80000452: 00 00          movs r0, r0
00000454 80000454: 78 00          lsls r0, r7, #1
00000456 80000456: 00 00          movs r0, r0
00000458 80000458: 78 01          lsls r0, r7, #5
0000045a 8000045a: 00 00          movs r0, r0
0000045c 8000045c: f0 00          lsls r0, r6, #3
0000045e 8000045e: 00 00          movs r0, r0
00000460 80000460: b8 01          lsls r0, r7, #6
00000462 80000462: 00 00          movs r0, r0
00000464 80000464: 38 00          movs r0, r7
00000466 80000466: 00 00          movs r0, r0
00000468 80000468: 0a 4a          ldr r2, [pc, #0x28]
0000046a 8000046a: 00 20          movs r0, #0
0000046c 8000046c: 0a 4b          ldr r3, [pc, #0x28]
0000046e 8000046e: 10 b4          push {r4}
00000470 80000470: 7a 44          add r2, pc
00000472 80000472: d3 58          ldr r3, [r2, r3]
00000474 80000474: 1c 68          ldr r4, [r3]
00000476 80000476: 00 2c          cmp r4, #0
00000478 80000478: 0a dd          ble #0x80000490
0000047a 8000047a: 08 49          ldr r1, [pc, #0x20]
0000047c 8000047c: 00 23          movs r3, #0
0000047e 8000047e: e4 00          lsls r4, r4, #3
00000480 80000480: 18 46          mov r0, r3
00000482 80000482: 51 58          ldr r1, [r2, r1]
00000484 80000484: ca 18          adds r2, r1, r3
00000486 80000486: 08 33          adds r3, #8
00000488 80000488: 52 68          ldr r2, [r2, #4]
0000048a 8000048a: a3 42          cmp r3, r4
0000048c 8000048c: 10 44          add r0, r2
0000048e 8000048e: f9 d1          bne #0x80000484
00000490 80000490: 10 bc          pop {r4}
00000492 80000492: 70 47          bx lr
00000494 80000494: 84 ac          add r4, sp, #0x210
00000496 80000496: 03 00          movs r3, r0
00000498 80000498: f0 00          lsls r0, r6, #3
0000049a 8000049a: 00 00          movs r0, r0
0000049c 8000049c: 38 00          movs r0, r7
0000049e 8000049e: 00 00          movs r0, r0
000004a0 800004a0: 05 4b          ldr r3, [pc, #0x14]
000004a2 800004a2: 06 4a          ldr r2, [pc, #0x18]
000004a4 800004a4: 7b 44          add r3, pc
000004a6 800004a6: 9b 58          ldr r3, [r3, r2]
000004a8 800004a8: 1b 68          ldr r3, [r3]
000004aa 800004aa: 63 2b          cmp r3, #0x63
000004ac 800004ac: 00 d0          beq #0x800004b0
000004ae 800004ae: 70 47          bx lr
000004b0 800004b0: 03 48          ldr r0, [pc, #0xc]
000004b2 800004b2: 78 44          add r0, pc
000004b4 800004b4: 1a f0 2a be    b.w #0x8001b10c
000004b8 800004b8: 50 ac          add r4, sp, #0x140
000004ba 800004ba: 03 00          movs r3, r0
000004bc 800004bc: 58 01          lsls r0, r3, #5
000004be 800004be: 00 00          movs r0, r0
000004c0 800004c0: 6a 7e          ldrb r2, [r5, #0x19]
000004c2 800004c2: 02 00          movs r2, r0
000004c4 800004c4: 70 b5          push {r4, r5, r6, lr}
000004c6 800004c6: ff f7 55 ff    bl #0x80000374
000004ca 800004ca: ff f7 cd ff    bl #0x80000468
000004ce 800004ce: 09 4b          ldr r3, [pc, #0x24]
000004d0 800004d0: 05 46          mov r5, r0
000004d2 800004d2: 7b 44          add r3, pc
000004d4 800004d4: 68 b1          cbz r0, #0x800004f2
000004d6 800004d6: 08 4a          ldr r2, [pc, #0x20]
000004d8 800004d8: 00 24          movs r4, #0
```

#### => FASTBOOT mode literal@0x4b0 base=0x81f00000 (arm)

```asm
00000430 81f00430: d1 60 15 61    ldrsbvs r6, [r5, -r1]
00000434 81f00434: 54 61 f8 bd    ldcllt p1, c6, [r8, #0x150]!
```

#### => FASTBOOT mode literal@0x4b0 base=0x81f00000 (thumb)

```asm
00000430 81f00430: d1 60          str r1, [r2, #0xc]
00000432 81f00432: 15 61          str r5, [r2, #0x10]
00000434 81f00434: 54 61          str r4, [r2, #0x14]
00000436 81f00436: f8 bd          pop {r3, r4, r5, r6, r7, pc}
00000438 81f00438: 1a 68          ldr r2, [r3]
0000043a 81f0043a: 4f f0 00 41    mov.w r1, #-0x80000000
0000043e 81f0043e: 09 4b          ldr r3, [pc, #0x24]
00000440 81f00440: 00 20          movs r0, #0
00000442 81f00442: e3 58          ldr r3, [r4, r3]
00000444 81f00444: 83 e8 06 00    stm.w r3, {r1, r2}
00000448 81f00448: f8 bd          pop {r3, r4, r5, r6, r7, pc}
0000044a 81f0044a: 00 bf          nop
0000044c 81f0044c: 78 ad          add r5, sp, #0x1e0
0000044e 81f0044e: 03 00          movs r3, r0
00000450 81f00450: 80 01          lsls r0, r0, #6
00000452 81f00452: 00 00          movs r0, r0
00000454 81f00454: 78 00          lsls r0, r7, #1
00000456 81f00456: 00 00          movs r0, r0
00000458 81f00458: 78 01          lsls r0, r7, #5
0000045a 81f0045a: 00 00          movs r0, r0
0000045c 81f0045c: f0 00          lsls r0, r6, #3
0000045e 81f0045e: 00 00          movs r0, r0
00000460 81f00460: b8 01          lsls r0, r7, #6
00000462 81f00462: 00 00          movs r0, r0
00000464 81f00464: 38 00          movs r0, r7
00000466 81f00466: 00 00          movs r0, r0
00000468 81f00468: 0a 4a          ldr r2, [pc, #0x28]
0000046a 81f0046a: 00 20          movs r0, #0
0000046c 81f0046c: 0a 4b          ldr r3, [pc, #0x28]
0000046e 81f0046e: 10 b4          push {r4}
00000470 81f00470: 7a 44          add r2, pc
00000472 81f00472: d3 58          ldr r3, [r2, r3]
00000474 81f00474: 1c 68          ldr r4, [r3]
00000476 81f00476: 00 2c          cmp r4, #0
00000478 81f00478: 0a dd          ble #0x81f00490
0000047a 81f0047a: 08 49          ldr r1, [pc, #0x20]
0000047c 81f0047c: 00 23          movs r3, #0
0000047e 81f0047e: e4 00          lsls r4, r4, #3
00000480 81f00480: 18 46          mov r0, r3
00000482 81f00482: 51 58          ldr r1, [r2, r1]
00000484 81f00484: ca 18          adds r2, r1, r3
00000486 81f00486: 08 33          adds r3, #8
00000488 81f00488: 52 68          ldr r2, [r2, #4]
0000048a 81f0048a: a3 42          cmp r3, r4
0000048c 81f0048c: 10 44          add r0, r2
0000048e 81f0048e: f9 d1          bne #0x81f00484
00000490 81f00490: 10 bc          pop {r4}
00000492 81f00492: 70 47          bx lr
00000494 81f00494: 84 ac          add r4, sp, #0x210
00000496 81f00496: 03 00          movs r3, r0
00000498 81f00498: f0 00          lsls r0, r6, #3
0000049a 81f0049a: 00 00          movs r0, r0
0000049c 81f0049c: 38 00          movs r0, r7
0000049e 81f0049e: 00 00          movs r0, r0
000004a0 81f004a0: 05 4b          ldr r3, [pc, #0x14]
000004a2 81f004a2: 06 4a          ldr r2, [pc, #0x18]
000004a4 81f004a4: 7b 44          add r3, pc
000004a6 81f004a6: 9b 58          ldr r3, [r3, r2]
000004a8 81f004a8: 1b 68          ldr r3, [r3]
000004aa 81f004aa: 63 2b          cmp r3, #0x63
000004ac 81f004ac: 00 d0          beq #0x81f004b0
000004ae 81f004ae: 70 47          bx lr
000004b0 81f004b0: 03 48          ldr r0, [pc, #0xc]
000004b2 81f004b2: 78 44          add r0, pc
000004b4 81f004b4: 1a f0 2a be    b.w #0x81f1b10c
000004b8 81f004b8: 50 ac          add r4, sp, #0x140
000004ba 81f004ba: 03 00          movs r3, r0
000004bc 81f004bc: 58 01          lsls r0, r3, #5
000004be 81f004be: 00 00          movs r0, r0
000004c0 81f004c0: 6a 7e          ldrb r2, [r5, #0x19]
000004c2 81f004c2: 02 00          movs r2, r0
000004c4 81f004c4: 70 b5          push {r4, r5, r6, lr}
000004c6 81f004c6: ff f7 55 ff    bl #0x81f00374
000004ca 81f004ca: ff f7 cd ff    bl #0x81f00468
000004ce 81f004ce: 09 4b          ldr r3, [pc, #0x24]
000004d0 81f004d0: 05 46          mov r5, r0
000004d2 81f004d2: 7b 44          add r3, pc
000004d4 81f004d4: 68 b1          cbz r0, #0x81f004f2
000004d6 81f004d6: 08 4a          ldr r2, [pc, #0x20]
000004d8 81f004d8: 00 24          movs r4, #0
```

#### => FASTBOOT mode literal@0x4b0 base=0x0 (arm)

```asm
00000430 00000430: d1 60 15 61    ldrsbvs r6, [r5, -r1]
00000434 00000434: 54 61 f8 bd    ldcllt p1, c6, [r8, #0x150]!
```

#### => FASTBOOT mode literal@0x4b0 base=0x0 (thumb)

```asm
00000430 00000430: d1 60          str r1, [r2, #0xc]
00000432 00000432: 15 61          str r5, [r2, #0x10]
00000434 00000434: 54 61          str r4, [r2, #0x14]
00000436 00000436: f8 bd          pop {r3, r4, r5, r6, r7, pc}
00000438 00000438: 1a 68          ldr r2, [r3]
0000043a 0000043a: 4f f0 00 41    mov.w r1, #-0x80000000
0000043e 0000043e: 09 4b          ldr r3, [pc, #0x24]
00000440 00000440: 00 20          movs r0, #0
00000442 00000442: e3 58          ldr r3, [r4, r3]
00000444 00000444: 83 e8 06 00    stm.w r3, {r1, r2}
00000448 00000448: f8 bd          pop {r3, r4, r5, r6, r7, pc}
0000044a 0000044a: 00 bf          nop
0000044c 0000044c: 78 ad          add r5, sp, #0x1e0
0000044e 0000044e: 03 00          movs r3, r0
00000450 00000450: 80 01          lsls r0, r0, #6
00000452 00000452: 00 00          movs r0, r0
00000454 00000454: 78 00          lsls r0, r7, #1
00000456 00000456: 00 00          movs r0, r0
00000458 00000458: 78 01          lsls r0, r7, #5
0000045a 0000045a: 00 00          movs r0, r0
0000045c 0000045c: f0 00          lsls r0, r6, #3
0000045e 0000045e: 00 00          movs r0, r0
00000460 00000460: b8 01          lsls r0, r7, #6
00000462 00000462: 00 00          movs r0, r0
00000464 00000464: 38 00          movs r0, r7
00000466 00000466: 00 00          movs r0, r0
00000468 00000468: 0a 4a          ldr r2, [pc, #0x28]
0000046a 0000046a: 00 20          movs r0, #0
0000046c 0000046c: 0a 4b          ldr r3, [pc, #0x28]
0000046e 0000046e: 10 b4          push {r4}
00000470 00000470: 7a 44          add r2, pc
00000472 00000472: d3 58          ldr r3, [r2, r3]
00000474 00000474: 1c 68          ldr r4, [r3]
00000476 00000476: 00 2c          cmp r4, #0
00000478 00000478: 0a dd          ble #0x490
0000047a 0000047a: 08 49          ldr r1, [pc, #0x20]
0000047c 0000047c: 00 23          movs r3, #0
0000047e 0000047e: e4 00          lsls r4, r4, #3
00000480 00000480: 18 46          mov r0, r3
00000482 00000482: 51 58          ldr r1, [r2, r1]
00000484 00000484: ca 18          adds r2, r1, r3
00000486 00000486: 08 33          adds r3, #8
00000488 00000488: 52 68          ldr r2, [r2, #4]
0000048a 0000048a: a3 42          cmp r3, r4
0000048c 0000048c: 10 44          add r0, r2
0000048e 0000048e: f9 d1          bne #0x484
00000490 00000490: 10 bc          pop {r4}
00000492 00000492: 70 47          bx lr
00000494 00000494: 84 ac          add r4, sp, #0x210
00000496 00000496: 03 00          movs r3, r0
00000498 00000498: f0 00          lsls r0, r6, #3
0000049a 0000049a: 00 00          movs r0, r0
0000049c 0000049c: 38 00          movs r0, r7
0000049e 0000049e: 00 00          movs r0, r0
000004a0 000004a0: 05 4b          ldr r3, [pc, #0x14]
000004a2 000004a2: 06 4a          ldr r2, [pc, #0x18]
000004a4 000004a4: 7b 44          add r3, pc
000004a6 000004a6: 9b 58          ldr r3, [r3, r2]
000004a8 000004a8: 1b 68          ldr r3, [r3]
000004aa 000004aa: 63 2b          cmp r3, #0x63
000004ac 000004ac: 00 d0          beq #0x4b0
000004ae 000004ae: 70 47          bx lr
000004b0 000004b0: 03 48          ldr r0, [pc, #0xc]
000004b2 000004b2: 78 44          add r0, pc
000004b4 000004b4: 1a f0 2a be    b.w #0x1b10c
000004b8 000004b8: 50 ac          add r4, sp, #0x140
000004ba 000004ba: 03 00          movs r3, r0
000004bc 000004bc: 58 01          lsls r0, r3, #5
000004be 000004be: 00 00          movs r0, r0
000004c0 000004c0: 6a 7e          ldrb r2, [r5, #0x19]
000004c2 000004c2: 02 00          movs r2, r0
000004c4 000004c4: 70 b5          push {r4, r5, r6, lr}
000004c6 000004c6: ff f7 55 ff    bl #0x374
000004ca 000004ca: ff f7 cd ff    bl #0x468
000004ce 000004ce: 09 4b          ldr r3, [pc, #0x24]
000004d0 000004d0: 05 46          mov r5, r0
000004d2 000004d2: 7b 44          add r3, pc
000004d4 000004d4: 68 b1          cbz r0, #0x4f2
000004d6 000004d6: 08 4a          ldr r2, [pc, #0x20]
000004d8 000004d8: 00 24          movs r4, #0
```

#### RECOVERY literal@0x1fee base=0x0 (arm)

```asm
00001f6e 00001f6e: 00 f0 d7 fc    ldc2l p0, c15, [r7], {0}
00001f72 00001f72: 00 28 57 d0    subsle r2, r7, r0, lsl #16
00001f76 00001f76: c3 68 21 46    strtmi r6, [r1], -r3, asr #17
00001f7a 00001f7a: 04 24 00 25    strhs r2, [r0, #-0x404]
```

#### RECOVERY literal@0x1fee base=0x0 (thumb)

```asm
00001f6e 00001f6e: 00 f0 d7 fc    bl #0x2920
00001f72 00001f72: 00 28          cmp r0, #0
00001f74 00001f74: 57 d0          beq #0x2026
00001f76 00001f76: c3 68          ldr r3, [r0, #0xc]
00001f78 00001f78: 21 46          mov r1, r4
00001f7a 00001f7a: 04 24          movs r4, #4
00001f7c 00001f7c: 00 25          movs r5, #0
00001f7e 00001f7e: 2e 48          ldr r0, [pc, #0xb8]
00001f80 00001f80: a8 f5 00 78    sub.w r8, r8, #0x200
00001f84 00001f84: e4 18          adds r4, r4, r3
00001f86 00001f86: 2d 4b          ldr r3, [pc, #0xb4]
00001f88 00001f88: 45 f1 00 05    adc r5, r5, #0
00001f8c 00001f8c: 4f ea 44 29    lsl.w sb, r4, #9
00001f90 00001f90: 6d 02          lsls r5, r5, #9
00001f92 00001f92: 78 44          add r0, pc
00001f94 00001f94: 56 f8 03 a0    ldr.w sl, [r6, r3]
00001f98 00001f98: 45 ea d4 55    orr.w r5, r5, r4, lsr #23
00001f9c 00001f9c: da f8 00 20    ldr.w r2, [sl]
00001fa0 00001fa0: 19 f0 d8 fc    bl #0x1b954
00001fa4 00001fa4: 26 48          ldr r0, [pc, #0x98]
00001fa6 00001fa6: 4a 46          mov r2, sb
00001fa8 00001fa8: 2b 46          mov r3, r5
00001faa 00001faa: 78 44          add r0, pc
00001fac 00001fac: 19 f0 d2 fc    bl #0x1b954
00001fb0 00001fb0: 24 48          ldr r0, [pc, #0x90]
00001fb2 00001fb2: 41 46          mov r1, r8
00001fb4 00001fb4: 78 44          add r0, pc
00001fb6 00001fb6: 19 f0 cd fc    bl #0x1b954
00001fba 00001fba: da f8 00 10    ldr.w r1, [sl]
00001fbe 00001fbe: 4a 46          mov r2, sb
00001fc0 00001fc0: cd f8 00 80    str.w r8, [sp]
00001fc4 00001fc4: 2b 46          mov r3, r5
00001fc6 00001fc6: 38 46          mov r0, r7
00001fc8 00001fc8: 01 91          str r1, [sp, #4]
00001fca 00001fca: 39 69          ldr r1, [r7, #0x10]
00001fcc 00001fcc: 88 47          blx r1
00001fce 00001fce: 1e 4b          ldr r3, [pc, #0x78]
00001fd0 00001fd0: 04 46          mov r4, r0
00001fd2 00001fd2: 1e 48          ldr r0, [pc, #0x78]
00001fd4 00001fd4: f3 58          ldr r3, [r6, r3]
00001fd6 00001fd6: 78 44          add r0, pc
00001fd8 00001fd8: 19 68          ldr r1, [r3]
00001fda 00001fda: a1 f5 00 71    sub.w r1, r1, #0x200
00001fde 00001fde: ff f7 61 fc    bl #0x18a4
00001fe2 00001fe2: 1b 4b          ldr r3, [pc, #0x6c]
00001fe4 00001fe4: f3 58          ldr r3, [r6, r3]
00001fe6 00001fe6: 18 60          str r0, [r3]
00001fe8 00001fe8: 01 30          adds r0, #1
00001fea 00001fea: 0f d0          beq #0x200c
00001fec 00001fec: 19 4b          ldr r3, [pc, #0x64]
00001fee 00001fee: 1a 48          ldr r0, [pc, #0x68]
00001ff0 00001ff0: f3 58          ldr r3, [r6, r3]
00001ff2 00001ff2: 78 44          add r0, pc
00001ff4 00001ff4: 19 68          ldr r1, [r3]
00001ff6 00001ff6: a1 f5 00 71    sub.w r1, r1, #0x200
00001ffa 00001ffa: ff f7 53 fc    bl #0x18a4
00001ffe 00001ffe: 17 4b          ldr r3, [pc, #0x5c]
00002000 00002000: f3 58          ldr r3, [r6, r3]
00002002 00002002: 18 60          str r0, [r3]
00002004 00002004: 01 30          adds r0, #1
00002006 00002006: 01 d0          beq #0x200c
00002008 00002008: 00 2c          cmp r4, #0
0000200a 0000200a: 01 da          bge #0x2010
0000200c 0000200c: 6f f0 04 04    mvn r4, #4
00002010 00002010: 20 46          mov r0, r4
00002012 00002012: 02 b0          add sp, #8
00002014 00002014: bd e8 f0 87    pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
00002018 00002018: 11 48          ldr r0, [pc, #0x44]
0000201a 0000201a: 6f f0 12 04    mvn r4, #0x12
0000201e 0000201e: 78 44          add r0, pc
00002020 00002020: 19 f0 98 fc    bl #0x1b954
00002024 00002024: f4 e7          b #0x2010
00002026 00002026: 0f 48          ldr r0, [pc, #0x3c]
00002028 00002028: 6f f0 01 04    mvn r4, #1
0000202c 0000202c: 78 44          add r0, pc
0000202e 0000202e: 19 f0 91 fc    bl #0x1b954
00002032 00002032: ed e7          b #0x2010
00002034 00002034: 90 91          str r1, [sp, #0x240]
00002036 00002036: 03 00          movs r3, r0
00002038 00002038: b6 70          strb r6, [r6, #2]
```

#### RECOVERY literal@0x186a6 base=0x0 (arm)

```asm
```

#### RECOVERY literal@0x186a6 base=0x0 (thumb)

```asm
00018626 00018626: d8 f8 00 10    ldr.w r1, [r8]
0001862a 0001862a: e6 58          ldr r6, [r4, r3]
0001862c 0001862c: 32 68          ldr r2, [r6]
0001862e 0001862e: 03 f0 b0 ec    blx #0x1bf90
00018632 00018632: c8 f8 00 50    str.w r5, [r8]
00018636 00018636: fe f7 89 fd    bl #0x1714c
0001863a 0001863a: fe f7 89 fd    bl #0x17150
0001863e 0001863e: 55 4b          ldr r3, [pc, #0x154]
00018640 00018640: 38 68          ldr r0, [r7]
00018642 00018642: e4 58          ldr r4, [r4, r3]
00018644 00018644: 21 46          mov r1, r4
00018646 00018646: e8 f7 e9 fc    bl #0x101c
0001864a 0001864a: f2 f7 d1 fe    bl #0xb3f0
0001864e 0001864e: 07 46          mov r7, r0
00018650 00018650: f2 f7 4e fb    bl #0xacf0
00018654 00018654: 50 49          ldr r1, [pc, #0x140]
00018656 00018656: 22 46          mov r2, r4
00018658 00018658: 3b 46          mov r3, r7
0001865a 0001865a: 00 90          str r0, [sp]
0001865c 0001865c: 20 46          mov r0, r4
0001865e 0001865e: 79 44          add r1, pc
00018660 00018660: 03 f0 64 fc    bl #0x1bf2c
00018664 00018664: f2 f7 ae fa    bl #0xabc4
00018668 00018668: 4c 49          ldr r1, [pc, #0x130]
0001866a 0001866a: 03 46          mov r3, r0
0001866c 0001866c: 22 46          mov r2, r4
0001866e 0001866e: 20 46          mov r0, r4
00018670 00018670: 79 44          add r1, pc
00018672 00018672: 03 f0 5b fc    bl #0x1bf2c
00018676 00018676: 06 f0 83 fd    bl #0x1f180
0001867a 0001867a: 36 68          ldr r6, [r6]
0001867c 0001867c: 4f f4 80 71    mov.w r1, #0x100
00018680 00018680: 03 46          mov r3, r0
00018682 00018682: 00 95          str r5, [sp]
00018684 00018684: 4f f0 80 20    mov.w r0, #-0x7fff8000
00018688 00018688: c8 f2 00 01    movt r1, #0x8000
0001868c 0001868c: 22 46          mov r2, r4
0001868e 0001868e: 01 96          str r6, [sp, #4]
00018690 00018690: ff f7 a8 fd    bl #0x181e4
00018694 00018694: 00 20          movs r0, #0
00018696 00018696: 02 b0          add sp, #8
00018698 00018698: bd e8 f0 81    pop.w {r4, r5, r6, r7, r8, pc}
0001869c 0001869c: 13 f0 50 0f    tst.w r3, #0x50
000186a0 000186a0: 1a d1          bne #0x186d8
000186a2 000186a2: 5b 07          lsls r3, r3, #0x1d
000186a4 000186a4: b8 d5          bpl #0x18618
000186a6 000186a6: 3e 48          ldr r0, [pc, #0xf8]
000186a8 000186a8: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186ac 000186ac: 78 44          add r0, pc
000186ae 000186ae: e9 f7 53 fa    bl #0x1b58
000186b2 000186b2: 00 28          cmp r0, #0
000186b4 000186b4: 51 db          blt #0x1875a
000186b6 000186b6: 3b 48          ldr r0, [pc, #0xec]
000186b8 000186b8: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186bc 000186bc: 78 44          add r0, pc
000186be 000186be: e9 f7 49 fc    bl #0x1f54
000186c2 000186c2: 00 28          cmp r0, #0
000186c4 000186c4: 3a db          blt #0x1873c
000186c6 000186c6: 28 46          mov r0, r5
000186c8 000186c8: f0 f7 64 fb    bl #0x8d94
000186cc 000186cc: 01 46          mov r1, r0
000186ce 000186ce: 36 48          ldr r0, [pc, #0xd8]
000186d0 000186d0: 78 44          add r0, pc
000186d2 000186d2: 03 f0 3f f9    bl #0x1b954
000186d6 000186d6: 9f e7          b #0x18618
000186d8 000186d8: 34 4d          ldr r5, [pc, #0xd0]
000186da 000186da: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186de 000186de: 7d 44          add r5, pc
000186e0 000186e0: 28 46          mov r0, r5
000186e2 000186e2: e9 f7 13 fb    bl #0x1d0c
000186e6 000186e6: 00 28          cmp r0, #0
000186e8 000186e8: 0f db          blt #0x1870a
000186ea 000186ea: 28 46          mov r0, r5
000186ec 000186ec: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186f0 000186f0: e9 f7 ba fc    bl #0x2068
000186f4 000186f4: 00 28          cmp r0, #0
000186f6 000186f6: 35 db          blt #0x18764
000186f8 000186f8: 00 20          movs r0, #0
000186fa 000186fa: f0 f7 4b fb    bl #0x8d94
000186fe 000186fe: 01 46          mov r1, r0
```

#### RECOVERY literal@0x186b6 base=0x0 (arm)

```asm
00018636 00018636: fe f7 89 fd    stc2 p7, c15, [sb, #0x3f8]
0001863a 0001863a: fe f7 89 fd    stc2 p7, c15, [sb, #0x3f8]
0001863e 0001863e: 55 4b 38 68    ldmdavs r8!, {r0, r2, r4, r6, r8, sb, fp, lr}
00018642 00018642: e4 58 21 46    strtmi r5, [r1], -r4, ror #17
00018646 00018646: e8 f7 e9 fc    stc2l p7, c15, [sb], #0x3a0
0001864a 0001864a: f2 f7 d1 fe    mrc2 p7, #6, apsr_nzcv, c1, c2, #7
```

#### RECOVERY literal@0x186b6 base=0x0 (thumb)

```asm
00018636 00018636: fe f7 89 fd    bl #0x1714c
0001863a 0001863a: fe f7 89 fd    bl #0x17150
0001863e 0001863e: 55 4b          ldr r3, [pc, #0x154]
00018640 00018640: 38 68          ldr r0, [r7]
00018642 00018642: e4 58          ldr r4, [r4, r3]
00018644 00018644: 21 46          mov r1, r4
00018646 00018646: e8 f7 e9 fc    bl #0x101c
0001864a 0001864a: f2 f7 d1 fe    bl #0xb3f0
0001864e 0001864e: 07 46          mov r7, r0
00018650 00018650: f2 f7 4e fb    bl #0xacf0
00018654 00018654: 50 49          ldr r1, [pc, #0x140]
00018656 00018656: 22 46          mov r2, r4
00018658 00018658: 3b 46          mov r3, r7
0001865a 0001865a: 00 90          str r0, [sp]
0001865c 0001865c: 20 46          mov r0, r4
0001865e 0001865e: 79 44          add r1, pc
00018660 00018660: 03 f0 64 fc    bl #0x1bf2c
00018664 00018664: f2 f7 ae fa    bl #0xabc4
00018668 00018668: 4c 49          ldr r1, [pc, #0x130]
0001866a 0001866a: 03 46          mov r3, r0
0001866c 0001866c: 22 46          mov r2, r4
0001866e 0001866e: 20 46          mov r0, r4
00018670 00018670: 79 44          add r1, pc
00018672 00018672: 03 f0 5b fc    bl #0x1bf2c
00018676 00018676: 06 f0 83 fd    bl #0x1f180
0001867a 0001867a: 36 68          ldr r6, [r6]
0001867c 0001867c: 4f f4 80 71    mov.w r1, #0x100
00018680 00018680: 03 46          mov r3, r0
00018682 00018682: 00 95          str r5, [sp]
00018684 00018684: 4f f0 80 20    mov.w r0, #-0x7fff8000
00018688 00018688: c8 f2 00 01    movt r1, #0x8000
0001868c 0001868c: 22 46          mov r2, r4
0001868e 0001868e: 01 96          str r6, [sp, #4]
00018690 00018690: ff f7 a8 fd    bl #0x181e4
00018694 00018694: 00 20          movs r0, #0
00018696 00018696: 02 b0          add sp, #8
00018698 00018698: bd e8 f0 81    pop.w {r4, r5, r6, r7, r8, pc}
0001869c 0001869c: 13 f0 50 0f    tst.w r3, #0x50
000186a0 000186a0: 1a d1          bne #0x186d8
000186a2 000186a2: 5b 07          lsls r3, r3, #0x1d
000186a4 000186a4: b8 d5          bpl #0x18618
000186a6 000186a6: 3e 48          ldr r0, [pc, #0xf8]
000186a8 000186a8: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186ac 000186ac: 78 44          add r0, pc
000186ae 000186ae: e9 f7 53 fa    bl #0x1b58
000186b2 000186b2: 00 28          cmp r0, #0
000186b4 000186b4: 51 db          blt #0x1875a
000186b6 000186b6: 3b 48          ldr r0, [pc, #0xec]
000186b8 000186b8: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186bc 000186bc: 78 44          add r0, pc
000186be 000186be: e9 f7 49 fc    bl #0x1f54
000186c2 000186c2: 00 28          cmp r0, #0
000186c4 000186c4: 3a db          blt #0x1873c
000186c6 000186c6: 28 46          mov r0, r5
000186c8 000186c8: f0 f7 64 fb    bl #0x8d94
000186cc 000186cc: 01 46          mov r1, r0
000186ce 000186ce: 36 48          ldr r0, [pc, #0xd8]
000186d0 000186d0: 78 44          add r0, pc
000186d2 000186d2: 03 f0 3f f9    bl #0x1b954
000186d6 000186d6: 9f e7          b #0x18618
000186d8 000186d8: 34 4d          ldr r5, [pc, #0xd0]
000186da 000186da: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186de 000186de: 7d 44          add r5, pc
000186e0 000186e0: 28 46          mov r0, r5
000186e2 000186e2: e9 f7 13 fb    bl #0x1d0c
000186e6 000186e6: 00 28          cmp r0, #0
000186e8 000186e8: 0f db          blt #0x1870a
000186ea 000186ea: 28 46          mov r0, r5
000186ec 000186ec: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186f0 000186f0: e9 f7 ba fc    bl #0x2068
000186f4 000186f4: 00 28          cmp r0, #0
000186f6 000186f6: 35 db          blt #0x18764
000186f8 000186f8: 00 20          movs r0, #0
000186fa 000186fa: f0 f7 4b fb    bl #0x8d94
000186fe 000186fe: 01 46          mov r1, r0
00018700 00018700: 2b 48          ldr r0, [pc, #0xac]
00018702 00018702: 78 44          add r0, pc
00018704 00018704: 03 f0 26 f9    bl #0x1b954
00018708 00018708: 86 e7          b #0x18618
0001870a 0001870a: 2a 48          ldr r0, [pc, #0xa8]
```

#### RECOVERY literal@0x1fee base=0x81e00000 (arm)

```asm
00001f6e 81e01f6e: 00 f0 d7 fc    ldc2l p0, c15, [r7], {0}
00001f72 81e01f72: 00 28 57 d0    subsle r2, r7, r0, lsl #16
00001f76 81e01f76: c3 68 21 46    strtmi r6, [r1], -r3, asr #17
00001f7a 81e01f7a: 04 24 00 25    strhs r2, [r0, #-0x404]
```

#### RECOVERY literal@0x1fee base=0x81e00000 (thumb)

```asm
00001f6e 81e01f6e: 00 f0 d7 fc    bl #0x81e02920
00001f72 81e01f72: 00 28          cmp r0, #0
00001f74 81e01f74: 57 d0          beq #0x81e02026
00001f76 81e01f76: c3 68          ldr r3, [r0, #0xc]
00001f78 81e01f78: 21 46          mov r1, r4
00001f7a 81e01f7a: 04 24          movs r4, #4
00001f7c 81e01f7c: 00 25          movs r5, #0
00001f7e 81e01f7e: 2e 48          ldr r0, [pc, #0xb8]
00001f80 81e01f80: a8 f5 00 78    sub.w r8, r8, #0x200
00001f84 81e01f84: e4 18          adds r4, r4, r3
00001f86 81e01f86: 2d 4b          ldr r3, [pc, #0xb4]
00001f88 81e01f88: 45 f1 00 05    adc r5, r5, #0
00001f8c 81e01f8c: 4f ea 44 29    lsl.w sb, r4, #9
00001f90 81e01f90: 6d 02          lsls r5, r5, #9
00001f92 81e01f92: 78 44          add r0, pc
00001f94 81e01f94: 56 f8 03 a0    ldr.w sl, [r6, r3]
00001f98 81e01f98: 45 ea d4 55    orr.w r5, r5, r4, lsr #23
00001f9c 81e01f9c: da f8 00 20    ldr.w r2, [sl]
00001fa0 81e01fa0: 19 f0 d8 fc    bl #0x81e1b954
00001fa4 81e01fa4: 26 48          ldr r0, [pc, #0x98]
00001fa6 81e01fa6: 4a 46          mov r2, sb
00001fa8 81e01fa8: 2b 46          mov r3, r5
00001faa 81e01faa: 78 44          add r0, pc
00001fac 81e01fac: 19 f0 d2 fc    bl #0x81e1b954
00001fb0 81e01fb0: 24 48          ldr r0, [pc, #0x90]
00001fb2 81e01fb2: 41 46          mov r1, r8
00001fb4 81e01fb4: 78 44          add r0, pc
00001fb6 81e01fb6: 19 f0 cd fc    bl #0x81e1b954
00001fba 81e01fba: da f8 00 10    ldr.w r1, [sl]
00001fbe 81e01fbe: 4a 46          mov r2, sb
00001fc0 81e01fc0: cd f8 00 80    str.w r8, [sp]
00001fc4 81e01fc4: 2b 46          mov r3, r5
00001fc6 81e01fc6: 38 46          mov r0, r7
00001fc8 81e01fc8: 01 91          str r1, [sp, #4]
00001fca 81e01fca: 39 69          ldr r1, [r7, #0x10]
00001fcc 81e01fcc: 88 47          blx r1
00001fce 81e01fce: 1e 4b          ldr r3, [pc, #0x78]
00001fd0 81e01fd0: 04 46          mov r4, r0
00001fd2 81e01fd2: 1e 48          ldr r0, [pc, #0x78]
00001fd4 81e01fd4: f3 58          ldr r3, [r6, r3]
00001fd6 81e01fd6: 78 44          add r0, pc
00001fd8 81e01fd8: 19 68          ldr r1, [r3]
00001fda 81e01fda: a1 f5 00 71    sub.w r1, r1, #0x200
00001fde 81e01fde: ff f7 61 fc    bl #0x81e018a4
00001fe2 81e01fe2: 1b 4b          ldr r3, [pc, #0x6c]
00001fe4 81e01fe4: f3 58          ldr r3, [r6, r3]
00001fe6 81e01fe6: 18 60          str r0, [r3]
00001fe8 81e01fe8: 01 30          adds r0, #1
00001fea 81e01fea: 0f d0          beq #0x81e0200c
00001fec 81e01fec: 19 4b          ldr r3, [pc, #0x64]
00001fee 81e01fee: 1a 48          ldr r0, [pc, #0x68]
00001ff0 81e01ff0: f3 58          ldr r3, [r6, r3]
00001ff2 81e01ff2: 78 44          add r0, pc
00001ff4 81e01ff4: 19 68          ldr r1, [r3]
00001ff6 81e01ff6: a1 f5 00 71    sub.w r1, r1, #0x200
00001ffa 81e01ffa: ff f7 53 fc    bl #0x81e018a4
00001ffe 81e01ffe: 17 4b          ldr r3, [pc, #0x5c]
00002000 81e02000: f3 58          ldr r3, [r6, r3]
00002002 81e02002: 18 60          str r0, [r3]
00002004 81e02004: 01 30          adds r0, #1
00002006 81e02006: 01 d0          beq #0x81e0200c
00002008 81e02008: 00 2c          cmp r4, #0
0000200a 81e0200a: 01 da          bge #0x81e02010
0000200c 81e0200c: 6f f0 04 04    mvn r4, #4
00002010 81e02010: 20 46          mov r0, r4
00002012 81e02012: 02 b0          add sp, #8
00002014 81e02014: bd e8 f0 87    pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
00002018 81e02018: 11 48          ldr r0, [pc, #0x44]
0000201a 81e0201a: 6f f0 12 04    mvn r4, #0x12
0000201e 81e0201e: 78 44          add r0, pc
00002020 81e02020: 19 f0 98 fc    bl #0x81e1b954
00002024 81e02024: f4 e7          b #0x81e02010
00002026 81e02026: 0f 48          ldr r0, [pc, #0x3c]
00002028 81e02028: 6f f0 01 04    mvn r4, #1
0000202c 81e0202c: 78 44          add r0, pc
0000202e 81e0202e: 19 f0 91 fc    bl #0x81e1b954
00002032 81e02032: ed e7          b #0x81e02010
00002034 81e02034: 90 91          str r1, [sp, #0x240]
00002036 81e02036: 03 00          movs r3, r0
00002038 81e02038: b6 70          strb r6, [r6, #2]
```

#### RECOVERY literal@0x186a6 base=0x81e00000 (arm)

```asm
```

#### RECOVERY literal@0x186a6 base=0x81e00000 (thumb)

```asm
00018626 81e18626: d8 f8 00 10    ldr.w r1, [r8]
0001862a 81e1862a: e6 58          ldr r6, [r4, r3]
0001862c 81e1862c: 32 68          ldr r2, [r6]
0001862e 81e1862e: 03 f0 b0 ec    blx #0x81e1bf90
00018632 81e18632: c8 f8 00 50    str.w r5, [r8]
00018636 81e18636: fe f7 89 fd    bl #0x81e1714c
0001863a 81e1863a: fe f7 89 fd    bl #0x81e17150
0001863e 81e1863e: 55 4b          ldr r3, [pc, #0x154]
00018640 81e18640: 38 68          ldr r0, [r7]
00018642 81e18642: e4 58          ldr r4, [r4, r3]
00018644 81e18644: 21 46          mov r1, r4
00018646 81e18646: e8 f7 e9 fc    bl #0x81e0101c
0001864a 81e1864a: f2 f7 d1 fe    bl #0x81e0b3f0
0001864e 81e1864e: 07 46          mov r7, r0
00018650 81e18650: f2 f7 4e fb    bl #0x81e0acf0
00018654 81e18654: 50 49          ldr r1, [pc, #0x140]
00018656 81e18656: 22 46          mov r2, r4
00018658 81e18658: 3b 46          mov r3, r7
0001865a 81e1865a: 00 90          str r0, [sp]
0001865c 81e1865c: 20 46          mov r0, r4
0001865e 81e1865e: 79 44          add r1, pc
00018660 81e18660: 03 f0 64 fc    bl #0x81e1bf2c
00018664 81e18664: f2 f7 ae fa    bl #0x81e0abc4
00018668 81e18668: 4c 49          ldr r1, [pc, #0x130]
0001866a 81e1866a: 03 46          mov r3, r0
0001866c 81e1866c: 22 46          mov r2, r4
0001866e 81e1866e: 20 46          mov r0, r4
00018670 81e18670: 79 44          add r1, pc
00018672 81e18672: 03 f0 5b fc    bl #0x81e1bf2c
00018676 81e18676: 06 f0 83 fd    bl #0x81e1f180
0001867a 81e1867a: 36 68          ldr r6, [r6]
0001867c 81e1867c: 4f f4 80 71    mov.w r1, #0x100
00018680 81e18680: 03 46          mov r3, r0
00018682 81e18682: 00 95          str r5, [sp]
00018684 81e18684: 4f f0 80 20    mov.w r0, #-0x7fff8000
00018688 81e18688: c8 f2 00 01    movt r1, #0x8000
0001868c 81e1868c: 22 46          mov r2, r4
0001868e 81e1868e: 01 96          str r6, [sp, #4]
00018690 81e18690: ff f7 a8 fd    bl #0x81e181e4
00018694 81e18694: 00 20          movs r0, #0
00018696 81e18696: 02 b0          add sp, #8
00018698 81e18698: bd e8 f0 81    pop.w {r4, r5, r6, r7, r8, pc}
0001869c 81e1869c: 13 f0 50 0f    tst.w r3, #0x50
000186a0 81e186a0: 1a d1          bne #0x81e186d8
000186a2 81e186a2: 5b 07          lsls r3, r3, #0x1d
000186a4 81e186a4: b8 d5          bpl #0x81e18618
000186a6 81e186a6: 3e 48          ldr r0, [pc, #0xf8]
000186a8 81e186a8: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186ac 81e186ac: 78 44          add r0, pc
000186ae 81e186ae: e9 f7 53 fa    bl #0x81e01b58
000186b2 81e186b2: 00 28          cmp r0, #0
000186b4 81e186b4: 51 db          blt #0x81e1875a
000186b6 81e186b6: 3b 48          ldr r0, [pc, #0xec]
000186b8 81e186b8: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186bc 81e186bc: 78 44          add r0, pc
000186be 81e186be: e9 f7 49 fc    bl #0x81e01f54
000186c2 81e186c2: 00 28          cmp r0, #0
000186c4 81e186c4: 3a db          blt #0x81e1873c
000186c6 81e186c6: 28 46          mov r0, r5
000186c8 81e186c8: f0 f7 64 fb    bl #0x81e08d94
000186cc 81e186cc: 01 46          mov r1, r0
000186ce 81e186ce: 36 48          ldr r0, [pc, #0xd8]
000186d0 81e186d0: 78 44          add r0, pc
000186d2 81e186d2: 03 f0 3f f9    bl #0x81e1b954
000186d6 81e186d6: 9f e7          b #0x81e18618
000186d8 81e186d8: 34 4d          ldr r5, [pc, #0xd0]
000186da 81e186da: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186de 81e186de: 7d 44          add r5, pc
000186e0 81e186e0: 28 46          mov r0, r5
000186e2 81e186e2: e9 f7 13 fb    bl #0x81e01d0c
000186e6 81e186e6: 00 28          cmp r0, #0
000186e8 81e186e8: 0f db          blt #0x81e1870a
000186ea 81e186ea: 28 46          mov r0, r5
000186ec 81e186ec: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186f0 81e186f0: e9 f7 ba fc    bl #0x81e02068
000186f4 81e186f4: 00 28          cmp r0, #0
000186f6 81e186f6: 35 db          blt #0x81e18764
000186f8 81e186f8: 00 20          movs r0, #0
000186fa 81e186fa: f0 f7 4b fb    bl #0x81e08d94
000186fe 81e186fe: 01 46          mov r1, r0
```

#### RECOVERY literal@0x186b6 base=0x81e00000 (arm)

```asm
00018636 81e18636: fe f7 89 fd    stc2 p7, c15, [sb, #0x3f8]
0001863a 81e1863a: fe f7 89 fd    stc2 p7, c15, [sb, #0x3f8]
0001863e 81e1863e: 55 4b 38 68    ldmdavs r8!, {r0, r2, r4, r6, r8, sb, fp, lr}
00018642 81e18642: e4 58 21 46    strtmi r5, [r1], -r4, ror #17
00018646 81e18646: e8 f7 e9 fc    stc2l p7, c15, [sb], #0x3a0
0001864a 81e1864a: f2 f7 d1 fe    mrc2 p7, #6, apsr_nzcv, c1, c2, #7
```

#### RECOVERY literal@0x186b6 base=0x81e00000 (thumb)

```asm
00018636 81e18636: fe f7 89 fd    bl #0x81e1714c
0001863a 81e1863a: fe f7 89 fd    bl #0x81e17150
0001863e 81e1863e: 55 4b          ldr r3, [pc, #0x154]
00018640 81e18640: 38 68          ldr r0, [r7]
00018642 81e18642: e4 58          ldr r4, [r4, r3]
00018644 81e18644: 21 46          mov r1, r4
00018646 81e18646: e8 f7 e9 fc    bl #0x81e0101c
0001864a 81e1864a: f2 f7 d1 fe    bl #0x81e0b3f0
0001864e 81e1864e: 07 46          mov r7, r0
00018650 81e18650: f2 f7 4e fb    bl #0x81e0acf0
00018654 81e18654: 50 49          ldr r1, [pc, #0x140]
00018656 81e18656: 22 46          mov r2, r4
00018658 81e18658: 3b 46          mov r3, r7
0001865a 81e1865a: 00 90          str r0, [sp]
0001865c 81e1865c: 20 46          mov r0, r4
0001865e 81e1865e: 79 44          add r1, pc
00018660 81e18660: 03 f0 64 fc    bl #0x81e1bf2c
00018664 81e18664: f2 f7 ae fa    bl #0x81e0abc4
00018668 81e18668: 4c 49          ldr r1, [pc, #0x130]
0001866a 81e1866a: 03 46          mov r3, r0
0001866c 81e1866c: 22 46          mov r2, r4
0001866e 81e1866e: 20 46          mov r0, r4
00018670 81e18670: 79 44          add r1, pc
00018672 81e18672: 03 f0 5b fc    bl #0x81e1bf2c
00018676 81e18676: 06 f0 83 fd    bl #0x81e1f180
0001867a 81e1867a: 36 68          ldr r6, [r6]
0001867c 81e1867c: 4f f4 80 71    mov.w r1, #0x100
00018680 81e18680: 03 46          mov r3, r0
00018682 81e18682: 00 95          str r5, [sp]
00018684 81e18684: 4f f0 80 20    mov.w r0, #-0x7fff8000
00018688 81e18688: c8 f2 00 01    movt r1, #0x8000
0001868c 81e1868c: 22 46          mov r2, r4
0001868e 81e1868e: 01 96          str r6, [sp, #4]
00018690 81e18690: ff f7 a8 fd    bl #0x81e181e4
00018694 81e18694: 00 20          movs r0, #0
00018696 81e18696: 02 b0          add sp, #8
00018698 81e18698: bd e8 f0 81    pop.w {r4, r5, r6, r7, r8, pc}
0001869c 81e1869c: 13 f0 50 0f    tst.w r3, #0x50
000186a0 81e186a0: 1a d1          bne #0x81e186d8
000186a2 81e186a2: 5b 07          lsls r3, r3, #0x1d
000186a4 81e186a4: b8 d5          bpl #0x81e18618
000186a6 81e186a6: 3e 48          ldr r0, [pc, #0xf8]
000186a8 81e186a8: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186ac 81e186ac: 78 44          add r0, pc
000186ae 81e186ae: e9 f7 53 fa    bl #0x81e01b58
000186b2 81e186b2: 00 28          cmp r0, #0
000186b4 81e186b4: 51 db          blt #0x81e1875a
000186b6 81e186b6: 3b 48          ldr r0, [pc, #0xec]
000186b8 81e186b8: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186bc 81e186bc: 78 44          add r0, pc
000186be 81e186be: e9 f7 49 fc    bl #0x81e01f54
000186c2 81e186c2: 00 28          cmp r0, #0
000186c4 81e186c4: 3a db          blt #0x81e1873c
000186c6 81e186c6: 28 46          mov r0, r5
000186c8 81e186c8: f0 f7 64 fb    bl #0x81e08d94
000186cc 81e186cc: 01 46          mov r1, r0
000186ce 81e186ce: 36 48          ldr r0, [pc, #0xd8]
000186d0 81e186d0: 78 44          add r0, pc
000186d2 81e186d2: 03 f0 3f f9    bl #0x81e1b954
000186d6 81e186d6: 9f e7          b #0x81e18618
000186d8 81e186d8: 34 4d          ldr r5, [pc, #0xd0]
000186da 81e186da: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186de 81e186de: 7d 44          add r5, pc
000186e0 81e186e0: 28 46          mov r0, r5
000186e2 81e186e2: e9 f7 13 fb    bl #0x81e01d0c
000186e6 81e186e6: 00 28          cmp r0, #0
000186e8 81e186e8: 0f db          blt #0x81e1870a
000186ea 81e186ea: 28 46          mov r0, r5
000186ec 81e186ec: 4f f0 80 21    mov.w r1, #-0x7fff8000
000186f0 81e186f0: e9 f7 ba fc    bl #0x81e02068
000186f4 81e186f4: 00 28          cmp r0, #0
000186f6 81e186f6: 35 db          blt #0x81e18764
000186f8 81e186f8: 00 20          movs r0, #0
000186fa 81e186fa: f0 f7 4b fb    bl #0x81e08d94
000186fe 81e186fe: 01 46          mov r1, r0
00018700 81e18700: 2b 48          ldr r0, [pc, #0xac]
00018702 81e18702: 78 44          add r0, pc
00018704 81e18704: 03 f0 26 f9    bl #0x81e1b954
00018708 81e18708: 86 e7          b #0x81e18618
0001870a 81e1870a: 2a 48          ldr r0, [pc, #0xa8]
```

#### RECOVERY literal@0x1fee base=0x80000000 (arm)

```asm
00001f6e 80001f6e: 00 f0 d7 fc    ldc2l p0, c15, [r7], {0}
00001f72 80001f72: 00 28 57 d0    subsle r2, r7, r0, lsl #16
00001f76 80001f76: c3 68 21 46    strtmi r6, [r1], -r3, asr #17
00001f7a 80001f7a: 04 24 00 25    strhs r2, [r0, #-0x404]
```

#### RECOVERY literal@0x1fee base=0x80000000 (thumb)

```asm
00001f6e 80001f6e: 00 f0 d7 fc    bl #0x80002920
00001f72 80001f72: 00 28          cmp r0, #0
00001f74 80001f74: 57 d0          beq #0x80002026
00001f76 80001f76: c3 68          ldr r3, [r0, #0xc]
00001f78 80001f78: 21 46          mov r1, r4
00001f7a 80001f7a: 04 24          movs r4, #4
00001f7c 80001f7c: 00 25          movs r5, #0
00001f7e 80001f7e: 2e 48          ldr r0, [pc, #0xb8]
00001f80 80001f80: a8 f5 00 78    sub.w r8, r8, #0x200
00001f84 80001f84: e4 18          adds r4, r4, r3
00001f86 80001f86: 2d 4b          ldr r3, [pc, #0xb4]
00001f88 80001f88: 45 f1 00 05    adc r5, r5, #0
00001f8c 80001f8c: 4f ea 44 29    lsl.w sb, r4, #9
00001f90 80001f90: 6d 02          lsls r5, r5, #9
00001f92 80001f92: 78 44          add r0, pc
00001f94 80001f94: 56 f8 03 a0    ldr.w sl, [r6, r3]
00001f98 80001f98: 45 ea d4 55    orr.w r5, r5, r4, lsr #23
00001f9c 80001f9c: da f8 00 20    ldr.w r2, [sl]
00001fa0 80001fa0: 19 f0 d8 fc    bl #0x8001b954
00001fa4 80001fa4: 26 48          ldr r0, [pc, #0x98]
00001fa6 80001fa6: 4a 46          mov r2, sb
00001fa8 80001fa8: 2b 46          mov r3, r5
00001faa 80001faa: 78 44          add r0, pc
00001fac 80001fac: 19 f0 d2 fc    bl #0x8001b954
00001fb0 80001fb0: 24 48          ldr r0, [pc, #0x90]
00001fb2 80001fb2: 41 46          mov r1, r8
00001fb4 80001fb4: 78 44          add r0, pc
00001fb6 80001fb6: 19 f0 cd fc    bl #0x8001b954
00001fba 80001fba: da f8 00 10    ldr.w r1, [sl]
00001fbe 80001fbe: 4a 46          mov r2, sb
00001fc0 80001fc0: cd f8 00 80    str.w r8, [sp]
00001fc4 80001fc4: 2b 46          mov r3, r5
00001fc6 80001fc6: 38 46          mov r0, r7
00001fc8 80001fc8: 01 91          str r1, [sp, #4]
00001fca 80001fca: 39 69          ldr r1, [r7, #0x10]
00001fcc 80001fcc: 88 47          blx r1
00001fce 80001fce: 1e 4b          ldr r3, [pc, #0x78]
00001fd0 80001fd0: 04 46          mov r4, r0
00001fd2 80001fd2: 1e 48          ldr r0, [pc, #0x78]
00001fd4 80001fd4: f3 58          ldr r3, [r6, r3]
00001fd6 80001fd6: 78 44          add r0, pc
00001fd8 80001fd8: 19 68          ldr r1, [r3]
00001fda 80001fda: a1 f5 00 71    sub.w r1, r1, #0x200
00001fde 80001fde: ff f7 61 fc    bl #0x800018a4
00001fe2 80001fe2: 1b 4b          ldr r3, [pc, #0x6c]
00001fe4 80001fe4: f3 58          ldr r3, [r6, r3]
00001fe6 80001fe6: 18 60          str r0, [r3]
00001fe8 80001fe8: 01 30          adds r0, #1
00001fea 80001fea: 0f d0          beq #0x8000200c
00001fec 80001fec: 19 4b          ldr r3, [pc, #0x64]
00001fee 80001fee: 1a 48          ldr r0, [pc, #0x68]
00001ff0 80001ff0: f3 58          ldr r3, [r6, r3]
00001ff2 80001ff2: 78 44          add r0, pc
00001ff4 80001ff4: 19 68          ldr r1, [r3]
00001ff6 80001ff6: a1 f5 00 71    sub.w r1, r1, #0x200
00001ffa 80001ffa: ff f7 53 fc    bl #0x800018a4
00001ffe 80001ffe: 17 4b          ldr r3, [pc, #0x5c]
00002000 80002000: f3 58          ldr r3, [r6, r3]
00002002 80002002: 18 60          str r0, [r3]
00002004 80002004: 01 30          adds r0, #1
00002006 80002006: 01 d0          beq #0x8000200c
00002008 80002008: 00 2c          cmp r4, #0
0000200a 8000200a: 01 da          bge #0x80002010
0000200c 8000200c: 6f f0 04 04    mvn r4, #4
00002010 80002010: 20 46          mov r0, r4
00002012 80002012: 02 b0          add sp, #8
00002014 80002014: bd e8 f0 87    pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
00002018 80002018: 11 48          ldr r0, [pc, #0x44]
0000201a 8000201a: 6f f0 12 04    mvn r4, #0x12
0000201e 8000201e: 78 44          add r0, pc
00002020 80002020: 19 f0 98 fc    bl #0x8001b954
00002024 80002024: f4 e7          b #0x80002010
00002026 80002026: 0f 48          ldr r0, [pc, #0x3c]
00002028 80002028: 6f f0 01 04    mvn r4, #1
0000202c 8000202c: 78 44          add r0, pc
0000202e 8000202e: 19 f0 91 fc    bl #0x8001b954
00002032 80002032: ed e7          b #0x80002010
00002034 80002034: 90 91          str r1, [sp, #0x240]
00002036 80002036: 03 00          movs r3, r0
00002038 80002038: b6 70          strb r6, [r6, #2]
```

- Additional windows omitted from markdown; see JSON for all 36.
