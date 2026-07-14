# Y2 Rockbox System Prototype V18 Database Boot Build

Date: 2026-07-14

Status: built and offline-validated

## Purpose

V18 is a stability build focused on the user-reported V17 database/navigation and boot-choice problems.

Primary goals:

- Keep the boot chooser from returning on normal reboot after the user has chosen Rockbox or Stock once.
- Preserve the chosen UI as the default boot target.
- Improve database diagnostics around first launch and native startup.
- Make Database, Shortcuts, PictureFlow, and all-track shuffle routes easier to reach.
- Package `iClassic_Square_Reworked_360p` as the default test theme for the skewed Now Playing artwork issue, while keeping the original iClassic theme as a fallback.

## Source Changes

Boot sequence:

- Marker file renamed to `y2_rockbox_v18_database_boot_marker.txt`.
- Marker writes now de-duplicate canonical paths, so `/sdcard` and `/storage/sdcard0` do not create repeated duplicate marker lines when they resolve to the same storage.
- `BOOT_COMPLETED` no longer resets the selected UI to `unset`.
- A prior V17 `selected=rockbox` or `selected=stock` state is migrated into the persistent default when `default=ask`.
- Selecting Rockbox or Stock in the boot chooser now saves that choice as the default.
- Normal reboot dispatch delay is reduced from about 5 seconds to about 2 seconds.
- If Rockbox is already selected or is the default, V18 launches Rockbox without showing `Y2BootChoiceActivity`.
- If Stock is the default, V18 marks Stock selected and suppresses the chooser.
- The settings dialog now only offers `Boot Rockbox by default` and `Boot Stock by default`; `Ask every boot` is removed from the user-facing path.

Important limitation:

- V18 is still an Android-level boot-management build. It suppresses the Y2 boot chooser during normal remembered/default boot, but it does not implement true held-button-at-power-on chooser logic. That still needs earlier boot, launcher, or input-layer work.

Database and navigation:

- Generated default config is now `# y2 config version: 18`.
- Default root menu order is `database,shortcuts,wps,files,settings,playlists,system_menu`.
- Generated config starts in the database and sets the default browser to database.
- Database scan paths remain focused on likely Y2 music roots: `/storage/sdcard1/Music:/storage/sdcard0/Music:/sdcard/Music:/sdcard`.
- `tagcache_autoupdate` remains enabled.
- Playlist and directory limits are raised to `32000` and `10000`.
- V18 writes `/.rockbox/shortcuts.txt` only if one does not already exist. Generated shortcuts include PictureFlow, SD Music, Internal Music, playlist menu entries, and Shuffle.

Diagnostics:

- Marker logs storage/database state before config handling and before native `main()`.
- Logs include external storage readability/writability, top-level music directory counts, config/shortcut presence, database `.tcd` files, `database_tmp.tcd`, PictureFlow files, and both iClassic theme files.

Theme:

- V18 packages both themes into `rockbox-full.zip`:
  - `13_external_tools/y1-community-themes/iClassic_v1.2_360p/.rockbox`
  - `13_external_tools/y1-community-themes/iClassic_Square_Reworked_360p/.rockbox`
- Generated config uses the Square Reworked theme by default:

```text
wps: /.rockbox/wps/iClassic-MOD.wps
sbs: /.rockbox/wps/iClassic-MOD.sbs
backdrop: /.rockbox/backdrops/iClassic_bd-MOD.bmp
font: /.rockbox/fonts/27-Adobe-Helvetica-Bold.fnt
```

The Square Reworked theme is a test candidate, not a guaranteed artwork fix. The user should verify whether Now Playing album art is still skewed on-device.

## Build Scripts

```text
00_tools/build_rockbox_y2_v18_database_boot_wsl.sh
00_tools/build_rockbox_y2_v18_database_boot.sh
00_tools/build_y2_rockbox_v18_database_boot.sh
```

## Artifacts

