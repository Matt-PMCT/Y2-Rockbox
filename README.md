# Y2 RockBox

Rockbox for the Innioasis Y2, hosted inside its original Android 4.4.2
firmware. The project adds a full-screen Rockbox player, selectable cold-boot
routes, USB mass-storage return, and normal Rockbox theme support while
retaining the stock Y2 interface and its guarded updater/recovery path.

> [!WARNING]
> Firmware flashing can erase user data or make the player unbootable. V2.5 is
> a clean full-ROM installation and resets internal userdata and cache. Back up
> first, verify the exact SHA-256 in the release notes, and do not disconnect
> during a write.
>
> **V2.5 is the only release approved for the public Community Updater
> full-ROM route.** Use its exact `rom_y2.zip`; do not rename or substitute the
> older Beta V2 update-only archives.

## Supported hardware

V2.5 is only for:

```text
Device: Innioasis Y2
Firmware baseline: official Stock 3.2FM
Android: 4.4.2 / SDK 19
Platform: MediaTek MT6582
Board: eastaeon82_wet_kk
```

Do not use a Y1 package, a package for another Y2 firmware revision, or files
from a different MediaTek device.

## Current release status

**V2.5** is the current public prerelease. It combines the qualified Rockbox
runtime with the official Innioasis Y2 Stock 3.2FM partition set in a complete
clean-install package for Community Updater.

Exact firmware asset:

```text
rom_y2.zip
361,644,736 bytes
SHA-256 bbdd139a9a52f90570ef04dec4aeb143a361a1d28a90f7be6d37d44c554bee9a
```

That exact archive passed clean Stock 3.2FM installs and the complete physical
matrix on macOS and Windows. Cold boots reached a clean, responsive Rockbox
root in about 28 seconds with MacClassic-Dark, a black title screen and no
persistent upper artifacts. Rockbox/Stock route switching, timeout/wake, USB
Storage, safe eject and clean return passed on both platforms.

Beta V1 remains the stable/default Community Updater entry. Beta V2 remains a
prerelease for existing users and must not receive a `rom_y2.zip` alias.

For historical reference, Beta V2's exact Innioasis-format package is
362,410,130 bytes at SHA-256
`B9F0A4459B3C3DE0E9F5A6C99EC2F3246492EA065E43FF5996A5BEB0777D026E`.
It was reconstructed byte-identically twice, installed through the guarded
P17 writer, and passed the complete cumulative Rockbox, Stock, Boot Settings,
USB, playback, sleep/wake and protected-state regression. The former Updater CE
`rom_y2.zip` derivation at SHA-256
`22195AB5EF775585D73929C05B2FED28BB497C150705A91CC484A02308EB2A46`
is retained only as historical evidence. It is not an approved install asset.

## What is new in V2.5

- Stock mode now uses official Stock 3.2FM and reports system version `3.2`.
- Clean installs default to MacClassic-Dark with a clean black title screen.
- The public package is a complete 13-file full ROM, so it safely satisfies
  Community Updater's full-install contract.
- The exact release package passed macOS and Windows installation, cold boot,
  screen timeout/wake, USB Storage and Stock/Rockbox round-trip testing.
- No microSD card is required for installation or normal boot.

V2.5 retains the Beta V2 Rockbox features:

- Bluetooth Settings, pairing, A2DP playback, media controls, disconnect and
  reconnect work from both Rockbox and Stock.
- Holding Previous/Next seeks within a track. An optional setting lets held
  Volume buttons skip tracks while short presses continue to change volume.
- Time/date changes now write and read back the Y2 RTC without freezing the
  Rockbox UI.
- Rockbox wheel vibration is adjustable from true-off through multiple
  strengths while Stock keeps its independent haptic setting.
- First-connect USB Storage, active USB, safe eject, return, unplug and
  reconnect are stable on both routes without Stock overlays covering Rockbox.
- Clean SPYCE animation, a readable Rockbox title and responsive root complete
  in approximately 28 seconds on the accepted unit.
- Centre wake, improved Now Playing navigation, PictureFlow cache recovery,
  persistent Rockbox/Stock routing and Volume-Down Boot Settings are retained.
- Official Stock rollback, exact runtime recovery and protected-range
  preservation were physically proven before release.

