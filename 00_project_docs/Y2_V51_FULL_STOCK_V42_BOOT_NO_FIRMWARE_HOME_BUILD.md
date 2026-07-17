# Y2 V51 Full Stock + V42 Boot + No Firmware HOME

Date: 2026-07-16 (Australia/Sydney)

Status: built reproducibly; dedicated validation 25/25 and generic firmware-shape
validation passed; normal stock physical gate passed

## Artifact

- ZIP: `12_build_outputs/y2-v51-full-stock-v42-boot-no-firmware-home.zip`
- SHA-256: `C9B217C45A078E0C78F5EFCCE2F6C221C4B510108AB2210684FAE89B17AD7055`
- Boot SHA-256: `1287BA77FE4E911CF47835032F0923E1E8623FC50369704E2F6DA955A7884940`
- System SHA-256: `5F5601E10A83C47F91EDCD0E98A715520D062B3AE7AAD3BABA09334A5A7F151A`
- APK SHA-256: `E97DFC1CD3BEE2D288448379EB36B3CA070E52ECAA9B67E3BD33DED9400F6DE0`

The APK, sparse system image, and complete ZIP each matched across two independent
rebuilds.

## Physical result

V51 booted the stock UI normally. The media-scan popup and language menu appeared, then
the stock root UI, idle timeout, short-power sleep/wake, and the three-second power menu
all worked. USB storage appeared on the second connection. After storage was turned off
and the cable was unplugged, sleep/wake and the power menu still worked.

This accepts the no-firmware-HOME correction for the normal stock route, with the USB
second-connect behavior retained as an explicit caveat. V51 did not test Rockbox, Boot
Settings, FASTBOOT, or return-to-stock.

## Physical trigger

V50 reached the stock root UI, but first showed a black surface with artifacts in the
upper-right corner before the media-scan popup and language selection. Short-power
sleep/wake still failed. Testing stopped before USB or another route.

The resident-HOME change therefore did not correct the critical power fault. The brief
black/top-right surface also ties the V50 handoff to the same firmware-HOME presentation
path seen persistently on V47.

## Isolation boundary

V51 retains exact V42 boot and the V42 system filesystem. It restores the exact compiled
V42 `Y2FirmwareHomeActivity` and removes only that activity's manifest HOME intent
filter. The class remains present but Android can no longer resolve it as HOME.

Expected normal-route effect:

- Android resolves the official Innioasis launcher directly;
- the Rockbox black shield does not become the HOME task;
- Rockbox does not explicitly start the stock `SplashActivity`;
- there should be no black/top-right intermediate surface attributable to the firmware
  HOME component.

Compiled-code comparison proves the only class changed from V42 is the diagnostic
`Y2Marker`. All other compiled classes, including `Y2FirmwareHomeActivity`, and all 42
native Rockbox libraries are exact V42. Within the APK, the only non-signature changes
from V42 are `AndroidManifest.xml` and `classes.dex`.

The V51 system replaces only `/app/Rockbox.apk` in the V42 filesystem. It verifies the
existing V42 native system libraries in place without rewriting them. The full package
uses exact official LK, recovery, preloader, scatter, partition tables, logo, secro,
cache, and userdata.

## Offline validation

- Complete ZIP integrity and exact member set passed.
- Only boot and system differ from official stock.
- Boot is the exact verified V42 image.
- Compiled class delta from V42 is exactly `Y2Marker`.
- Compiled `Y2FirmwareHomeActivity` is byte-identical to V42.
- Manifest contains the activity but zero HOME categories and no HOME priority.
- All 42 native libraries are byte-identical to V42.
- Injected APK read-back is exact.
- Ext4 check passed.
- Android sparse image uses only RAW and DONT_CARE chunks; no FILL chunks.
- Boot and expanded system fit their official scatter partitions.
- LK, recovery, and scatter are exact official stock.
- Generic Y2 firmware package-shape validation passed.

Reports:

- `Progress logs/v51-offline-validation/v51-structural-validation.md`
- `Progress logs/v51-offline-validation/v51-structural-validation.json`
- `Progress logs/v51-offline-validation/v51-generic-firmware-validation.md`
- `Progress logs/v51-offline-validation/v51-generic-firmware-validation.json`

## Completed physical boundary

V51 was used only as a normal-stock isolation control. Its successful result is recorded
in `Progress logs/v51-physical-stock-pass/evidence-summary.md`. V52 is the first candidate
allowed to reintroduce the Volume Down Rockbox route after independently re-passing the
same normal-stock gate.
