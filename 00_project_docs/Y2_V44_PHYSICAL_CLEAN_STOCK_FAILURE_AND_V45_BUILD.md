# Y2 V44 Clean-Stock Failure and V45 Regression Rollback

Date: 2026-07-16 (Australia/Sydney)

Update: V45 later failed its first no-key stock power gate after a fully passing official
stock baseline. V45 is rejected. The next controlled test is the exact original V42
package, Gate A only; no alternate route may run.

## Decision

V44 failed its first clean stock gate and is rejected. Official stock had just passed
sleep/wake, idle timeout, USB storage, and post-USB sleep/wake. After V44 was flashed,
the first no-key boot reached the stock root UI, but short-power sleep/wake, idle
timeout, and USB-storage enable all failed. A three-second hold still opened the power
menu. Testing stopped before any alternate route ran.

V45 is an offline-built regression-isolation candidate. It restores the exact V42
`system.img`, whose first stock gate physically passed, while retaining V44's exact
boot/recovery images and non-stopping route guard.

## V44 physical result

| Step | Result | Observation |
| --- | --- | --- |
| Official-stock baseline | Pass | Sleep/wake, idle timeout, USB, and post-USB sleep/wake worked. |
| V44 manual Download Only flash | Pass | The four selected firmware partitions completed. |
| First no-key stock boot | Pass | Standard stock operations completed and the stock root UI loaded. |
| Short-power sleep/wake | Fail | The screen neither slept nor resumed normally. |
| Idle timeout | Fail | The configured timeout did not turn off the display. |
| Three-second power hold | Pass | The normal power menu opened. |
| Stock USB storage | Fail | The storage UI could not enable either exposed LUN. |
| Alternate routes | Stopped | Rockbox, Settings, FASTBOOT, and Rockbox USB were not run. |

Preserved evidence:

```text
Progress logs/v44-physical-stock-power-usb-failure/evidence-summary.md
Progress logs/v44-physical-stock-power-usb-failure/
  sd-card-Y2_V35_DEBUG/20220101-002557-1149/
```

The snapshot confirms a 30-second screen timeout, running system-UID stock process,
root ADB, and `mass_storage,adb` configuration. It ends before the physical button/USB
actions and therefore does not prove which component held or rejected the later power
transition.

## Isolation logic

V44 changed only boot/recovery from V43, and the normal no-key `init.rc` never starts
the alternate-route guard. More importantly, the official-stock baseline passed
immediately before V44, so persisted V42/V43 runtime state cannot explain the clean
first-stock failure by itself.

The narrowest physical boundary is:

| Image | Clean first-stock result |
| --- | --- |
| Official stock system | Pass |
| V42 system | Pass |
| V43 system inherited by V44 | Fail |

V43 changed only `system.img` from V42. V45 therefore rolls back exactly that image and
retains V44's package-state-safe guard for the later return-to-stock regression test.

## V45 byte-level composition

```text
system.img   exact V42
boot.img     exact V44
recovery.img exact V44
all others   exact V42 and byte-identical between V42 and V44
```

Relative deltas:

- from V42: `boot.img` and `recovery.img` only;
- from V44: `system.img` only; and
- inside each changed boot image relative to V42: only
  `sbin/y2v40routeguard.sh`.

Artifact:

```text
12_build_outputs/y2-v45-v42-system-nonstopping-guard.zip
SHA-256 F4E5D532DC08AA72296472681BEA4294DDC0CC3A4B720906564186ED3D61778B
```

Component hashes:

```text
boot.img     9E5FEE21C454BE01324D08AD97B16BA6848014AC55BFB06EEAD20ED0BB687FB4
recovery.img E9FE80114357A1A01A554A153D4D0E2E5428DB68361C7A459C3C33FF893D7365
system.img   D3D406C4839F48680C792E31B114384BF1CAE6BFA28B91DC3763A6FA761C4D4F
```

## Offline validation

- Dedicated composition/structure checks: 18/18 pass.
- Generic Y2 package shape: pass; official comparison reference complete.
- Expected differences from official: `lk.bin`, `boot.img`, `recovery.img`, and
  `system.img`.
- V42 sparse system remains valid RAW/DONT_CARE layout with no FILL chunks.
- Consecutive deterministic builds are byte-identical.

Evidence:

```text
Progress logs/v45-offline-validation/v45-structural-validation.md
Progress logs/v45-offline-validation/v45-structural-validation.json
Progress logs/v45-offline-validation/v45-generic-dry-run.md
Progress logs/v45-offline-validation/v45-generic-dry-run.json
Progress logs/v45-offline-validation/v45-reproducibility.md
Progress logs/v45-offline-validation/v45-reproducibility.json
```

## Mandatory official-stock recovery baseline

Before V45 is flashed, restore official stock with the proven `Download Only` workflow
and require all of these:

1. Reach the stock root UI.
2. Complete three short-power sleep/wake cycles.
3. Confirm a three-second power hold opens the power menu.
4. Confirm the configured idle timeout turns the display off.
5. Complete one stock USB-storage enable/disable cycle.
6. Unplug and complete one more sleep/wake cycle.

If any baseline item fails, do not flash V45.

## Staged V45 physical test

### Gate A - V42-system stock regression

1. Flash V45 with manual SP Flash Tool `Download Only`; never use the automatic updater,
   `Format All`, or `Firmware Upgrade`.
2. Boot with no key and wait 60 seconds at the stock root UI.
3. Complete three short-power sleep/wake cycles.
4. Confirm the configured idle timeout turns the display off and wake it once.
5. Complete one stock USB enable/disable cycle, unplug, and complete one final
   sleep/wake cycle.

Stop immediately if Gate A differs from the restored stock baseline.

### Gate B - V44 non-stopping Rockbox route

1. Power off fully with no cable connected.
2. Cold boot with Volume Down and wait 60 seconds in Rockbox.
3. Complete three Rockbox sleep/wake cycles.
4. Do not test Rockbox USB yet.

### Gate C - return-to-stock regression

1. Power off fully and boot with no key.
2. Wait 60 seconds at the stock root UI.
3. Complete three stock sleep/wake cycles.
4. Complete one stock USB enable/disable cycle and one final sleep/wake cycle.

Gate C directly tests whether V44's non-stopping guard prevents the V42 post-Rockbox
stock regression. Defer Rockbox USB, Settings, FASTBOOT, and theme work until all three
gates pass.
