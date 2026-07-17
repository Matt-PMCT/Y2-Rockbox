# Y2 V47 Full Stock/V42-System Isolation Build

Date: 2026-07-16 (Australia/Sydney)

## Decision

V46 proved that exact V42 `boot.img` alone passes the complete stock power/USB gate when
all other images are official. V47 is the next full-package component test: exact V42
`system.img` with every other required file exact official stock.

## Composition

| Scope | Source |
| --- | --- |
| `system.img` | Exact member of the verified original V42 ZIP |
| Scatter, preloader, MBR/EBR, LK, boot, recovery, secro, logo | Exact official stock |
| Cache and userdata | Exact official stock |

Changed files versus official Y2 v3.1.7-20260601: `system.img` only.

Source hashes:

```text
V42 ZIP    EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A
V42 system D3D406C4839F48680C792E31B114384BF1CAE6BFA28B91DC3763A6FA761C4D4F
Stock system CA05F82CBB5374DC8C41163AA8C7276DE2F8AF4C56D7ADA7B6F2C581330A8455
```

## Artifact

```text
12_build_outputs/y2-v47-full-stock-v42-system-isolation.zip
SHA-256 B1711DB75DC6CC94C6EBB22E52C9FCCCAAC891C0936289B4743B5568B0C0F3AF
Size 363,988,767 bytes
```

## Offline validation

- Dedicated validation: 14/14 pass.
- Generic Y2 package validation: pass with a complete official reference.
- ZIP integrity and exact member set: pass.
- Changed files versus official: `system.img` only.
- V42 source ZIP and V42 system hashes: pass.
- Every non-system file exact official: pass.
- Sparse system layout: valid RAW/DONT_CARE chunks only.
- Expanded system size: 859,832,320 bytes, within the official ANDROID partition.
- Two consecutive complete builds: byte-identical.

Reports are under `Progress logs/v47-offline-validation/`.

## Flash safety and physical gate

Use only the proven manual SP Flash Tool `Download Only` workflow. Never use the
Innioasis automatic updater/CLI or Format All.

This is a stock-only isolation test. Boot normally with no key, wait 60 seconds, require
idle timeout, complete three short-power sleep/wake cycles, require the long-power menu,
complete one stock USB-storage on/off cycle, then require sleep/wake after USB and after
unplugging. Stop at the first failure. Do not test Rockbox, Boot Settings, Volume-key
routes, or FASTBOOT.

## Physical result

V47 failed stock-UI readiness. After the logo, the display showed a black surface with
only the top-right menu affordance. Timeout and sleep/wake worked but returned to black.
USB storage required a second insertion; turning storage off then exposed language
selection and the stock root UI. After unplugging, timeout, sleep/wake, and the long-power
menu worked normally. No alternate route ran.

Because exact V42 `system.img` is V47's only official-stock delta, it is sufficient to
cause this clean UI/readiness regression. It did not independently reproduce the
complete V42 power failure.
