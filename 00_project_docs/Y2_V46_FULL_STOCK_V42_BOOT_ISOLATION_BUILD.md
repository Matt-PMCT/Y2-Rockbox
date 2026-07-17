# Y2 V46 Full Stock/V42-Boot Isolation Build

Date: 2026-07-16 (Australia/Sydney)

## Decision

The exact complete V42 package failed its clean first stock gate, but the tester's
workflow accepts only a full firmware ZIP. V46 isolates V42's boot image through package
composition instead of requiring a single-partition input: it is a complete standard Y2
firmware payload in which every required file is official stock except `boot.img`.

## Composition

| Scope | Source |
| --- | --- |
| `boot.img` | Exact member of the verified original V42 ZIP |
| Scatter, preloader, MBR/EBR, LK, recovery, secro, logo | Exact official stock |
| System, cache, userdata | Exact official stock |

Changed files versus official Y2 v3.1.7-20260601: `boot.img` only.

Source hashes:

```text
V42 ZIP  EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A
V42 boot 1287BA77FE4E911CF47835032F0923E1E8623FC50369704E2F6DA955A7884940
Stock boot 8131020FAFDDB864D252B13F6BC7E83584487BD182D371D7E51F6244E2412F02
```

## Artifact

```text
12_build_outputs/y2-v46-full-stock-v42-boot-isolation.zip
SHA-256 68B1EC37EC149B1F57C178BBE83FC4A089C600D800F14FE6BE1CAB02FD365262
Size 346,950,564 bytes
```

## Offline validation

- Dedicated validation: 13/13 pass.
- Generic Y2 package validation: pass with a complete official reference.
- ZIP integrity and exact member set: pass.
- Changed files versus official: `boot.img` only.
- V42 source ZIP and V42 boot hashes: pass.
- Every non-boot file exact official: pass.
- V42 boot fits the official BOOTIMG partition: pass.
- Two consecutive complete builds: byte-identical.

Reports are under `Progress logs/v46-offline-validation/`.

## Flash safety

Use only the already-proven manual SP Flash Tool `Download Only` workflow. Never use the
Innioasis automatic updater/CLI: its XML enables `format-download`/`Format All`. V46 is
a complete ZIP because the tester's input workflow requires one, not because Format All
is acceptable. If a chosen workflow writes all package partitions, it can also overwrite
the included official cache/userdata and boot-chain images.

## Physical gate

The complete official-stock factory power/USB baseline passed immediately before V46.

1. Flash V46 through the proven manual Download Only workflow.
2. Boot normally with no button and wait 60 seconds.
3. Require idle timeout to turn the screen off.
4. If it passes, complete three short-power sleep/wake cycles.
5. Require the three-second power menu.
6. If all power checks pass, complete one stock USB on/off cycle.
7. Unplug and require one final sleep/wake cycle.
8. Stop at the first failure. Do not run Rockbox.

If V46 fails, V42 boot or its interaction with the current device state is sufficient to
reproduce the failure against official images. If V46 passes, V42 boot alone is not
sufficient; restore/re-prove stock before testing a full-stock/V42-system composition.

## Physical result

V46 passed the complete Gate A: idle timeout, short-power sleep/wake, three-second power
menu, stock USB storage, post-USB sleep/wake, and sleep/wake after unplugging all worked.
Rockbox was not run. The exact V42 boot image is therefore not sufficient by itself to
reproduce the complete V42 failure against all other official images.