Beta V3 is expected to concentrate on power-down presentation polish, lyrics
and broader 480x360 theme diagnostics, high-resolution FLAC stability, DAC and
wired-audio qualification, the Restart Rockbox/settings audit, database and
playlist line presentation, and the deferred PictureFlow loading polish. FM
work remains dependent on a demonstrably working Y2 vendor firmware baseline.

The complete V2.5 release and installation records are in
[Y2_ROCKBOX_V2_5_RELEASE.md](00_project_docs/Y2_ROCKBOX_V2_5_RELEASE.md) and
[Y2_ROCKBOX_V2_5_PUBLIC_INSTALL_GUIDE.md](00_project_docs/Y2_ROCKBOX_V2_5_PUBLIC_INSTALL_GUIDE.md).

The historical Beta V2 release record and installer-format explanation are in
[Y2_ROCKBOX_BETA_V2_RELEASE.md](00_project_docs/Y2_ROCKBOX_BETA_V2_RELEASE.md)
and
[Y2_BETA_V2_UPDATER_FORMATS.md](00_project_docs/Y2_BETA_V2_UPDATER_FORMATS.md).

Beta V1 uses V88, the latest physically tested firmware. Saved-route
readback, playback, controls, sleep/wake, theme persistence, internal and
microSD playback, USB storage/return, the Stock route, power off and official
stock rollback passed physically.

The reported post-USB scaling concern was SNAZZ3's intentional layout. SNAZZ3
uses a 420-pixel menu viewport with 30-pixel side margins; MacClassic uses
almost the full 480x360 screen. V88's framebuffer remained full-size. V89 is
retained as an unflashed surface-lifecycle hardening experiment and is not the
beta release.

```text
Rejected: y2-v84-required-three-partition-update.zip
Reason: InnioasisUpdater formatted the full eMMC before the selective write
Physically rejected: y2-v85-simple-boot-choice-innioasis-full.zip
Reason: Boot Settings save requests timed out without a root acknowledgement
Physically rejected: y2-v86-boot-save-repair-innioasis-full.zip
Reason: Provider worked; route-map write used unavailable shell command printf
Physically rejected: y2-v87-vendor-shell-save-innioasis-full.zip
Reason: Save passed; early route-map reader still used unavailable printf
Beta V1 base: y2-v88-route-readback-repair-innioasis-full.zip
Release asset: Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip
SHA-256: 40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE
Offline validation: 24/24 checks; byte-for-byte package reproduction passed
Physical saved-route readback: PASSED
Physical playback/controls/sleep/theme/storage/power: PASSED
Physical USB storage and Rockbox return: PASSED
Official-stock rollback: PASSED
Not in release: y2-v89-usb-display-restore-innioasis-full.zip
SHA-256: 58C7D205DFFD211F265515B840EC71A4283D126960D7E86D2632AA0A5361075B
Offline validation: 21/21 checks; generic package shape valid
Reproducibility: APK, system image, and full ZIP passed
Physical status: UNTESTED
```

V82, V83, V84's compatibility-gated UI, and the selective V84 ZIP are
rejected. V85 and V86 flashed successfully but failed their physical save
gates. The release decision and complete beta limitations are in
[Y2_ROCKBOX_BETA_V0.1.0_RELEASE.md](00_project_docs/Y2_ROCKBOX_BETA_V0.1.0_RELEASE.md).

## Back up before flashing

1. Copy all music and the complete `.rockbox` directory from both Y2 storage
   volumes to the computer.
2. Preserve any Boot Settings choices, playlists, database files, themes, and
   `config.cfg`.
3. Keep a hash-verified copy of the official Y2 Stock 3.2FM restore
   package available.
4. Charge the Y2, use a reliable data cable, and avoid USB hubs.
5. Close programs that may claim MediaTek USB devices.

The public full-ROM route uses a complete installation, so every flash
must be treated as a full-device erase. Never rely on internal eMMC as the only
copy of music or settings.

## Flashing

Use Community Updater's **Install / Restore** flow and select the V2.5
`rom_y2.zip` without extracting it. Until the upstream catalogue route is
merged, use Browse Files from Install / Restore; do not use Smart Drop.

On macOS, Community Updater hands installation to the public Innioasis Y2
Install Tool. The “Almost there — one small step” window is expected. On
Windows, connect the powered-off Y2 only when asked and keep it connected until
SP Flash Tool reports `Download Succeeded`, `All command exec done!`, and
`Disconnect!`. Updater CE 2.0.4 can leave its graphical status on “Loading
firmware” or show an error even after those successful console markers.

