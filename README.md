# Y2 RockBox

Rockbox for the Innioasis Y2, hosted inside its original Android 4.4.2
firmware. The project adds a full-screen Rockbox player, selectable cold-boot
routes, USB mass-storage return, and normal Rockbox theme support while
retaining the stock Y2 interface and a fixed fastboot safety route.

> [!WARNING]
> Firmware flashing can erase user data or make the player unbootable. This
> project is still a release candidate. Do not publish or flash a build unless
> its exact SHA-256 is listed in the release notes and its physical release gate
> has passed. The installed Innioasis Updater 1.1.2 has now been proven to
> hardcode SP Flash Tool `format-download`; it is not a Download Only frontend.
> Do not use the rejected V84 three-partition ZIP with it.

## Supported hardware

The current build is only for:

```text
Device: Innioasis Y2
Official firmware: 3.1.7
Android: 4.4.2 / SDK 19
Platform: MediaTek MT6582
Board: eastaeon82_wet_kk
```

Do not use a Y1 package, a package for another Y2 firmware revision, or files
from a different MediaTek device.

## Current release status

V88 is the current qualified firmware base. Its saved-route readback repair
has passed physically: both Stock and Rockbox choices were saved, verified,
acknowledged and rebooted, and the returned no-button boots used
`route_map_source=saved-settings`. Repeated saved-Stock boots, saved-Stock
Volume-Up Rockbox, and saved-Rockbox no-button boot all dispatched
successfully. The full release regression and rollback gates remain open.

```text
Rejected: y2-v84-required-three-partition-update.zip
Reason: InnioasisUpdater formatted the full eMMC before the selective write
Physically rejected: y2-v85-simple-boot-choice-innioasis-full.zip
Reason: Boot Settings save requests timed out without a root acknowledgement
Physically rejected: y2-v86-boot-save-repair-innioasis-full.zip
Reason: Provider worked; route-map write used unavailable shell command printf
Physically rejected: y2-v87-vendor-shell-save-innioasis-full.zip
Reason: Save passed; early route-map reader still used unavailable printf
Candidate: y2-v88-route-readback-repair-innioasis-full.zip
SHA-256: 40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE
Offline validation: 24/24 checks; byte-for-byte package reproduction passed
Physical saved-route readback: PASSED
Physical regressions/fastboot/rollback: REQUIRED before public release
```

V82, V83, V84's compatibility-gated UI, and the selective V84 ZIP are
rejected. V85 and V86 flashed successfully but failed their physical save
gates. The current build/test handoff is
[Y2_V88_ROUTE_READBACK_REPAIR_BUILD_AND_TEST.md](00_project_docs/Y2_V88_ROUTE_READBACK_REPAIR_BUILD_AND_TEST.md).
The physical evidence result is recorded in
[v88-physical-route-readback-pass](Progress%20logs/v88-physical-route-readback-pass/evidence-summary.md).

## Back up before flashing

1. Copy all music and the complete `.rockbox` directory from both Y2 storage
   volumes to the computer.
2. Preserve any Boot Settings choices, playlists, database files, themes, and
   `config.cfg`.
3. Keep an extracted, hash-verified copy of the official Y2 3.1.7 restore
   package available.
4. Charge the Y2, use a reliable data cable, and avoid USB hubs.
5. Close programs that may claim MediaTek USB devices.

InnioasisUpdater uses SP Flash Tool `format-download`, so every candidate flash
must be treated as a full-device erase. Never rely on internal eMMC as the only
copy of music or settings.

## Flashing

V88 is a complete 12-partition package for InnioasisUpdater 1.1.2. Its unique
filename also prevents reuse of an older extracted-package directory. Do not
rename it to an older version, do not convert it into a selective update, and
do not use the rejected three-partition package.

Flashing is a real device write. Back up first, verify the exact SHA-256 above,
and follow the V88 build/test handoff without improvising retries.

## Planned release assets

A public release is intended to be self-contained. Users should not need to
search the internet for a scatter file, Download Agent, stock image, or other
firmware component. The release bundle must provide:

- the Y2 flasher/installer;
- one complete Y2 Rockbox firmware ZIP;
- SHA-256 checksums;
- a short flash-and-recovery README.

The firmware ZIP is attached as a release asset rather than committed to Git.
Public distribution still depends on confirming permission to redistribute the
vendor firmware and flasher. If that permission is unavailable, the compliant
fallback is a user-side patcher that consumes the user's official Y2 package.

## Cold-boot routes

Start from a fully powered-off Y2. For a button route, hold the button before
pressing Power and keep it held until the normal haptic release cue.

The default map after flashing is:

| Input | Default destination |
|---|---|
| No volume button | Rockbox |
| Volume Up | Y2 stock interface |
| Volume Down | Boot Settings |
| Volume Up + Volume Down | Fixed fastboot safety route |

