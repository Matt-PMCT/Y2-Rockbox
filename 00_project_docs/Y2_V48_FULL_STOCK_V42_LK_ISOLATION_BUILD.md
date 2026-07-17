# Y2 V48 Full Stock/V42-LK Isolation Build

Date: 2026-07-16 (Australia/Sydney)

## Decision

V46 cleared V42 boot as a sufficient cause. V47 showed that V42 system alone causes a
stock UI/readiness regression but retains the power path when paired with official
boot/LK/recovery. V48 isolates exact V42 LK, the remaining V42 component executed during
a normal no-button boot. Recovery is not part of that path and remains deferred.

## Composition

| Scope | Source |
| --- | --- |
| `lk.bin` | Exact member of the verified original V42 ZIP |
| Every other required firmware file | Exact official Y2 v3.1.7-20260601 stock |

Changed files versus official stock: `lk.bin` only.

Source hashes:

```text
V42 ZIP EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A
V42 LK  C17FCD4F010F856CE6D0CA11F0D6E886DBAC1A996659C22E51F7B295E0C55E45
Stock LK BB1A93B4C1F02EAB09EBAD1314A8FDC25D94D3CA99771FC14E21CB18A289964A
```

## Artifact

```text
12_build_outputs/y2-v48-full-stock-v42-lk-isolation.zip
SHA-256 9DB7AA190C5D433D9AB6690184DEF5C7520F469E8DBB0F360281AF30FCA1FCBD
Size 346,807,827 bytes
```

## Offline validation

- Dedicated validation: 13/13 pass.
- Generic Y2 package validation: pass with a complete official reference.
- Changed files versus official: `lk.bin` only.
- V42 source ZIP and LK hash: pass.
- Every non-LK file exact official: pass.
- LK size 242,440 bytes fits the 393,216-byte official UBOOT partition.
- ZIP CRC, exact members, output hashes, scatter, and manifest: pass.
- Two consecutive complete builds: byte-identical.

## Physical boundary

Do not flash V48 until official stock has been restored and the complete factory UI,
power, and USB baseline passes. Then flash only through the proven full-ZIP manual
`Download Only` workflow. Never use the automatic updater/CLI or Format All.

Run only a normal no-button stock boot: UI readiness, 60-second idle timeout, three
sleep/wake cycles, three-second power menu, one USB-storage on/off cycle, and sleep/wake
after USB and after unplugging. Stop at the first failure. Do not run Rockbox or another
alternate boot route.

The required post-V47 official-stock factory baseline subsequently passed, clearing V48
for this physical gate.

## Physical result

V48 passed all six normal-stock checks: normal UI readiness, idle timeout, three
sleep/wake cycles, three-second power menu, stock USB storage, and sleep/wake after USB
and after unplugging. No alternate route ran. Exact V42 LK alone is therefore not
sufficient to reproduce the V42 failure against all other official images.
