# Y2 Rockbox System Prototype V20 Physical Findings And V21 Plan

Date: 2026-07-14

Status: V20 physically tested; V21 planning only.

## V20 Physical Result

User flashed V20 and reported:

- First boot reached Rockbox.
- The automatic `Database is not ready, update now?` prompt did not appear on first boot.
- The default Rockbox UI/theme looked wrong: plain fallback styling, oversized sparse list, no intended iPod-like theme.
- `Settings -> Theme Settings -> Browse Themes` only showed the stock/default Rockbox themes.
- On reboot, the V20 boot-key option screen briefly appeared but Rockbox took over too quickly to read or use it reliably.
- After reboot, the database prompt returned:
  - `Database is not ready, Update Now?`
- User selected/update-triggered database initialization and Rockbox reached `Committing database [4/10]`.

Physical screenshots:

- `IMG_2926`: Rockbox root menu in plain fallback styling. It is full width, but not the intended PodOne/SNAZZ3/iClassic theme experience.
- `IMG_2927`: `Please enable database. Press any button to continue.` This is likely PictureFlow or a database-dependent route being opened before tagcache is enabled/ready.
- `IMG_2928`: V20 `Y2 Boot` key-capture screen is visible, with the intended mapping text, but only briefly.
- `IMG_2929`: Reboot path still triggers Rockbox's `Database is not ready, Update Now?` dialog.
- `IMG_2930`: Database update/commit is running.

## Marker Files Preserved

Copied from connected Y2 storage:

```text
Progress logs/y2_rockbox_v20_fm_bt_boot_theme_marker_physical_root.txt
Progress logs/y2_rockbox_v20_fm_bt_boot_theme_marker_physical_app.txt
```

Source files on Y2:

```text
F:\y2_rockbox_v20_fm_bt_boot_theme_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v20_fm_bt_boot_theme_marker.txt
```

The two marker files were both `72491` bytes at capture time.

## Marker Interpretation

Confirmed good:

- V20 first boot launched Rockbox.
- The first boot did not auto-enter Database before Rockbox started.
- The boot-key capture activity did appear on reboot.
- Database eventually completed by the final marker pass:
  - `database_idx.tcd` exists, size `257496`
  - `database_tmp.tcd` exists but is reduced to `12` bytes

Theme failure:

- The V20 build intentionally packaged only stock/default Rockbox theme configs:
  - `MacClassic.cfg`
  - `MacClassic-Dark.cfg`
- On-device marker confirms this exact failure mode:

```text
RockboxService:file theme-square-cfg ... iClassic-MOD.cfg exists=false
RockboxService:file theme-square-wps ... iClassic-MOD.wps exists=false
RockboxService:file theme-original-cfg ... iClassic.cfg exists=false
RockboxService:dir rockbox-themes ... files=2 dirs=0
```

- On-device `F:\.rockbox\themes` confirms only:

```text
MacClassic.cfg
MacClassic-Dark.cfg
```

- V20 generated a plain fallback config and did not set a theme:

```text
# y2 config version: 20
selector type: bar (gradient)
statusbar: off
...
```

There are no `wps:`, `sbs:`, `font:`, `iconset:`, or `backdrop:` lines selecting `PodOne`, `SNAZZ3`, or `iClassic-MOD`.

Boot-key failure:

- V20 launches `Y2BootKeyCaptureActivity`, but the screen only waits `3000 ms`.
- The marker shows no keypress was captured before timeout:

```text
Y2BootKeyCaptureActivity:onCreate ...
Y2BootKeyCaptureActivity:applyAction reason=no-button-timeout action=rockbox ...
```

- This matches the user report that the options appear briefly and are quickly overpowered by Rockbox.

Resource-cache failure:

- Even when the marker says `resourcesCurrent=true`, extraction still occurs because `doExtract` is also gated by `arbitraryFileExists=false`:

```text
resourcesCurrent=true doExtract=true
```

- The arbitrary file is `/rocks/credits.rock`; if it is missing from the chosen extraction target, V20 keeps extracting on normal relaunches.

Database prompt regression:

- First boot avoided the prompt, but reboot still hit the prompt while the database was incomplete:

```text
database_idx exists=false
database_tmp exists=true size=441521
```

- The database prompt is still a problem whenever Rockbox resumes/opens a database-dependent route while tagcache is incomplete.

## V21 Direction

V21 should be a rollback/stabilization build, not another feature-expansion build.

## Default Boot Order Of Operations

Current V20 behavior has two boot concepts that need to stay separate:

```text
default_boot
selected_firmware
boot-key actions
```

Definitions:

