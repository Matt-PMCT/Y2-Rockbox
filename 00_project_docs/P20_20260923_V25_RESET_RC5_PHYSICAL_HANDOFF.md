# P20 Beta V2.5 Reset RC5 — Physical-Test Handoff

Date: 2026-09-23 (Australia/Sydney)

Status: **SUPERSEDED / REJECTED FOR PUBLICATION** — the recorded conditioned-state
gate passed, but the later mandatory clean-Stock distribution-path test failed.
See `P20_20260923_V25_RC5_CLEAN_STOCK_FAILURE_RC6_PLAN.md`.

> Historical result only: this handoff records an iterative-device pass. It
> must not be cited as clean-install or release qualification. A genuine Stock
> 3.2.0 restore followed by the exact release-wrapper flash produced persistent
> upper artifacts; RC5 is therefore rejected.

## Physical result

The exact RC5 candidate completed all five guarded writes and byte-for-byte
full readbacks, including the decoded 820 MiB Stock 3.2 Android image. It then
passed:

- normal Rockbox boot with clean visible title, normal animation, no upper
  artifacts and responsive root at 28 seconds;
- automatic screen timeout, centre wake and power sleep/wake;
- macOS USB-storage detection, clean USB exit and Rockbox foreground retention
  after unplug;
- Stock root with system version 3.2, responsiveness, automatic timeout,
  centre wake and power sleep/wake;
- the decisive Stock-to-Rockbox round-trip with clean title, normal animation,
  no upper artifacts and responsive root at 28 seconds.

Current-boot evidence is captured under
`build-intermediates/beta-v2.5-stock-3.2.0-reset-rc5/physical-stock-to-rockbox-pass-20260923/`
for boot ID `992aef99-dbc7-4a47-8771-f2d74626ecb6`. It proves:

- the durable record contained `physical_route=stock`, `route=rockbox` and the
  current boot ID;
- RC5 observed a blank volatile property and healed it to `rockbox` at uptime
  4.83;
- parallel cleanup began at 18.16, all five disables succeeded, and
  force-stop/ACK completed at 20.29;
- the presentation guard observed the ACK and released the authenticated clean
  title at 21.64, completing at 21.66.

This closed the RC4 round-trip failure only on the conditioned test device.
The candidate remains local and unpublished and was later rejected by the
clean-Stock distribution-path test.

## Purpose

RC4 passed clean Rockbox boot, runtime, USB and Stock 3.2 gates, but failed the
Stock-to-Rockbox round-trip. Its durable current-boot route record remained
correct while the volatile effective-route property disappeared. That made
cleanup reject an otherwise valid Rockbox boot and held the animation until
the 75-second global bound.

RC5 preserves the exact physically written/read-back RC4 package and makes the
root-owned current-boot route record authoritative. Both the route worker and
presentation guard require matching boot ID and physical route, validate the
recorded route, and heal the volatile property from that record. The guard
clears in-memory route state on every loop so a prior route cannot stick.

## Frozen candidate

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-reset-rc5-TEST-ONLY.zip`
- SHA-256: `eaaddacc76e8a07bddbbbc8f87867c28eabbc10b5487dfbead9cb89e77ad8bb9`
- Physically read-back RC4 base SHA-256: `3c154a219b4e44da909ef29446b8aa64e91a12282a29d47dc21c6e65ac9c66a8`
- Writer manifest SHA-256: `85e567f4652b8f93e15cc9cac2b9bb12778f63a1f8a671e63791247d2bf301d3`
- Approval token: `Y2-V2-STOCK-320-RESET-RC5-EAADDACC`
- Device accessed during build/validation: **no**

Two complete builds produced identical package and writer-manifest hashes.

## Exact delta and safety scope

Relative to RC4, only `boot.img` and `recovery.img` differ. In each ramdisk,
only `sbin/y2v36route.sh` and `sbin/y2v40routeguard.sh` differ. Kernels, device
trees, wrappers, LK, logo, Rockbox runtime, Stock 3.2 system image and scatter
are unchanged.

The guarded writer targets and fully reads back exactly UBOOT, BOOTIMG,
RECOVERY, LOGO and ANDROID. It does not write or erase preloader, partition
tables, NVRAM, cache, userdata, FAT, protected state or MicroSD data. There is
no format, whole-USER erase or automatic retry.

## Offline result

Focused validation passes package identity, deterministic rebuild, ZIP CRC,
internal hashes, exact two-script delta, shell syntax, durable-record
authentication/property healing, parallel cleanup ordering and watchdogs,
exact Stock 3.2 identity, read-only filesystem check and the five-target
state-preserving scope. The pinned writer binding and physical executor both
pass their offline boundaries.

## Historical conditioned-state physical gate (completed, not release-valid)

Start powered off and unplugged. After all five write/readback pairs pass:

1. Cold boot Rockbox with no button: require clean visible title, no upper
   artifacts, responsive root by 30 seconds, timeout, centre wake and power
   sleep/wake.
2. Require clean USB-storage entry/exit and Rockbox foreground after unplug.
3. Enter Boot Settings, select Stock, Save & Restart: require clean Stock 3.2,
   responsiveness, timeout, centre wake and power sleep/wake.
4. Enter Boot Settings again, select Rockbox, Save & Restart: require the same
   clean title/no-artifact/root-by-30-second Rockbox gate. This round-trip is
   the decisive RC5 regression test.

Any readback mismatch, prolonged animation, missing/artifacted title, upper
artifact, root later than 30 seconds, runtime/USB regression or round-trip
failure rejects RC5. Nothing here authorizes publication, upload, Updater CE
submission or creation of `rom_y2.zip`.
