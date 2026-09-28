# Beta V2.5 RC6 Windows physical qualification

Date: 2026-09-28 (Australia/Sydney)

Status: **PASS — exact RC6 Windows write, readback, cold boot, USB and Stock/Rbox runtime gate**

## Exact candidate

- Windows archive: `Y2-Rockbox-Beta-v0.2.5-Windows-UPDATE-ONLY.zip`
- Size: `361551368` bytes
- SHA-256: `8fe4d258ad70994f89113a873356402712b0c8ef258f4c1f6c6d372e510bfc54`
- The archive is byte-identical to the RC6 archive that passed the macOS
  physical gate.
- The guarded write plan contained exactly UBOOT, BOOTIMG, RECOVERY, LOGO and
  ANDROID. It did not write PRELOADER, MBR/EBR, SEC_RO, CACHE, USRDATA, FAT or
  NVRAM, and it did not format the device.

## Starting baseline

The T470 first restored the exact public Stock 3.2 package. Although the public
updater UI incorrectly reported that its helper had stopped, the retained SP
Flash Tool log proves that the restore completed with `S_DONE(0)`, 100 percent
download and `Download Succeeded`. The Y2 then cold-booted to Stock, reached the
language screen and responsive Stock root, reported system version 3.2, and
passed automatic timeout, Centre wake, and Power sleep/wake.

The RC6 guarded prewrite probe subsequently read only the 512-byte logical MBR
at `0x01400000`. It identified Y2 / MT6582 / `eastaeon82_wet_kk`, Stock 3.2.0,
and matched MBR SHA-256
`4be9c92be18ba4169d4b050e18811c6650eab27a487f1c67f4a49efa01cd32a1`.

## Windows write and physical readback

The guarded Windows write completed naturally without retry:

- exit code: `0`
- progress: `100%`
- positive evidence: `Download Succeeded`
- operation: SP Flash Tool Download Only

After a fresh unplug, pinhole and powered-off reconnect, all five mandatory
readbacks passed:

- UBOOT: PASS
- BOOTIMG: PASS
- RECOVERY: PASS
- LOGO: PASS
- ANDROID: PASS (sparse-aware verification)

The ANDROID verifier read `859832320` bytes, compared all `521748480` bytes
represented by sparse RAW/FILL data, ignored only `338083840` explicitly
declared DONT_CARE bytes, and accepted 74 bounded ext4 bookkeeping-byte changes.

Retained Windows evidence root:

`C:\Users\SPYCE\Desktop\Y2-Beta-V2.5-RC6-PENDING-20260923\updater-source\Y2-evidence\Y2-Class-A-20260928T091428Z000000001b50`

## Runtime result

The first updater-attached auto-boot was not used for acceptance. It took the
wrong path while the verifier was waiting, showed a broken title/upper artifacts
and inherited light-theme/haptic preferences from preserved userdata. After the
required complete unplug and pinhole reset, the clean cold boot passed:

- Rbox title appeared cleanly;
- no upper artifacts;
- responsive Rbox root in 28 seconds;
- automatic screen timeout passed;
- Centre wake passed;
- Power sleep and wake passed.

USB storage then passed on Windows:

- the FAT32 storage and expected second Y2 volume appeared;
- Windows eject completed;
- disabling USB storage returned cleanly to foreground Rbox;
- unplugging retained a clean, responsive, artifact-free foreground.

The complete boot-selection regression also passed:

1. Boot Settings appeared cleanly.
2. Saving Stock restarted into responsive Stock 3.2.
3. Stock timeout, Centre wake, and Power sleep/wake passed.
4. Boot Settings appeared cleanly again.
5. Saving Rbox restarted with a clean title and responsive root in approximately
   the same time as the accepted cold boot.
6. No upper artifacts appeared.
7. Normal shutdown completed successfully.

## Installer observation (not a firmware failure)

Windows readback progress was not visible in the updater UI. During the apparent
stall, the ANDROID readback grew to 760217600 bytes (about 88 percent) and then
completed at 859832320 bytes. This explains reports of the updater appearing
stuck near 95 percent. The upstream updater should eventually expose the
readback phase and progress, but this UI limitation did not invalidate the RC6
firmware write or verification.

## Disposition

The exact Beta V2.5 RC6 firmware candidate has now passed both macOS and Windows
physical qualification. The Windows firmware/install/runtime gate is closed.
Do not rebuild or mutate the firmware archive before the final release audit;
publication must bind to the exact size and SHA-256 above.