- `default_boot`: persistent saved default across reboots. Usually `rockbox` or `stock`.
- `selected_firmware`: current boot-session choice. Used by storage reassert logic to know whether Rockbox should be foregrounded again after USB/storage events.
- `boot-key actions`: per-button mappings used by the temporary boot-key capture screen.

Desired V21 boot order:

1. Android sends `BOOT_COMPLETED`.
2. `Y2BootReceiver` records boot timing and starts `Y2BootLaunchService`.
3. `Y2BootLaunchService` waits briefly for storage/input readiness.
4. `Y2BootLaunchService` opens `Y2BootKeyCaptureActivity`.
5. `Y2BootKeyCaptureActivity` displays the boot mapping clearly for `8000-10000 ms`.
6. If no key is held/pressed before timeout:
   - apply `noButtonAction`
   - default V21 mapping: `rockbox`
   - set `selected_firmware=rockbox`
   - launch `RockboxActivity`
7. If MENU is held/pressed:
   - apply `menuAction`
   - default V21 mapping: `stock`
   - set `selected_firmware=stock`
   - finish the boot-key activity and leave stock UI active
8. If Center is held/pressed:
   - apply `centerAction`
   - default V21 mapping: `settings`
   - open `Y2BootSettingsActivity`
   - do not launch Rockbox underneath it
9. If Boot Settings saves changes:
   - save `noButton/menu/center/left/right/play` actions
   - update `default_boot` from the no-button action
   - do not force-launch Rockbox immediately; let the user reboot or explicitly choose Rockbox later
10. Storage/media reassert receivers must not foreground Rockbox while either boot-key capture or Boot Settings is visible.

Practical firmware switching flow:

- Stock -> Rockbox:
  - Reboot with no button if `No Button = Rockbox`, or choose Rockbox from the first-run chooser if no default exists.
- Rockbox -> Stock:
  - Use the Rockbox external entry `Y2 Switch To Stock`, or reboot and hold MENU during the boot-key screen.
- Change defaults/settings:
  - Reboot and hold Center during the boot-key screen, or open `Y2 Boot Settings` from Rockbox external entries.

Center-held Boot Settings requirement:

- Yes, V21 should support Center held/pressed during the boot-key window to open Boot Settings.
- V20 already has this mapping in code, but the `3000 ms` timeout and possible storage-reassert race made it unreliable in practice.
- V21 should make this a primary acceptance test and log every key event while the boot-key screen is active.

Keep from V20:

- Android-level boot-key capture concept.
- Boot mapping goal:
  - No button -> Rockbox
  - MENU -> Stock
  - Center -> Boot Settings
- External Bluetooth/FM entries can remain if they do not interfere, but they are not the V21 priority.
- Root/Shortcuts-first startup from V19/V20.

Revert or fix from V20:

1. Restore packaged community themes.

   V21 should package complete `.rockbox` subtrees again:

   ```text
   13_external_tools/y1-community-themes/iClassic_v1.2_360p/.rockbox
   13_external_tools/y1-community-themes/iClassic_Square_Reworked_360p/.rockbox
   13_external_tools/y1-community-themes/SNAZZ3_360p/.rockbox
   13_external_tools/y1-community-themes/PodOne_360p/.rockbox
   ```

   Do not rely on manual drag/drop for the flash candidate.

2. Set an explicit default theme.

   Use either:

   - conservative rollback default: `iClassic-MOD`, because it fixed V18 Now Playing artwork geometry, or
   - preferred UI test default: `PodOne`, because it is full-width and no-art.

   Given V20 was visually broken, V21 should probably use `iClassic-MOD` as the safe default and include `PodOne`/`SNAZZ3` as selectable themes, unless the next test is specifically a visual layout test.

3. Add a theme-packaging validation gate.

   V21 validation must fail if `rockbox-full.zip` does not contain:

   ```text
   .rockbox/themes/iClassic-MOD.cfg
   .rockbox/wps/iClassic-MOD.wps
   .rockbox/themes/iClassic.cfg
   .rockbox/themes/PodOne.cfg
   .rockbox/wps/PodOne.wps
   .rockbox/themes/SNAZZ3.cfg
   .rockbox/wps/SNAZZ3.wps
   ```

4. Fix boot-key UX timing.

   Current values are too short:

   ```text
   BOOT_LAUNCH_DELAY_MS = 2000
   NO_BUTTON_TIMEOUT_MS = 3000
   ```

   V21 should use a more readable boot screen:

   ```text
   BOOT_LAUNCH_DELAY_MS = 1000-2000
   NO_BUTTON_TIMEOUT_MS = 8000-10000
   ```

   The screen should show a countdown or at least stay long enough to read.

