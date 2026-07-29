# Y2 V86 Boot Save Repair — Build and Physical Test

## Candidate

```text
File: build-intermediates/y2-v86-boot-save-repair-innioasis-full.zip
Size: 366,781,647 bytes
SHA-256: 6E7E5DA2A39FC86BEA0CEAE32BFE179D0634F7F9304251DA3A28785E6795D7F8
Offline validation: 23/23 passed
Reproducibility: identical SHA-256 across two package builds
Physical status: not yet approved
```

This is a complete 12-partition InnioasisUpdater package. The installed updater
uses SP Flash Tool `format-download`, so flashing erases the device. Back up
music, `.rockbox`, settings, and any other internal-storage files first.

## What V86 changes

- Boot Settings now shows only the title, **Normal boot**, **Rockbox**,
  **Y2 Stock**, and **Save & Restart**.
- The default normal boot remains Rockbox.
- Volume Up automatically starts the player not selected for normal boot.
- Volume Down remains Boot Settings.
- Both volume buttons remain fixed fastboot.
- The root guard exports the device's canonical Android boot classpath before
  invoking `content` or `am`.
- The save helper performs a real provider query during its ready check.
- The helper runs only on the Boot Settings route.
- The exact V86 guard and helper outcome are written where the existing SD
  diagnostic collector can copy them.

## Evidence behind the repair

The physical V85 flash log ends with `Download Succeeded` and `S_DONE(0)` after
all 12 images were written. The SD capture contains two accepted normal-boot
requests, each followed by a 20-second timeout and no root acknowledgement. The
same capture contains 482 Dalvik VM startup failures with:

```text
ERROR: must specify non-'.' bootclasspath
```

V86 repairs that inherited environment before any Java-backed Android shell
command and makes the save-service ready check observable.

## Before flashing

1. Keep the Y2 disconnected.
2. Back up all internal and microSD content needed after a full erase.
3. Verify the candidate ZIP SHA-256 exactly.
4. Confirm the selected file name contains
   `y2-v86-boot-save-repair-innioasis-full`.
5. Do not use or rename the V84 three-partition ZIP.
6. Remove the already-safely-ejected diagnostic SD card from the PC and insert
   it into the powered-off Y2 before the route/save tests.

## Physical gate

1. Flash the complete V86 ZIP with InnioasisUpdater.
2. Require SP Flash Tool to finish with `S_DONE(0)` and `Download Succeeded`.
3. Disconnect and cold boot with no volume button. Require Rockbox.
4. Power off and cold boot with Volume Up. Require Y2 Stock.
5. Power off and cold boot with Volume Down. Require the minimal Boot Settings
   screen.
6. Select **Y2 Stock**, then **Save & Restart**. Require:
   `Saving...`, `Saved - restarting...`, an automatic reboot, then Y2 Stock.
7. Power off and cold boot normally. Require Y2 Stock.
8. Power off and cold boot with Volume Up. Require Rockbox.
9. Power off and cold boot with Volume Down. Select **Rockbox**, then
   **Save & Restart**. Require an automatic reboot into Rockbox.
10. Return to Boot Settings without changing the Rockbox selection. Select
    **Save & Restart** again. An unchanged choice must also save, verify, and
    reboot into Rockbox.
11. Cold boot Volume Up and require Y2 Stock; cold boot Volume Down and require
    Boot Settings.
12. Safely power off, remove the microSD, insert it into the PC, and preserve
    the complete debug folder before further development work.

Stop immediately on a save timeout, missing automatic reboot, wrong player,
boot loop, black screen, flash error, or unexpected storage behavior. Do not
repeat a failed flash or save until the logs are copied.

## Release gate remaining

V86 can be publicly launched only after:

1. the full physical gate above passes;
2. official-stock rollback is reconfirmed;
3. release assets and checksums are prepared;
4. vendor firmware/flasher redistribution permission or a compliant patcher
   path is confirmed;
5. the public GitHub source and Rockbox fork are reachable and license-complete.
