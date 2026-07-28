# Y2 RockBox

Rockbox for the Innioasis Y2, hosted inside its original Android 4.4.2
firmware. The project adds a full-screen Rockbox player, selectable cold-boot
routes, USB mass-storage return, and normal Rockbox theme support while
retaining the stock Y2 interface and a fixed fastboot safety route.

> [!WARNING]
> Firmware flashing can erase user data or make the player unbootable. This
> project is still a release candidate. Do not publish or flash a build unless
> its exact SHA-256 is listed in the release notes and its physical release gate
> has passed. Use **Download Only** in SP Flash Tool. Never use **Format All**,
> **Firmware Upgrade**, or the Innioasis automatic updater with a modified
> package.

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

V83 is the current offline-validated candidate. It keeps the near-release V81
behavior and replaces V82's rejected `run-as` private-file bridge with a
single-purpose, caller-UID-gated Android IPC provider for Boot Settings.

```text
Candidate: y2-v83-boot-settings-ipc.zip
SHA-256: C704816312BDC4D156B493D3ED4E319DC225D7CED2934408D28880EF8CEEB63F
Offline validation: 18/18 plus generic package validation passed
Physical validation: REQUIRED before public release
```

V82 failed its physical save gate and must not be flashed or published. The
definitive V83 build/test handoff is
[Y2_V83_BOOT_SETTINGS_IPC_BUILD_AND_TEST.md](00_project_docs/Y2_V83_BOOT_SETTINGS_IPC_BUILD_AND_TEST.md).

## Back up before flashing

1. Copy all music and the complete `.rockbox` directory from both Y2 storage
   volumes to the computer.
2. Preserve any Boot Settings choices, playlists, database files, themes, and
   `config.cfg`.
3. Keep an extracted, hash-verified copy of the official Y2 3.1.7 restore
   package available.
4. Charge the Y2, use a reliable data cable, and avoid USB hubs.
5. Close programs that may claim MediaTek USB devices.

The current development package contains `cache.img` and `userdata.img`.
Treat flashing it as potentially destructive even when SP Flash Tool is set to
Download Only.

## Flashing

These instructions describe the controlled development workflow. Public
releases should eventually use a user-side patcher that accepts the user's own
official firmware rather than redistributing Innioasis images.

1. Extract the candidate ZIP to a short local path. Do not flash from inside
   the ZIP or from a cloud-synchronised directory.
2. Verify the ZIP SHA-256 in PowerShell:

   ```powershell
   Get-FileHash -Algorithm SHA256 .\y2-v83-boot-settings-ipc.zip
   ```

3. Open the proven SP Flash Tool version used for the official Y2 3.1.7
   recovery flow.
4. Choose **Scatter-loading** and select
   `MT6582_Android_scatter.txt` from the extracted candidate.
5. Confirm the target paths all resolve inside that one extracted package.
   Do not mix files from stock, V81, V82, or another directory.
6. Select **Download Only**. Never select **Format All** or
   **Firmware Upgrade**.
7. Power the Y2 off fully and disconnect it from USB.
8. Click **Download**, then connect the powered-off Y2 with the known-good
   cable. Follow the official 3.1.7 driver/connection procedure if Windows
   does not detect the preloader port.
9. Do not touch the cable or computer until SP Flash Tool reports a successful
   completion.
10. Disconnect the Y2 and perform the first cold boot without USB attached.
    The first boot can take longer while Android and Rockbox initialise.

If SP Flash Tool reports a partition, scatter, checksum, or connection error,
stop. Do not retry with formatting enabled.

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

The first three destinations are remappable. The both-volume fastboot route is
deliberately fixed and is not shown as a remappable option.

## Boot Settings

Boot Settings changes which of the first three inputs starts Rockbox, stock, or
Boot Settings.

1. Cold boot with Volume Down using the default map.
2. Assign a destination to No button, Volume Up, and Volume Down.
3. Each destination must be used exactly once. One input must always retain
   Boot Settings, preventing the settings screen from being locked out.
4. Select **Save**.
5. Require `Saving...`, followed by `Saved - restarting...`.
6. The Y2 should restart automatically. Cold boot all three inputs to confirm
   the persisted map.

A duplicate assignment is rejected without changing the saved map. If Save
times out, does not restart, or boots with the old map, stop testing and retain
the debug folder; do not repeatedly press Save.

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
The operator-ready release test is
[V83_PHYSICAL_RELEASE_GATE_CHECKLIST.md](00_project_docs/V83_PHYSICAL_RELEASE_GATE_CHECKLIST.md).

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
