# Y2 V85 Simple Boot Choice

Date: 2026-07-29 (Australia/Sydney)

Status: source complete; offline validated; physical gate required

## Why V84 was rejected

The preserved V83 physical evidence proves that the save timeout occurred
while a V83 app/system was running with the older V81 root boot guard. V84
responded by adding an exact protocol/build/current-boot compatibility
preflight and disabling Save until it passed.

That preflight was an overcorrection for the user-facing requirement. It
introduced a new failure screen before the user could make the only choice
that matters. V85 removes the compatibility UI and makes the acknowledged
save operation itself the health check.

The debug files from the latest SD session were not copied because the user
required the SD card to be safely ejected before any work. Windows confirmed
that `D: (SD_CARD)` was no longer mounted before source inspection or edits.
The diagnosis above is therefore based on the SHA-256-preserved V83 capture,
the V84 source, the reported V84 compatibility message, and the prior flash
logs already stored on the PC.

## User-facing behavior

Boot Settings has one choice:

- normal power-on starts Rockbox; Volume Up starts Y2 Stock; or
- normal power-on starts Y2 Stock; Volume Up starts Rockbox.

Volume Down always opens Boot Settings. Holding both volume buttons keeps the
fixed fastboot safety route.

Saving an unchanged selection is supported. It submits and verifies the same
root-owned map instead of reporting that nothing changed.

## Save contract

The app submits protocol 3 fields:

```text
protocol_version
boot_id
request_id
normal_boot
reboot
```

The provider accepts only `rockbox` or `stock` from the Rockbox UID. The root
helper accepts only the current Linux boot ID, derives the other player for
Volume Up, fixes Volume Down to `settings`, and writes:

```text
version=1
no_button=<rockbox|stock>
volume_up=<the other player>
volume_down=settings
```

The helper uses a mode-0600 temporary file and atomic rename, rereads all four
fields, sends a matching acknowledgement, and reboots only after the
acknowledgement is stored. There is no world-writable/shared-storage mailbox
and no permissive SELinux change.

The design follows Android's ContentProvider/ContentResolver IPC contract and
the Android 4.4 `content` command's query, insert, and delete operations:

- <https://android.googlesource.com/platform/frameworks/base/+/8486bc1/cmds/content/src/com/android/commands/content/Content.java>
- <https://developer.android.com/guide/topics/providers/content-provider-creating>

## Flash packaging

Do not create or use another selective three-partition archive with
InnioasisUpdater 1.1.2. The installed updater invokes SP Flash Tool with
`format-download`, so the physical candidate must contain the complete
official-stock restore set and an all-12-partition scatter.

Artifact:

```text
build-intermediates/y2-v85-simple-boot-choice-innioasis-full.zip
bytes=366780973
SHA-256=7BFF85B0085D270BF6A03E25E2756D50082FF2AFAA018FA5717E2D3572DF13E5
```

The V85 package changes only `system.img` from the validated V84R1 full base.
Boot, recovery, preloader, partition tables, LK, logo, secro, cache, userdata,
and the official scatter are byte-identical to that base.

## Offline result

The first complete gate passed 16/16 checks:

```text
Progress logs/v85-offline-validation/validation.json
```

This covers the two-option UI, derived/fixed mapping, unchanged-choice save,
protocol 3, caller and current-boot guards, atomic verified root write, V85
marker, APK contents, exact system payloads, ext4 check, complete scatter,
base-image preservation, image hashes, package hash, and shell syntax.

Offline validation cannot prove that this MT6582 device accepts the flash or
that the vendor Android build schedules the root polling loop correctly.

## Physical gate

Do not publish V85 until every item passes:

1. Keep the exact V85 ZIP and SHA-256 together.
2. Confirm the updater lists all 12 selected images including the official
   preloader before connecting the powered-off Y2.
3. Flash once and require SP Flash Tool `Download Succeeded`.
4. Cold boot with Volume Down and require the simplified two-choice screen.
5. Select Rockbox, press Save & Restart, and require an automatic reboot.
6. Require no-button boot to enter Rockbox and Volume Up boot to enter Y2
   Stock.
7. Return with Volume Down, save Rockbox again without changing it, and
   require the same successful acknowledgement and restart.
8. Select Y2 Stock, save, and require no-button boot to enter Y2 Stock and
   Volume Up boot to enter Rockbox.
9. Require Volume Down to continue opening Boot Settings and both volume
   buttons to continue entering the fixed fastboot route.
10. Recheck playback, controls, sleep/wake, three-second power behavior, USB
    round-trip, SD access, and theme persistence.
11. Power off, return the SD card to the PC, and preserve the complete V85
    debug markers before safely ejecting it.
12. Prove one request ID across `received`, `verified`, `acknowledged`, and
    `reboot`, with no timeout or repeated malformed request.
13. Perform one official-stock rollback and require a normal stock boot.

Passing steps 1-12 makes V85 a physical release candidate. Step 13 and the
public repository/history, build instructions, CI, and release metadata are
still required before a public launch.
