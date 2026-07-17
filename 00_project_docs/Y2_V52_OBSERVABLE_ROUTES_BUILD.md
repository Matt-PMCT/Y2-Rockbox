# Y2 V52 Observable Routes and Diagnostics

Date: 2026-07-16 (Australia/Sydney)

Status: built reproducibly; dedicated validation 34/34 and generic firmware-shape
validation passed; wait for the current official-stock baseline before flashing

## Artifact

- ZIP: `12_build_outputs/y2-v52-observable-routes.zip`
- ZIP SHA-256: `FB678C063B942F8F6EAC3A3F92D30A2A715E42E8B0DA87D87709BC17F18A1716`
- LK SHA-256: `C17FCD4F010F856CE6D0CA11F0D6E886DBAC1A996659C22E51F7B295E0C55E45`
- Boot SHA-256: `5B151A14709A763642ABDB7D7E2382856AFBEB4DF046E0B3B29B7D16D7C1642A`
- Recovery SHA-256: `515DA68BF493856A5520E1E02B9597546B918F349F415C2ECF1B66A93EDDCAB5`
- System SHA-256: `33839DFA1CB97AFD70A9E1C4EB9CF166F4B4FE239073F02A6B64380A7ADE3D79`
- APK SHA-256: `7B0AA2216F500BA5ED2558E786E5B2BF838A1442FC6C822029939223D8D56ADF`

The APK, sparse system image, boot image, recovery image, and complete ZIP matched
across two full build passes.

## Why V52 exists

V51 physically passed the normal stock route: the stock UI appeared normally, idle
timeout and sleep/wake worked, the three-second power menu worked, USB storage appeared
on the second connection, and sleep/wake still worked after USB was turned off and the
cable was unplugged. This is the first clean evidence that removing Rockbox's Android
HOME registration corrected the recent stock-path power failure.

V52 keeps that V51 behavior. It restores the firmware-owned button routes so the next
controlled question can be asked: can Rockbox start with Volume Down, sleep and wake,
then return to a still-working stock route? Boot Settings and Rockbox USB are deliberately
deferred.

## What changed

- Stock still uses the official Innioasis launcher. Rockbox has no Android HOME claim.
- LK is the exact verified V42/V44 button-route image.
- Boot and recovery retain the V44 non-stopping route layout, with only the diagnostic
  scripts replaced.
- The alternate-route guard only ends exact running stock processes. It does not disable
  packages, force-stop packages, or change permanent package state.
- All 42 Rockbox native libraries remain byte-identical to V42.
- Every packaged file other than `lk.bin`, `boot.img`, `recovery.img`, and `system.img`
  is exact official stock.

## Diagnostic files

The primary record is written internally to:

`/data/local/tmp/Y2_V52_DEBUG/<session>/`

V52 retries copies to both `/storage/sdcard0/Y2_V52_DEBUG/<session>/` and
`/storage/sdcard1/Y2_V52_DEBUG/<session>/` at 15, 60, 120, 180, 300, 600, 900, and
1200 seconds, plus a final copy. This avoids the old one-shot problem where logging ran
before the removable card was ready.

Each 20-minute session includes:

- `00-summary.txt`: build, selected route, boot identity, root identity, and USB state.
- `20-logcat-live.txt`: Android and application messages throughout the test.
- `21-input-events-live.txt`: physical key and input events with timestamps.
- `22-state-timeline.txt`: a light power, screen, foreground-app, USB, process, and mount
  sample every 15 seconds.
- `23-copy-events.txt`: whether each internal-to-storage copy succeeded.
- `30` through `35`: deeper timed snapshots of power, display, foreground apps,
  processes, USB, storage, wake locks, alarms, and kernel messages.
- `guard-*.txt` and `usb-*.txt`: alternate-route guard decisions and USB state changes.
- `99-capture-complete.txt`: proof that the bounded capture reached its end.

Latest-session markers are named `y2_v52_stock_latest.txt` and
`y2_v52_rockbox_latest.txt` at the storage root.

## Offline validation

- Complete ZIP integrity, exact members, and read-back passed.
- Only LK, boot, recovery, and system differ from official stock.
- Route LK and base boot/recovery sources match their pinned V42/V44 hashes.
- Boot and recovery kernels and container labels are unchanged.
- The script deltas inside each ramdisk are exact and pass POSIX shell syntax checks.
- Rockbox still has zero Android HOME registrations.
- The compiled HOME activity is unchanged from the physically passing V51.
- Only the V52 marker and route-message classes differ from V51 compiled code.
- All 42 native libraries are exact V42.
- All changed images fit their official partitions.
- Ext4 and sparse-image checks passed; the sparse system contains no FILL chunks.
- Generic Y2 package-shape validation passed.

Reports:

- `Progress logs/v52-offline-validation/v52-structural-validation.md`
- `Progress logs/v52-offline-validation/v52-generic-firmware-validation.md`
- `Progress logs/v52-offline-validation/v52-reproducibility.md`

## Physical test boundary

1. Finish the untouched-stock baseline with the SD installed: normal stock UI, idle
   timeout, three short-power sleep/wake cycles, three-second power menu, USB storage,
   and post-USB/unplugged sleep/wake.
2. Only after that passes, power off and flash the complete V52 ZIP with the proven
   manual SP Flash Tool **Download Only** workflow.
3. Boot V52 with no volume button held. Repeat the same stock checks in the same order.
   Stop at the first failure.
4. Only if the entire V52 stock gate passes, power off and cold-boot while holding
   **Volume Down**. Confirm Rockbox appears without stock UI or storage popups, then run
   three short-power sleep/wake cycles. Do not connect Rockbox USB.
5. Power off, boot with no button held, and recheck the stock UI and power behavior.
6. Stop and preserve the SD logs. Do not test Boot Settings or FASTBOOT in this session.

Never use the Innioasis automatic updater/CLI or **Format All**.
