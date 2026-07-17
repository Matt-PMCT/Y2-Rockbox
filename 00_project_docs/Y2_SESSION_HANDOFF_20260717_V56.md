# Y2 Session Handoff: V56 Ready for Controlled Physical Gate

Date: 2026-07-17 (Australia/Sydney)

Superseded after physical testing. Continue from
`00_project_docs/Y2_SESSION_HANDOFF_20260717_V57.md`.

## Resume here

V55 passed its no-key stock boot but failed the first Volume Down route. The complete
SD evidence proves LK selection, the recovery ramdisk, native Binder services, receiver
registration, and storage mount were all correct. The failure was the early route
service environment:

```text
boot class: am.jar
ERROR: must specify non-'.' bootclasspath
JNI_CreateJavaVM failed
```

There were 72 failed Java clients and zero Activity Manager route broadcasts. An
external `expr` counter also blanked, converting the intended five attempts into a
boot-long retry loop.

Evidence:

`Progress logs/v55-physical-volume-down-stock-multisplash/`

Capture integrity:

```text
files=132
bytes=38904040
source_to_copy_sha256_matches=132
mismatches=0
```

The removable SD was safely ejected after capture. Windows reports `D:\` inaccessible.
The tester said official stock would be restored next; do not assume that restore or
its baseline has passed until the tester confirms it.

## V56 physical candidate

```text
12_build_outputs/y2-v56-bootclasspath-bounded-route.zip
Size 363,888,898 bytes
SHA-256 4A2AFE83305C48666061B57DF2FF739BFEC705293C56360CB99E0C040D4089B7

recovery.img
Size 5,793,792 bytes
SHA-256 60BE4CCFBCDFEC0DE32935C61CA7B3003FE146A9455F1AC17D98F559D482DAB2
```

V56 reproduced byte-for-byte across two complete builds:

- both ZIP hashes are identical;
- both archives contain the same 15 members;
- all 15 member hashes match;
- zero mismatches.

The reproduced archive passed 30/30 dedicated checks. The generic offline validator
also confirms a valid complete Y2 package shape, complete official reference, expected
SP Flash layout, and no missing member.

Reports:

```text
Progress logs/v56-offline-validation/v56-reproducibility.md
Progress logs/v56-offline-validation/v56-structural-validation.md
Progress logs/v56-offline-validation/v56-generic-firmware-validation.md
```

## Exact V56 delta

Against exact V55, only `recovery.img` changes. Inside recovery, exactly three scripts
change:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

Verified exact V55:

- every other complete-package member;
- LK and normal-stock `boot.img`;
- `system.img`, APK, and all Rockbox native libraries;
- recovery kernel, static boot-image header fields, and MediaTek `RECOVERY` label;
- recovery `init.rc` and `init.environ.rc`;
- USB guard;
- every other recovery CPIO entry.

## What V56 changes

- Restores the exact `init.environ.rc` Android `BOOTCLASSPATH` before the early `am`
  route client and the foreground guard's reassert client.
- Waits for native package/activity services and the registered
  `Y2FirmwareRouteReceiver`.
- Dispatches immediately when the receiver is registered. It records storage state but
  does not wait for mount because RockboxActivity already has a bounded 20-second
  primary-storage gate.
- Allows two bounded early dispatch attempts.
- Accepts success only if command output contains both `Broadcasting:` and
  `Broadcast completed:`; V55 proved exit code 0 alone is not trustworthy.
- If both early attempts fail, waits at most 90 seconds for boot completion and makes
  one physically proven late-environment fallback attempt.
- Uses shell built-in arithmetic for every affected route, guard, and early-logger
  counter. No changed script calls `expr`.
- Preserves the guard rule: stock cleanup is forbidden until the selected Rockbox
  activity is proven foreground.

## Expanded V56 evidence

V56 writes route and early sessions under:

```text
/data/local/tmp/Y2_V56_DEBUG/<session>/
/storage/sdcard0/Y2_V56_DEBUG/<session>/
/storage/sdcard1/Y2_V56_DEBUG/<session>/
```

The new files distinguish:

- inherited versus repaired environment;
- exact BOOTCLASSPATH jar readability and `am`/`app_process` inventory;
- native receiver readiness;
- every bounded dispatch output and fallback wait;
- first Rockbox foreground or persistent stock focus;
- activity/process/package, power/display/window, properties/storage, dmesg, memory,
  app-marker, guard, input, and filtered/full logcat state;
- explicit success, fail-safe, and bounded-capture completion.

Small checkpoints copy immediately. Growing logcat, input, and dmesg files copy only at
bounded checkpoints and completion, avoiding V55's continuous full-log SD I/O storm.
Route monitoring is bounded to 300 seconds and the independent early logger to 600.

## Exact next physical sequence

Use only complete-package manual **Download Only**. Never use **Format All**, the
automatic updater, or individual partition selections.

1. Finish restoring the complete official-stock package:
   `12_build_outputs/y2-official-stock-v3.1.7-20260601-full.zip`,
   SHA-256
   `AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306`.
2. Boot official stock with no held key and confirm the controlled stock baseline.
3. Fully power off and reinstall the safely ejected removable SD.
4. Flash only the complete V56 ZIP using the same proven full-package Download Only
   workflow.
5. Boot V56 with no held key and pass the complete stock gate: root UI, idle timeout,
   three sleep/wake cycles, long-power menu, USB storage, and post-unplug power.
6. Stop at the first stock-gate failure.
7. Only after that pass, fully power off, disconnect USB, then perform one cold boot
   with Volume Down held using the same proven button procedure.
8. Any visible stock UI, popup, repeated logo, crash, or Rockbox instability is a
   failure for the early-route goal. Do not retry.
9. If Rockbox appears directly, check only responsiveness and stability for at least
   20 seconds. Do not test sleep/wake or USB.
10. Power off, return the SD to the PC, and preserve `Y2_V56_DEBUG` plus inherited
    V55/V54 evidence before any other boot.
