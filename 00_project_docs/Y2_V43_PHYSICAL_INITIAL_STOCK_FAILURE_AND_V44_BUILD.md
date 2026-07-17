# Y2 V43 Initial-Stock Power Failure and V44 Build

Date: 2026-07-16 (Australia/Sydney)

Update: V44 later failed its first clean-stock gate and is superseded by V45. See
`Y2_V44_PHYSICAL_CLEAN_STOCK_FAILURE_AND_V45_BUILD.md`.

## Decision

V43 failed its first physical gate. The first no-button boot completed the normal stock
operations and reached the stock root UI, but short-power sleep and wake did not work.
No V43 Rockbox, USB, Boot Settings, or FASTBOOT test should be performed.

V43 is rejected as a repair for the existing stock-power failure. Because it was
flashed directly over the failed V42 state without first re-proving official stock, this
observation does not isolate a new V43 defect from state left by V42. It does prove that
V43's Java wake-flag/service changes did not recover the device.

V44 was built to target the older V40
firmware route guard, the first remaining mechanism that both predates the V41/V42
power failures and changes persistent Android package state.

## V43 Physical Result

| Step | Result | Observation |
| --- | --- | --- |
| Complete V43 flash | Pass | The reported flash completed and the no-button route booted. |
| First no-button boot | Pass | Standard stock operations completed and the stock root UI loaded. |
| First stock sleep/wake gate | Fail | Sleep and wake did not work. |
| Rockbox/USB/other routes | Stopped | Not safe or useful after the first stock gate failed. |

No V43 marker or live package-state evidence was available. The root cause below is a
source-backed hypothesis that V44 is designed to test, not a claim of device proof.

## Cross-Version Pattern

| Version | Relevant sequence |
| --- | --- |
| V39 | Proved all four routes before the stock-suppression guard existed; stock overlays remained on alternate routes. |
| V40 | Introduced a root loop that repeatedly ran `am force-stop com.innioasis.y2` on Rockbox and Settings routes. Initial stock and Rockbox/USB testing passed; final stock retest was deferred. |
| V41 | First stock boot passed. After an alternate-route attempt, stock sleep and USB became unreliable. |
| V42 | Official stock was restored and proved first. Initial V42 stock passed; after Rockbox/USB, stock sleep/wake failed and remained failed after a full power-off. |
| V43 | Flashed over the failed V42 state. The first stock UI loaded, but sleep/wake was still failed before Rockbox ran. |

This pattern weakens the V43 app-window theory and points farther back than V41. The
V40 guard is the only remaining route-specific change that deliberately alters the
stock package through Android's activity manager.

## Android 4.4 Force-Stop Semantics

The target is Android 4.4.2. Its AOSP implementation makes the V40 command materially
different from killing a running process:

