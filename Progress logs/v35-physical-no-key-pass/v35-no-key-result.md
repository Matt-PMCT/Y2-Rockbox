# V35 Physical No-Key Result

Date: 2026-07-15

## Result

V35 Test A passed:

```text
No button held at power-on -> smooth stock Y2 UI boot
```

The normal route retained root ADB:

```text
uid=0(root) gid=0(root) context=u:r:init_shell:s0
SELinux: Enforcing
```

## Diagnostic Collector

- Session: `20220101-000006-1461` (the Y2 clock was not set).
- Collector started after `sys.boot_completed=1`.
- Collector context included root plus system/input/log/storage groups.
- Persistent `/data/local/tmp` session files: 19.
- Internal-storage mirror files: 19.
- SD-card mirror files: 19.
- Files `01` through `18` are byte-identical in all three copies.
- `00-summary.txt` differs only because each successful shared-storage destination is appended after its copy completes.
- No collector command failures or SELinux denials were found.
- Both root marker files identify the same session and normal boot route.

Boot profile highlights:

```text
preloader: 2106 ms
LK:        1470 ms
kernel init done: 2373 ms
Android PMS ready: 21253 ms
collector snapshot uptime: 61.72 s
```

The kernel command line recorded `boot_reason=4`; Android property `sys.boot.reason` was `0` and `ro.bootmode` was `unknown`. This mismatch is retained as evidence but did not affect the normal boot.

The running system remains stock. The package audit found `com.innioasis.y2` and no Rockbox/probe package, as expected for V35.

## Live Firmware Match

Root ADB read the live partitions without modifying them.

| Image | Live prefix match | SHA-256 | Slot tail |
| --- | --- | --- | --- |
| `lk.bin` | true | `E139FE31B37F102C3C3994F9A39E174679BD7123C7E0EBDE41E39AF0CD9CD641` | 150,776 zero bytes |
| `boot.img` | true | `9EFBB4671523E4C1046F3488DD949BF0B5B3E036B4B4AED3670F9F791D916CAC` | 10,989,568 zero bytes |

This proves both flashed critical images match the V35 package exactly.

## Eject State

- `D:` not mounted.
- `F:` not mounted.
- Root ADB remained online after eject.

## Next Test

Test held Volume Up by itself. Do not combine it with another key and do not select any recovery wipe/factory-reset command.