Follow the complete platform instructions in
[the V2.5 public installation guide](00_project_docs/Y2_ROCKBOX_V2_5_PUBLIC_INSTALL_GUIDE.md).

## Beta V2 release assets

The release folder contains both firmware formats, `README-FIRST.txt`, the
Markdown install guide, the complete corresponding source archive, a sanitized
Updater CE packaging manifest, SHA-256 checksums, the legacy Windows updater,
and license/notice files. Updater CE itself remains available from its upstream
project and is not copied into this repository's source history.

## Historical Beta V1 release assets

The assembled beta folder is self-contained for installation. Users do not
need a separate scatter file, Download Agent, partition image or USB driver
bundle. It contains:

- `README-FIRST.txt`;
- the complete Y2 Rockbox Beta V1 firmware ZIP;
- `InnioasisUpdater_Setup_1.1.2.exe`, including its driver-install stage;
- an illustrated flashing, operation, USB and theme-install PDF;
- `SHA256SUMS.txt`;
- the complete corresponding source archive; and
- the project license and notice.

The firmware ZIP, flasher and other generated assets remain release attachments
rather than Git-tracked source files. The Windows updater is unsigned; users
must verify its published SHA-256 before running it.

## Cold-boot routes

Start from a fully powered-off Y2. For a button route, hold the button before
pressing Power and keep it held until the normal haptic release cue.

The default map after flashing is:

| Input | Default destination |
|---|---|
| No volume button | Rockbox |
| Volume Up | Y2 stock interface |
| Volume Down | Boot Settings |

Boot Settings changes only the normal-boot player. Volume Up automatically
becomes the other player. Volume Down is fixed and is not shown as a choice.
Simultaneously holding both volume buttons is unsupported and unassigned for
the beta; it is not a feature or an acceptance test.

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

Fastboot is not included or advertised as a beta feature. Do not depend on a
both-volume chord. Retain the proven powered-off guarded updater/pinhole restore
procedure for installation and recovery.

## Using Rockbox

- The centre button confirms selections and wakes the display.
- Previous/Next move left and right; the wheel moves through lists.
- Play/Pause controls playback; Back returns to the previous screen.
- Hold Power for roughly three seconds for the normal power action.
- Music is read from the Y2's internal storage and microSD.

After a first flash, allow Rockbox to finish its initial resource and storage
setup before forcing a restart or connecting USB.

## Installing themes

Use themes designed for a 480x360 Rockbox screen or known-compatible Y1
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
9. Open **Settings > Theme Settings > Browse Themes** (called
   **Browse Theme Files** in some builds), select the theme, then cold boot
   once to confirm it persists.

If Rockbox cannot find music or a theme after USB use, disconnect safely and
wait for storage to remount before restarting. Do not edit `.rockbox` while
Rockbox is actively using the volume.

## Recovery and troubleshooting

- Keep the official Y2 3.2FM package and its original flashing instructions.
- Restore with the official complete Y2 package and its InnioasisUpdater
  instructions. The bottom reset/pinhole is the proven powered-off detection
  aid.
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
The current release record is
[Y2_ROCKBOX_V2_5_RELEASE.md](00_project_docs/Y2_ROCKBOX_V2_5_RELEASE.md).

V2.5 is public at
https://github.com/SPYCEMAGIC/Y2-Rockbox/releases/tag/v0.2.5-beta. Its exact
Stock-3.2FM-based full-ROM `rom_y2.zip` is 361,644,736 bytes, SHA-256
`bbdd139a9a52f90570ef04dec4aeb143a361a1d28a90f7be6d37d44c554bee9a`.
The package passed the full clean-install matrix on macOS and Windows and the
public download was independently re-hashed after publication. Community
Updater discovery will point directly to this repository after upstream
manifest PR https://github.com/y1-community/Innioasis-Updater/pull/48 is merged.

## Repository and licensing status

The public model is open source: publish the original source, patch/build
tools, validators and documentation, and attach the complete corresponding
source archive to the binary release. Do not commit vendor firmware, generated
firmware ZIPs, APKs, raw device dumps, private debug evidence or third-party
tools to the source repository.

Original parent-project code and documentation are licensed under
GPL-2.0-or-later; see [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md). The
modified Rockbox submodule retains its upstream licenses. The Beta V1
asset set therefore includes the exact V88 Rockbox source commit as well as the
parent build and validation source. A reachable public repository remains the
preferred long-term source location.