- `forceStopPackage()` calls `setPackageStoppedState(packageName, true, user)` in
  [ActivityManagerService.java](https://android.googlesource.com/platform/frameworks/base/+/android-4.4.2_r2/services/java/com/android/server/am/ActivityManagerService.java#4320).
- PackageManager schedules that per-user state to be written to package restrictions in
  [PackageManagerService.java](https://android.googlesource.com/platform/frameworks/base/+/android-4.4.2_r2/services/java/com/android/server/pm/PackageManagerService.java#10379).
- Starting one of the package's activities later clears the stopped state in
  [ActivityStack.java](https://android.googlesource.com/platform/frameworks/base/+/android-4.4.2_r2/services/java/com/android/server/am/ActivityStack.java#1452),
  but that cannot replay boot/shutdown broadcasts, alarms, or initialization already
  missed while the package was stopped.

The V40-V43 route guard force-stopped `com.innioasis.y2` once per second throughout an
alternate-route boot. The Innioasis package is the platform-signed, system-UID stock
application and declares boot/shutdown receivers, services, `DEVICE_POWER`, and wake
permissions. Persistently stopping it is therefore a credible explanation for the
stock UI being launchable later while parts of stock power/USB behavior remain absent.

## V44 Design

### Never mutate stock package state

V44 retains the firmware-owned alternate-route guard but replaces `am force-stop` with
a root process-only loop. It reads the device's known Android 4.4 `ps` columns and sends
`kill -9` only to an exact `com.innioasis.y2` process name or a colon-suffixed child
process.

The guard contains no:

- `am force-stop`;
- `pm disable`;
- `pm set-stopped-state`; or
- package-wide operation against any other process.

Direct process termination does not call PackageManager's stopped-state API. It keeps
the V40 goal of removing stock overlays on Rockbox/Settings routes without making the
stock package ineligible for later lifecycle delivery.

### Narrow boot-image delta

Only the existing `sbin/y2v40routeguard.sh` CPIO entry changes in each of `boot.img`
and `recovery.img`. The legacy path is retained deliberately so the service definitions,
trigger order, and init files remain byte-for-byte unchanged.

V44 preserves:

- the exact V43 `system.img`, Rockbox APK, Java logic, and all 42 native libraries;
- the exact kernels and MTK boot/recovery container labels;
- normal stock `init.rc`, which never starts the alternate-route guard;
- LK button selection and route helper services;
- V39 USB prompt handoff, V42 USB-session scoping, and V41 theme/database safeguards;
- logo, partition tables, secro, cache, and userdata.

## Artifact

```text
12_build_outputs/y2-v44-nonstopping-route-guard.zip
SHA-256 335EA54E0E90B14C0597924D9C01046C2BA494267ABD3672A51D9EEC8545987D
```

Component hashes:

```text
boot.img     9E5FEE21C454BE01324D08AD97B16BA6848014AC55BFB06EEAD20ED0BB687FB4
recovery.img E9FE80114357A1A01A554A153D4D0E2E5428DB68361C7A459C3C33FF893D7365
system.img   8967CBD7BDA627F2B23CAE4A58E737AD277C516E8AF2DBF62E22CEDA25BC6AA7
```

## Offline Validation

- Dedicated V44 checks: 24/24 pass, including an extracted-script equality check.
- Extracted guard POSIX shell syntax: pass with `sh -n`.
- Consecutive complete package builds: byte-identical.
- Generic Y2 package shape: pass; MT6582/eastaeon82; no Y1 markers.
- Changed from V43: `boot.img` and `recovery.img` only.
- Changed CPIO entry in each image: `sbin/y2v40routeguard.sh` only.
- Kernels, init route hooks, and container labels: exact V43 values.
- Normal stock init: exact V43 and contains no alternate-route guard hook.
- New guard: exact stock-process scope; no package-state mutation command.
- V43 sparse system: exact, valid RAW/DONT_CARE layout with no FILL chunks.

Evidence:

```text
Progress logs/v44-offline-validation/v44-structural-validation.md
Progress logs/v44-offline-validation/v44-structural-validation.json
Progress logs/v44-offline-validation/v44-generic-dry-run.md
Progress logs/v44-offline-validation/v44-generic-dry-run.json
Progress logs/v44-offline-validation/v44-reproducibility.md
Progress logs/v44-offline-validation/v44-reproducibility.json
Progress logs/v44-offline-validation/y2v44routeguard-extracted.sh
```

## Mandatory Recovery Baseline

V44 deliberately does not try to repair the package state that may already exist after
V42/V43. Before V44 is considered for a physical flash, use the proven official-stock
recovery workflow and require all of these:

1. Reach the normal stock root UI.
2. Complete three short-power sleep/wake cycles.
3. Confirm whether a three-second power hold opens the power menu.
4. Confirm the configured idle timeout turns the display off normally.
5. Complete one normal stock USB-storage enable/disable cycle.
6. Unplug and complete one more short-power sleep/wake cycle.

If official stock fails any item, do not flash V44. The device/input/system baseline,
not another prototype, must be diagnosed first.

## Staged V44 Physical Test

Use the already-proven complete-ZIP `Download Only` workflow from the project runbook.
Never use `Format All` or `Firmware Upgrade`.

### Gate A - clean V44 stock

1. Flash V44 only after the official-stock baseline passes.
2. Boot with no key and wait 60 seconds at the stock root UI.
3. Complete three short-power sleep/wake cycles.
4. Complete one stock USB enable/disable cycle and one more sleep/wake cycle.

Stop immediately if stock differs from the proven official baseline.

### Gate B - non-stopping Rockbox route

1. Power off fully with the cable disconnected.
2. Cold boot with Volume Down and wait 60 seconds in Rockbox.
3. Complete three Rockbox short-power sleep/wake cycles.
4. Do not test USB yet.

### Gate C - direct regression test

1. Power off fully and boot with no key.
2. Wait 60 seconds at the stock root UI.
3. Complete three short-power sleep/wake cycles.
4. Complete one stock USB-storage cycle and one final sleep/wake cycle.

Gate C is the decisive test of the V40 force-stop hypothesis. Do not proceed to
Rockbox USB, Settings, FASTBOOT, or theme work unless all three gates pass.