5. Prevent storage reassert from racing boot-key capture.

   During `BOOT_COMPLETED` and while `Y2BootKeyCaptureActivity` is active, ignore `MEDIA_MOUNTED` / `UMS_DISCONNECTED` Rockbox reasserts.

   Add a simple persistent or static state marker:

   ```text
   bootKeyCaptureActive=true
   bootSettingsActive=true
   ```

   Storage receivers and boot launch service should log and skip foregrounding Rockbox while either flag is active.

6. Fix resource extraction cache.

   Do not use `/rocks/credits.rock` as the extraction sentinel for SD extraction if it is not guaranteed to be extracted there.

   V21 should skip extraction when:

   ```text
   y2_resource_version.txt == 21
   ```

   and required packaged theme marker files exist. Use explicit required files instead of `credits.rock`.

7. Harden database startup again.

   If `database_idx.tcd` is missing and `database_tmp.tcd` exists/growing, do not let boot/reassert open a database-dependent screen.

   Keep:

   ```text
   start in screen: root
   default browser: database
   root menu order: shortcuts,database,wps,files,settings,playlists,system_menu
   ```

   But avoid defaulting to PictureFlow or any shortcut that demands a ready database.

8. Consider removing PictureFlow from the first visible shortcut until database is built.

   The `Please enable database` screen likely came from opening a database-dependent item. V21 can keep PictureFlow installed but place stable browsing routes first:

   ```text
   SD Music
   Internal Music
   PictureFlow
   Play SD Music...
   Play Internal Music...
   Shuffle
   ```

9. Improve marker/debug logging.

   V21 marker files should be more useful for video correlation and post-test diagnosis.

   Add marker fields/events:

   ```text
   buildVersion=21
   bootSessionId=<monotonic or timestamp id>
   eventElapsedMs=<SystemClock.elapsedRealtime>
   wallMs=<System.currentTimeMillis>
   activity=<activity/service/receiver>
   action=<event>
   defaultBoot=<value>
   selectedFirmware=<value>
   noButton/menu/center/left/right/play=<mapped actions>
   bootKeyCaptureActive=<true/false>
   bootSettingsActive=<true/false>
   rockboxServiceRunning=<true/false>
   rockboxActivityAttached=<true/false>
   ```

   Boot-key screen logging:

   ```text
   BootKey:onCreate timeoutMs=...
   BootKey:countdown remainingMs=...
   BootKey:onKeyDown keyCode=... repeat=... eventTime=...
   BootKey:onKeyUp keyCode=... eventTime=...
   BootKey:applyAction reason=... action=...
   BootKey:finish reason=...
   ```

   Resource logging:

   ```text
   ResourceCheck: markerVersion=... targetVersion=...
   ResourceCheck: requiredFile path=... exists=... size=...
   ResourceCheck: decision extract/skip reason=...
   ```

   Database logging:

   ```text
   DatabaseState: idxExists=... tmpExists=... tmpSize=... complete=...
   DatabaseGuard: action=allow/avoid reason=...
   ```

   Theme logging:

   ```text
   ThemeState: themesCount=...
   ThemeState: iClassicMOD exists=...
   ThemeState: iClassic exists=...
   ThemeState: PodOne exists=...
   ThemeState: SNAZZ3 exists=...
   ConfigState: activeWps=...
   ConfigState: activeSbs=...
   ConfigState: activeFont=...
   ```

10. Video test guidance.

   User will film the V21 boot. The useful capture is:

   ```text
   power/reboot start -> boot-key screen appears -> no-button timeout or held-button action -> Rockbox/Stock/Boot Settings result
   ```

   For Center-held testing, begin holding Center before the boot-key screen appears and keep holding until either Boot Settings opens or Rockbox takes over. The marker should make this visible as `onKeyDown`/`applyAction center/settings`; if no key is logged, the issue is Android input timing rather than UI display duration.

## V21 Proposed Acceptance Test

After flashing V21:

1. First boot: confirm Rockbox starts and no database prompt appears automatically.
2. Reboot: confirm the boot-key screen stays readable for at least 8 seconds.
3. During boot-key screen, hold MENU and confirm stock remains active.
4. Reboot again, hold Center and confirm Boot Settings opens.
5. Confirm `Settings -> Theme Settings -> Browse Themes` lists:
   - `iClassic`
   - `iClassic-MOD`
   - `PodOne`
   - `SNAZZ3`
6. Confirm the default theme is either the selected V21 default (`iClassic-MOD` for rollback or `PodOne` for visual test), not the plain fallback.
7. Confirm manual Database update can complete without reboot.
8. Confirm `database_idx.tcd` exists after update.
9. Confirm no repeated extraction progress appears on normal reboot once resources are current.
10. Preserve V21 marker files.
