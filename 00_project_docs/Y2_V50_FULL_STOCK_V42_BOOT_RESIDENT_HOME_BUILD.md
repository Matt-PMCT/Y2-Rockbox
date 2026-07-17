# Y2 V50 Full Stock + V42 Boot + Resident Stock HOME

Date: 2026-07-16 (Australia/Sydney)

Status: physically rejected; stock eventually loaded but short-power sleep/wake still
failed; offline build and validation results remain preserved below

## Artifact

- ZIP: `12_build_outputs/y2-v50-full-stock-v42-boot-resident-home.zip`
- SHA-256: `8CE425C02C73E356D8B0F03BD4D840BE7F1DD6E7D6475CFD4BEB0BE74AE36EB0`
- Boot SHA-256: `1287BA77FE4E911CF47835032F0923E1E8623FC50369704E2F6DA955A7884940`
- System SHA-256: `3AAF4DD8F90D4F6F1B07E02BF5DBB7D5CA50FCD78B769AFA3172CD2383BD53D6`
- APK SHA-256: `B72C524639AA4E6205F6046FA7108D87081F9B57702DE2A51ACD16F843AA3E18`

The APK, sparse system image, and complete ZIP each matched across two independent
rebuilds.

## Isolation boundary

V49 proved that exact V42 boot+system reproduces the normal-stock UI/power fault while
official LK, recovery, and every other firmware file are present. V46 boot-only passed,
V47 system-only retained working power, and V48 LK-only passed.

V50 retains exact V42 boot and changes the V42 APK only at the suspected interaction:
after starting the exact stock `SplashActivity`, the priority-1000 firmware HOME activity
remains resident behind the stock task instead of calling `finish()` and becoming
eligible for repeated HOME resolution. The marker class changes only to give V50 unique
evidence filenames.

Compiled-code comparison proves that the only classes changed from V42 are:

- `org/rockbox/Y2FirmwareHomeActivity`
- `org/rockbox/Y2Marker`

Every other compiled class and all 42 native Rockbox libraries are exact V42. Within the
APK, every non-signature entry except `classes.dex` is exact V42. The V50 system build
replaces only `/app/Rockbox.apk`; it verifies the existing V42 native system libraries
in place without rewriting them.

The full package is official stock except for `boot.img` and `system.img`. LK, recovery,
preloader, scatter, partition tables, logo, secro, cache, and userdata are exact official
Y2 v3.1.7-20260601 files.

## Offline validation

- Complete ZIP integrity and exact member set passed.
- Only boot and system differ from official stock.
- Boot is the exact verified V42 image.
- Compiled APK delta is exactly the HOME activity plus diagnostic marker.
- The V42 `finish()` call is absent from the compiled V50 HOME activity.
- Priority-1000 HOME manifest ownership is preserved.
- All 42 native libraries are byte-identical to V42.
- Injected APK read-back is exact.
- Ext4 check passed.
- Android sparse image uses only RAW and DONT_CARE chunks; no FILL chunks.
- Boot and expanded system fit their official scatter partitions.
- LK, recovery, and scatter are exact official stock.
- Generic Y2 firmware package-shape validation passed.

Reports:

- `Progress logs/v50-offline-validation/v50-structural-validation.md`
- `Progress logs/v50-offline-validation/v50-structural-validation.json`
- `Progress logs/v50-offline-validation/v50-generic-firmware-validation.md`
- `Progress logs/v50-offline-validation/v50-generic-firmware-validation.json`

## Physical gate

1. Reinstall the removable SD before flashing or booting.
2. Restore official stock through the proven manual full-ZIP SP Flash Tool **Download
   Only** workflow.
3. Re-prove stock UI readiness, idle timeout, repeated short-power sleep/wake, long-power
   menu, USB storage, and post-USB/unplugged sleep/wake.
4. Power off and flash the complete V50 ZIP through the same manual **Download Only**
   workflow.
5. Use a normal no-button boot and repeat only that stock gate in the same order.
6. Stop at the first failure. Do not test Rockbox, Boot Settings, a held-button route, or
   another reboot during this isolation gate.

Never use the Innioasis automatic updater/CLI or **Format All**.

## Physical result

V50 reached the stock root UI, but first displayed a black surface with artifacts in the
upper-right corner before the media-scan popup and language-selection screen. Once the
stock UI loaded, short-power sleep/wake still did not work. Testing stopped at that first
power failure before USB or any alternate route.

The V50 resident-HOME change is rejected as a correction. It removed the suspected
finish/re-resolution lifecycle without removing the critical fault. The transient
black/top-right surface is consistent with the same firmware-HOME presentation path
that remained stuck on V47. V51 therefore removes Rockbox's HOME registration entirely
for a normal-stock isolation control while retaining exact V42 boot and native payloads.