Flash package:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v18-database-boot.zip
SHA-256: A45AC2BD9EF6C359BF54751F1B44D743C7DBE212DA9A2A197C3D83C64DAC5D7F
Size: 358,893,214 bytes
```

Rockbox APK/resource artifacts:

```text
12_build_outputs/rockbox-android-y2-v18/rockbox-y2-v18-database-boot.apk
SHA-256: fbeee6c00e4871261bc5199897c5b154c4143c2b928d9f25a0a0c5f3debdd2f8

12_build_outputs/rockbox-android-y2-v18/rockbox-y2-v18-database-boot-full.zip
SHA-256: b91d712d9d337575d7bf1dfe7fb2c8199a4df4f7994a80a86b1d330616764ce7
```

Raw build directory:

```text
12_build_outputs/y2-rockbox-system-prototype-v18-database-boot-fullraw
```

Validation report:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_DATABASE_BOOT_VALIDATION.md
12_build_outputs/y2-rockbox-system-prototype-v18-database-boot-validation.json
```

## Offline Validation

Passed:

- Rockbox Android build completed.
- V18 APK contains the required native libraries.
- `rockbox-full.zip` contains `iClassic-MOD`, original `iClassic`, and `pictureflow.rock`.
- Flashable package was generated.
- `e2fsck -n -f` passed for `system.raw.img`.
- Sparse image analysis reports `has_fill_chunks: false`.
- Firmware validator reports valid Y2 package shape.
- Dumped `/app/Rockbox.apk` matches `Rockbox.v18.apk`.
- Dumped 42 injected `/system/lib/*.so` files match the extracted APK libraries.
- Direct comparison against the proven no-fill base package shows preloader, MBR/EBR, LK, boot, recovery, secro, logo, cache, and userdata are unchanged. The expected modified payload is `system.img`.

System hashes:

```text
system.raw.img SHA-256: 18344AE0FD8C65B1E169FE2A9940E640FFE3EE1F09C511F61FF997F8B823352B
system.img SHA-256:     C03B501EF235AE2F7456FD1FE5FFD59DFFE9100B4EB8D7ED46A5E82DD4E28515
```

## Physical Test Checklist

After flashing V18:

1. First boot after flash should show the Y2 boot chooser if no previous choice exists.
2. Select Rockbox.
3. Confirm Rockbox launches and the marker file appears:

```text
F:\y2_rockbox_v18_database_boot_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v18_database_boot_marker.txt
```

4. Reboot. Expected V18 behavior: Rockbox should auto-launch after about 2 seconds and the Y2 boot chooser should not appear.
5. If Stock is selected as default, reboot should stay in stock and suppress the Y2 boot chooser.
6. Confirm the default theme is `iClassic-MOD` and check whether Now Playing artwork is still skewed.
7. Confirm Database starts or initializes cleanly. If it stays initializing, copy the V18 marker files and note whether `database_tmp.tcd` remains.
8. Check Shortcuts for PictureFlow, SD/Internal Music, playlist menu entries, and Shuffle.
9. Run PictureFlow only after Database has built; if it shows empty/missing art, confirm whether external cover art exists. Embedded-only art still needs extraction/conversion work.

## Physical Test Result Addendum

V18 was physically flashed and tested on 2026-07-14. Results are captured in:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_PHYSICAL_FINDINGS_AND_V19_PLAN.md
Progress logs/y2_rockbox_v18_database_boot_marker_physical_root.txt
Progress logs/y2_rockbox_v18_database_boot_marker_physical_app.txt
```

Summary:

- Boot chooser/default behavior is fixed enough to carry forward.
- `iClassic-MOD` fixed the skewed Now Playing artwork.
- PictureFlow works when external album-art files exist.
- Database startup remains fragile and can trigger Rockbox's standard database-not-ready prompt at boot.
- V19 should not auto-enter Database at startup.
- Marker logs show duplicate launch/reassert churn and repeated resource extraction; V19 should debounce and cache these paths.

## Next-Agent Notes

Continue from this file plus:

```text
00_project_docs/PROGRESS.md
00_project_docs/Y2_ROCKBOX_PATCH_PLAN.md
00_project_docs/handoff/Y2_Rockbox_Codex_Handoff.md
```

Do not start a V19 build until the V18 physical marker files and user results are read.