Boot Settings changes only the normal-boot player. Volume Up automatically
becomes the other player. Volume Down and the both-volume fastboot route are
fixed and are not shown as choices.

## Boot Settings

Boot Settings contains one choice: what starts when no volume button is held.
The screen deliberately stays minimal; the complete button map is documented
here.

1. Cold boot with Volume Down using the default map.
2. Select **Rockbox** or **Y2 Stock** under **Normal boot**.
3. Select **Save & Restart**.
4. Require `Saving...`, followed by `Saved - restarting...`.
5. The Y2 should restart automatically into the selected normal-boot player.
6. Cold boot with Volume Up and require the other player.
7. Cold boot with Volume Down and require Boot Settings.

Saving the already-selected choice is valid and must still be written,
verified, acknowledged, and followed by an automatic restart. If Save times
out, does not restart, or boots with the old choice, stop testing and preserve
the complete SD debug folder.

Fastboot is the low-level USB recovery route used by flashing and repair tools
when Android or the normal player cannot start. It is not part of everyday
playback, so both volume buttons remain a fixed safety shortcut instead of a
Boot Settings option.

## Using Rockbox

- The centre button confirms selections and wakes the display.
- Previous/Next move left and right; the wheel moves through lists.
- Play/Pause controls playback; Back returns to the previous screen.
- Hold Power for roughly three seconds for the normal power action.
- Music is read from the Y2's internal storage and microSD.

After a first flash, allow Rockbox to finish its initial resource and storage
setup before forcing a restart or connecting USB.

## Installing themes

Use themes designed for a 480 × 360 Rockbox screen or known-compatible Y1
360p themes. A complete theme commonly includes files in several directories;
copying only its `.cfg` file is not enough.

1. Boot Rockbox and connect the Y2 to the computer.
2. On the Y2 USB-storage screen, enable USB storage. Rockbox may close while
   its storage is exported; that is expected.
3. Open the exposed internal-storage volume and enable hidden-file display.
4. Back up its existing `.rockbox` directory.
5. Extract the downloaded theme and merge its complete `.rockbox` directory
   into the existing directory at the root of internal storage. Typical paths
   include:

   ```text
   .rockbox/themes/
   .rockbox/wps/
   .rockbox/fonts/
   .rockbox/icons/
   .rockbox/backdrops/
   ```

6. Never replace or delete the whole existing `.rockbox` tree. Merge only the
   new theme's files.
7. Eject every Y2 volume safely on the computer, turn USB storage off if the
   Y2 screen requests it, and disconnect the cable.
8. Wait for storage to remount and Rockbox to return.
9. Open **Settings → Theme Settings → Browse Themes** (called
   **Browse Theme Files** in some builds), select the theme, then cold boot
   once to confirm it persists.

If Rockbox cannot find music or a theme after USB use, disconnect safely and
wait for storage to remount before restarting. Do not edit `.rockbox` while
Rockbox is actively using the volume.

## Recovery and troubleshooting

- Keep the official Y2 3.1.7 package and its original flashing instructions.
- Restore only with the proven manual SP Flash Tool **Download Only** flow.
- Never substitute a preloader from another device.
- A black screen, repeated boot logo, wrong route, missing storage, save
  timeout, crash dialog, or failed power/USB behaviour is a stop condition.
- Power off before removing the diagnostic microSD.
- Copy the complete `Y2_V*_DEBUG` folder and the root marker/snapshot files
  without modifying them. Hash the copy before analysis.

Development evidence and large generated artifacts are deliberately ignored by
Git. See [SAFETY.md](00_project_docs/SAFETY.md) and
[PUBLIC_INSTALL_STRATEGY.md](00_project_docs/PUBLIC_INSTALL_STRATEGY.md) for
the engineering and distribution rules. The concrete pre-publication findings
are in
[PUBLIC_REPOSITORY_CLEANUP_20260726.md](00_project_docs/PUBLIC_REPOSITORY_CLEANUP_20260726.md).
The current operator-ready release test is
[Y2_V88_ROUTE_READBACK_REPAIR_BUILD_AND_TEST.md](00_project_docs/Y2_V88_ROUTE_READBACK_REPAIR_BUILD_AND_TEST.md).

## Repository and licensing status

The intended public model is open source: publish the original source,
patch/build tools, validators, documentation, and a reachable Rockbox fork.
Do not commit vendor firmware, generated firmware ZIPs, APKs, raw device dumps,
private debug evidence, or third-party tools.

Original parent-project code and documentation are licensed under
GPL-2.0-or-later; see [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md). The
modified Rockbox submodule retains its upstream licenses and still needs a
reachable public fork before this repository can be called release-ready.
Until that fork, the physical V83 gate, official-stock rollback, and clean
public export are complete, this remains a private pre-release engineering
workspace.
