# Y2 Session Handoff: V54 Pre-HOME Route

Date: 2026-07-17 (Australia/Sydney)

## Resume here

The next physical candidate is the complete V54 ZIP. Do not repeat V53 and do not test
another V53 route.

```text
12_build_outputs/y2-v54-prehome-route.zip
SHA-256 3315591077496075BE65C60428953D2235A978C8CA0787EA93D7853FE27A26FF
Size 363,885,696 bytes
```

V54 reproduced byte-for-byte and passes 25/25 final structural/safety checks. Report:
`Progress logs/v54-offline-validation/v54-structural-validation.md`.

## Expected physical state at pause

- The Y2 currently has V53 flashed.
- The last complete V53 no-button stock gate passed.
- The single V53 Volume Down test has finished; do not repeat it.
- The removable SD is in the PC as drive D: and still contains the untouched
  `Y2_V53_DEBUG` source capture.
- A read-only copy is preserved under
  `Progress logs/v53-physical-stock-pass-volume-down-stock-handoff-rockbox/sd-capture-20260717/`.
- No V54 flash has occurred.
- Rockbox USB, Rockbox sleep/wake expansion, Boot Settings, and FASTBOOT remain deferred.

If any of those physical assumptions differ when work resumes, stop and reconcile the
actual device/card state before flashing.

## What V53 physically proved

1. Official stock baseline passed.
2. V53 complete no-key stock gate passed.
3. Volume Down selected the Rockbox ramdisk and Rockbox launched.
4. V53's corrected guard waited for Rockbox foreground, killed one background
   `com.innioasis.y2` PID successfully, and did not enter the V52 relaunch/kill loop.
5. Rockbox emitted `RockboxService:healthy-20s`, with zero rapid failures and no
   relaunch block.
6. The SD-first capture design worked and preserved four complete sessions.

V53 was nevertheless rejected at the no-stock-screen criterion. The logs show:

```text
00:03:50.159  Innioasis splash gains focus
00:03:55.401  boot-complete V53 Rockbox route is received
00:03:55.xxx  Rockbox becomes foreground; guard performs one safe cleanup
```

The visible stock UI was deterministic route timing, not accidental button handling.

## V54 correction and invariants

V54 moves only alternate Settings/Rockbox route dispatch and the fail-safe guard from
`sys.boot_completed` to `post-fs-data`. The route script waits until Package Manager
resolves `org.rockbox`, then broadcasts only the route fixed by LK and the selected
ramdisk.

Unchanged safety properties:

- normal no-key stock still uses its proven boot-complete sequencing;
- Rockbox has zero Android HOME registrations;
- the guard cannot clean stock until the selected target is proven foreground;
- if the target never becomes foreground within 90 seconds, the guard exits without a
  kill;
- LK is exact V53/V52;
- boot and recovery kernels and MediaTek ramdisk labels are unchanged;
- all 42 native Rockbox libraries are exact V42;
- SD-first logs remain active under `Y2_V54_DEBUG`.

Reproduced hashes:

```text
APK       53C29448158480E0A72472FC9C8A4D6371441D0718FE8C1C6AC779566F97EDAE
system    479D3F98E06B431579BDF16B1F975EAF234075715964700749420F8EE862E34E
boot      0ACF5C819084B1C1996473D5507AFE8D5A2EF5EC4FA39B67AD633C4CD071E65F
recovery  6E0AFA719EE0E9FBBBE720C31211DC130A23B193F3CB85E890D74FC318ECA3BB
full ZIP  3315591077496075BE65C60428953D2235A978C8CA0787EA93D7853FE27A26FF
```

## Tomorrow's exact physical sequence

1. Safely eject drive D: and reinstall the removable SD while the Y2 is powered off.
2. Flash the complete `y2-v54-prehome-route.zip` using the same proven full-ZIP
   **Download Only** workflow.
3. Never use **Format All** and do not load individual partition files.
4. Boot with no button and repeat the complete stock gate:
   - stock UI/readiness;
   - idle timeout;
   - three sleep/wake cycles;
   - long-power menu;
   - USB storage;
   - post-unplug sleep/wake and power menu.
5. If anything fails, stop, power off, and preserve `Y2_V54_DEBUG` from the SD.
6. Only if the whole stock gate passes, power off and cold-boot once with Volume Down,
   without USB.
7. Any visible stock UI or popup on that alternate boot is a failure. Do not retry.
8. If Rockbox launches cleanly, confirm only that it is responsive and remains stable;
   do not test sleep/wake or USB.
9. Power off and return the SD to the PC. Preserve `Y2_V54_DEBUG` before any other boot.

## Debugging boundary

Use the removable SD first. Do not connect USB while Rockbox is running. V54 writes:

```text
/data/local/tmp/Y2_V54_DEBUG/<session>/
/storage/sdcard1/Y2_V54_DEBUG/<session>/
```

It also writes direct V54 marker/snapshot files to `/storage/sdcard1`. Root ADB through
a later no-key stock boot is only a fallback if the SD copy is incomplete.

## Recovery artifact

The reproduced complete official stock recovery ZIP remains available if required:

```text
12_build_outputs/y2-official-stock-v3.1.7-20260601-full.zip
SHA-256 AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306
```

## Source and documentation state

- The Rockbox submodule working tree contains the V54 marker identity and route message.
- The main worktree was already intentionally dirty with accumulated project work; do
  not reset or discard unrelated changes.
- Current detailed analysis:
  `00_project_docs/Y2_V53_PHYSICAL_HANDOFF_AND_V54_PREHOME_BUILD.md`.
- Current status is at the top of `README.md`, `00_project_docs/PROGRESS.md`, and
  `00_project_docs/ROADMAP.md`.
- V52 evidence and cause remain under
  `Progress logs/v52-physical-volume-down-logo-loop/adb-recovery-20260717/`.
