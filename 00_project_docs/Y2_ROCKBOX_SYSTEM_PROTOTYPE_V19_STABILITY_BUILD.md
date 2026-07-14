# Y2 Rockbox System Prototype V19 Stability Build

Date: 2026-07-14

Status: built and offline-validated

## Purpose

V19 is a stability build based on the V18 physical test findings. It keeps the V18 boot-default fix, PictureFlow support, and `iClassic-MOD` theme while reducing startup fragility.

Primary goals:

- Stop auto-entering Database at boot so Rockbox does not show `Database is not ready, update now?` on every startup.
- Keep Database prominent but make entry/update explicit.
- Reduce duplicate storage/boot reassert launches.
- Avoid full resource extraction on every relaunch once V19 resources are current.
- Preserve the V18 Now Playing artwork fix.
- Add marker evidence for V19 resource caching and launch debounce.

## Source Changes

Marker:

- Marker file renamed to `y2_rockbox_v19_stability_marker.txt`.

Startup/config:

- Generated config version is now `# y2 config version: 19`.
- V19 upgrades only Y2-generated configs; non-generated user configs are left alone.
- Root menu order is now:

```text
shortcuts,database,wps,files,settings,playlists,system_menu
```

- Startup screen is now:

```text
start in screen: root
```

- `default browser: database` remains, so Files/browser actions still prefer the database where Rockbox uses that setting.
- `iClassic-MOD` remains the default theme because V18 physically fixed the skewed Now Playing album art.

Shortcuts:

- Generated shortcuts version is now `# y2 shortcuts version: 19`.
- V19 upgrades only Y2-generated shortcuts; user-created shortcuts are left alone.
- Generated shortcuts remain limited to Rockbox-supported shortcut types. Rockbox's manual explicitly says shortcuts into the database are not possible, so V19 does not fake Database or Shuffle Songs database shortcuts.
- Generated shortcut order:

```text
PictureFlow
Music separator
SD Music
Internal Music
Play SD Music...
Play Internal Music...
Shuffle
```

Launch debounce:

- Storage reassert is skipped when Rockbox is already running and has an attached activity.
- Duplicate reassert requests inside a 5-second window are skipped and logged.
- Duplicate Rockbox launches inside a 5-second window are skipped and logged.
- Reassert delay is reduced from 2500 ms to 1000 ms after debounce.

Resource extraction:

- Added `/.rockbox/y2_resource_version.txt`.
- V19 extracts resources on first V19 launch or when the resource marker is missing/stale.
- After successful extraction, V19 writes resource marker version `19`.
- Later launches can skip extraction when resources are current.

Diagnostics:

- Marker logs now include resource marker existence/current state.
- Database files are still logged before config handling and before native startup.

## Build Scripts

```text
00_tools/build_rockbox_y2_v19_stability_wsl.sh
00_tools/build_rockbox_y2_v19_stability.sh
00_tools/build_y2_rockbox_v19_stability.sh
```

## Artifacts

Flash package:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v19-stability.zip
SHA-256: 8450ACFA66428EDB724C3F3BD21D10866104D93FD5C053C35B5952C762ECE8D0
Size: 358,896,623 bytes
```

Rockbox APK/resource artifacts:

```text
12_build_outputs/rockbox-android-y2-v19/rockbox-y2-v19-stability.apk
SHA-256: 56AAEF54D4FE6EC03C55F7A3A78B273FDB0F95FA96AFE4405A9A4130F71BBE83

12_build_outputs/rockbox-android-y2-v19/rockbox-y2-v19-stability-full.zip
SHA-256: F72407EEAFC3B11981B1E95A6E6A122F53989164B5C1C5E04C91F06B1E8AD480
```

Raw build directory:

```text
12_build_outputs/y2-rockbox-system-prototype-v19-stability-fullraw
```

Validation report:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V19_STABILITY_VALIDATION.md
12_build_outputs/y2-rockbox-system-prototype-v19-stability-fullraw/validation.json
```

System hashes:

```text
system.raw.img SHA-256: 76E41D5AB53312B7241C93E5312D77ABDE7115A13F44747615277677719B22AB
system.img SHA-256:     95B04E4D6776ACEC0C30C5366DAF98DD433ADB945E0F81B0212431112E0C07B8
```

## Offline Validation

Passed:

- Rockbox Android build completed.
- Flash package generated successfully.
- Firmware validator reports valid Y2 package shape.
- Changed files vs official stock: `system.img`.
- Changed critical files vs official stock: none.
- `e2fsck -n -f` passed for `system.raw.img`.
- Sparse `system.img` has `has_fill_chunks: false`.
- Dumped `/app/Rockbox.apk` matches the V19 APK.
- Dumped 42 injected `/system/lib/*.so` files match the extracted APK libraries.
- `rockbox-full.zip` contains `iClassic-MOD`, original `iClassic`, and `pictureflow.rock`.

Build warning:

- The APK build emitted existing fullzip/theme packaging warnings about `icons/` directory copies and `24-Terminus-Bold.bdf`. These warnings also appeared in the resource packaging path and did not stop the APK build or validation.

## Physical Test Checklist

After flashing V19:

1. Reboot twice and confirm Rockbox remains default without showing the Y2 chooser.
2. Confirm boot no longer automatically shows `Database is not ready, update now?`.
3. Confirm the first Rockbox screen is the root menu with Shortcuts first.
4. Open Shortcuts and confirm PictureFlow, SD Music, Internal Music, playlist-menu entries, and Shuffle are present.
5. Open Database manually and note whether it initializes without freezing/rebooting.
6. Confirm PictureFlow still launches and shows fixed external album art.
7. Confirm Now Playing album art remains unskewed.
8. Test Now Playing -> Back and record destination.
9. Test center-click wake and compare perceived delay against V18.
10. Preserve V19 marker files:

```text
F:\y2_rockbox_v19_stability_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v19_stability_marker.txt
```

## Boundary

V19 does not add PictureFlow inside the Database menu. Rockbox shortcuts cannot enter Database nodes, and adding a real `Database -> PictureFlow` item should be a later Rockbox menu/source patch after Database startup is stable.
