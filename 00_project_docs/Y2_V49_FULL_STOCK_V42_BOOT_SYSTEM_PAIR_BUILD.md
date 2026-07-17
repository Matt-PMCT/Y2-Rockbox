# Y2 V49 Full Stock/V42 Boot+System Pair Build

Date: 2026-07-16 (Australia/Sydney)

## Decision

The individual normal-boot component tests produced these boundaries:

- exact V42 boot only: complete stock gate passed;
- exact V42 system only: stock UI readiness failed, but power/USB worked after handoff;
- exact V42 LK only: complete stock gate passed.

V49 tests the most direct pairwise interaction: intended V42 boot-init plus V42 Android
system, while LK and recovery remain official.

## Composition

| Scope | Source |
| --- | --- |
| `boot.img`, `system.img` | Exact members of the verified original V42 ZIP |
| LK, recovery, and every other required file | Exact official stock |

Changed files versus official stock: `boot.img`, `system.img` only.

## Artifact

```text
12_build_outputs/y2-v49-full-stock-v42-boot-system-pair.zip
SHA-256 0E6A6E1EF26F113BB87DE033572566604DBC30DFC662AAB59BDD1254CE818953
Size 364,131,595 bytes
```

## Offline validation

- Dedicated validation: 16/16 pass.
- Generic Y2 package validation: pass with a complete official reference.
- Exact V42 boot/system hashes: pass.
- LK, recovery, scatter, and all other files exact official: pass.
- V42 boot fits BOOTIMG: pass.
- V42 sparse system layout and expanded ANDROID fit: pass.
- ZIP integrity, exact members, output hashes, and manifest: pass.
- Two consecutive complete builds: byte-identical.

Reports are under `Progress logs/v49-offline-validation/`.

## Physical boundary

Restore and completely re-prove official stock after V48 before flashing V49. Use only
the proven manual SP Flash Tool `Download Only` full-ZIP workflow; never use automatic
Format All.

Run only the normal no-button stock gate: UI readiness, 60-second idle timeout, three
sleep/wake cycles, three-second power menu, stock USB on/off, and sleep/wake after USB
and after unplugging. Stop at the first failure. Do not run Rockbox, Boot Settings,
Volume-key routes, or FASTBOOT.

The required post-V48 official-stock factory baseline subsequently passed, clearing V49
for this physical gate.

## Physical result

V49 took longer than expected to reach the stock UI, then short-power sleep/wake was
broken. Testing stopped at that first failure before USB or an alternate route.

Because V49 has official LK/recovery and differs from official stock only in the exact
V42 boot+system pair, their interaction is sufficient to reproduce the critical stock
power failure. The individual V42 boot and LK controls passed, while V42 system alone
retained working timeout/sleep behavior after its UI handoff. The next task is an offline
boot-init/system interaction audit, not another broad forward build.

Correction: the removable SD was absent during this V49 run. Because storage presence
changes mount broadcasts and timing consumed by V42 components, the physical result is
provisional rather than decisive. Restore/re-prove stock with SD installed, then repeat
the identical V49 ZIP before accepting the pairwise causal boundary. The offline HOME
shield relaunch-loop finding remains a leading hypothesis only.

## Controlled repeat

With the removable SD installed, official stock was restored and passed the complete
factory baseline. The identical V49 ZIP then reproduced the same stock UI problem and
broken short-power sleep/wake. This confirms the boot+system pairwise boundary and
excludes V42 LK/recovery as required causes.
