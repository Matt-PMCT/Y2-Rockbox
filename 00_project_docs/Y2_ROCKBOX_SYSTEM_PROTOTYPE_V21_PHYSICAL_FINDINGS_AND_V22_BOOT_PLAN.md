# Y2 Rockbox System Prototype V21 Physical Findings And V22 Boot Plan

Date: 2026-07-14

Status: V21 physically tested; V22 planning only.

## Branch Split

Treat the next work as three separate branches, not one combined feature build:

1. Boot sequence and firmware switching reliability.
2. FM radio.
3. Bluetooth.

V22 should be branch 1 only. Do not add new FM radio or Bluetooth behavior in V22. Keep existing menu entries only if they do not affect boot behavior.

PictureFlow buffering and visual polish should also stay out of V22 unless a small change is needed to avoid boot/database prompts. It needs its own later branch because it touches database/art loading behavior.

## V21 Physical Evidence

Inputs reviewed:

```text
Progress logs/y2_rockbox_v21_rollback_stability_marker_physical_root.txt
Progress logs/y2_rockbox_v21_rollback_stability_marker_physical_app.txt
12_build_outputs/v21_video_review/
```

User videos reviewed:

```text
C:\Users\bryce\Downloads\WhatsApp Video 2026-07-14 at 16.36.21.mp4
C:\Users\bryce\Downloads\WhatsApp Video 2026-07-14 at 16.36.25.mp4
C:\Users\bryce\Downloads\WhatsApp Video 2026-07-14 at 16.36.28.mp4
C:\Users\bryce\Downloads\WhatsApp Video 2026-07-14 at 16.36.31.mp4
C:\Users\bryce\Downloads\WhatsApp Video 2026-07-14 at 16.38.08.mp4
```

Generated review sheets:

```text
12_build_outputs/v21_video_review/video01_contact.jpg
12_build_outputs/v21_video_review/video02_contact.jpg
12_build_outputs/v21_video_review/video03_contact.jpg
12_build_outputs/v21_video_review/video04_contact.jpg
12_build_outputs/v21_video_review/video05_contact.jpg
12_build_outputs/v21_video_review/v01_boot_0_35_screen.jpg
12_build_outputs/v21_video_review/v01_db_120_183_screen.jpg
12_build_outputs/v21_video_review/v02_boot_10_64_screen.jpg
12_build_outputs/v21_video_review/v03_bootsettings_0_53_screen.jpg
12_build_outputs/v21_video_review/v04_boot_0_51_screen.jpg
```

## V21 Wins

- First Rockbox launch can reach Rockbox with the intended community theme resources available.
- Theme packaging is fixed compared with V20:
  - `MacClassic`
  - `MacClassic-Dark`
  - `iClassic`
  - `iClassic-MOD`
  - `SNAZZ3`
  - `PodOne`
- V21 resource cache works after first extraction:
  - first pass: `ResourceCheck: decision=extract`
  - later passes: `ResourceCheck: decision=skip reason=marker-current-required-files-present`
- Boot-key countdown is visible and marker-logged at `10000 ms`.
- Center is captured as `keyCode=66`.
- Center-held path opens `Y2BootSettingsActivity`.
- Database eventually completed after manual update:
  - `database_idx.tcd` exists
  - marker reports `databaseFiles=10 complete=true`
- PictureFlow launches and can display the selected album artwork.

## V21 Failures

### Stock Selection Does Not Stay Stock

The MENU/stock route is still broken.

Marker evidence:

```text
BootKey:applyAction reason=back action=stock
BootKey:stock selected
```

But shortly afterward Rockbox resource/config/database startup still occurs, and the videos show Rockbox foregrounding again.

Interpretation:

- The boot-key action can set `selected_firmware=stock`.
- Some later launch/reassert path still starts or resumes Rockbox.
- The stock path must be treated as a hard stop for Rockbox startup.

### Boot Settings Save Relaunches Rockbox

The Center-held path opens Boot Settings correctly, but after `Save & Exit`, Rockbox comes back and shows the database prompt.

Desired behavior:

- Boot Settings should save mappings and return to stock/current screen without launching Rockbox.
- Rockbox should launch only if the selected action is explicitly Rockbox.

### Stock Media Scanner Covers The Boot UI

Videos show stock dialogs over the Y2 boot UI:

```text
Scanning files...
Storage Changed
```

This makes the boot-choice flow unreliable and visually confusing. V22 should make stock-first startup less intrusive by delaying Y2 boot UI until stock scanning calms down, or by avoiding visible boot UI unless it is actually needed.

Important boundary:

- We probably cannot suppress stock firmware's own scanner dialog without modifying stock apps or services.
- V22 can make it less annoying by not fighting it in the foreground and by adding a Rockbox/Y2 menu route to return to Boot Settings later.

### Database Prompt Still Appears During Boot Routes

The videos show:

```text
Database is not ready, Update Now?
```

This appears after Rockbox is wrongly foregrounded from stock or Boot Settings paths.

Interpretation:

- Do not treat this first as a Rockbox database feature problem.
- First fix the boot state machine so Rockbox does not start unless Rockbox was selected.
- For Rockbox-selected boots, V22 should avoid database-dependent startup paths and keep Database update user-driven.

### Active Theme Changed From iClassic-MOD To iClassic

The first Rockbox launch shows `iClassic-MOD v1.2`, but later videos and on-device config show `iClassic v1.1`.

V22 should use the stock public-safe default theme:

```text
MacClassic
```

Keep community themes packaged and selectable, but do not force one as the default. This reduces the public-build delta while boot reliability is being tested.

### PictureFlow Side Covers Are Not Preloaded

User observed that PictureFlow loads cover art for the selected album, but adjacent albums show the fuzzy default/no-cover image until selected.

This is a separate branch after boot reliability. Likely directions:

- inspect PictureFlow image-cache sizing and neighboring-slide preload behavior
- increase the number of adjacent slides cached or decoded
- prebuild/refresh PictureFlow cache after database update
- verify whether missing adjacent art is a cache timing problem or missing/generated art files

Do not mix this into V22 unless the only change is removing PictureFlow from early boot shortcuts to avoid database prompts.

## V22 Goal

V22 should be a small boot-sequence test build.

Primary goal:

```text
Make firmware switching deterministic:
Stock means stock.
Rockbox means Rockbox.
Boot Settings means settings only.
```

V22 should answer one question:

```text
Can the user reliably choose and persist Stock, Rockbox, or Boot Settings without Rockbox unexpectedly taking over?
```

## Proposed V22 Identity

```text
Marker: y2_rockbox_v22_boot_reliability_marker.txt
APK dir: 12_build_outputs/rockbox-android-y2-v22
APK: 12_build_outputs/rockbox-android-y2-v22/rockbox-y2-v22-boot-reliability.apk
Resource zip: 12_build_outputs/rockbox-android-y2-v22/rockbox-y2-v22-boot-reliability-full.zip
Flash package: 12_build_outputs/y2-rockbox-system-prototype-rom-v22-boot-reliability.zip
Raw package dir: 12_build_outputs/y2-rockbox-system-prototype-v22-boot-reliability-fullraw
Build plan: 00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V22_BOOT_RELIABILITY_BUILD_PLAN.md
Build doc: 00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V22_BOOT_RELIABILITY_BUILD.md
Validation doc: 00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V22_BOOT_RELIABILITY_VALIDATION.md
```

## V22 Boot State Model

Use a stricter state machine.

Persistent settings:

```text
default_boot = rockbox|stock
noButtonAction = rockbox|stock|settings|none
menuAction = rockbox|stock|settings|none
centerAction = rockbox|stock|settings|none
leftAction = rockbox|stock|settings|none
rightAction = rockbox|stock|settings|none
playAction = rockbox|stock|settings|none
```

Session state:

```text
bootSessionId
selectedFirmware = unset|rockbox|stock|settings|none
bootUiActive = true|false
bootSettingsActive = true|false
rockboxLaunchAllowed = true|false
rockboxLaunchReason
stockLockoutUntilMs
```

Rules:

1. Only a single method may launch Rockbox.
2. Before any Rockbox launch, check `rockboxLaunchAllowed`.
3. `selectedFirmware=stock` must set `rockboxLaunchAllowed=false`.
4. `selectedFirmware=settings` must set `rockboxLaunchAllowed=false`.
5. Storage/media receivers must never launch Rockbox unless `selectedFirmware=rockbox` and `rockboxLaunchAllowed=true`.
6. Boot Settings save/cancel must not launch Rockbox.
7. Stock selection should finish all Y2 boot UI and leave stock visible.
8. If action is `none`, finish Y2 boot UI and leave stock/current screen visible.

## V22 Boot UI Direction

Use the boot-key screen only for the boot-time hold/action window.

Proposed default mapping:

```text
No button -> Rockbox
MENU -> Stock
Center -> Boot Settings
Left -> None
Right -> None
Play/Pause -> None
```

The Boot Settings screen must let the user edit every held-button action:

```text
No button
MENU
Center
Left
Right
Play/Pause
```

Each action should be selectable from:

```text
Rockbox
Stock
Boot Settings
None
```

Default boot should be derived from the no-button action if it is Rockbox or Stock. If no-button is Settings or None, store the explicit action but keep `default_boot` as the last valid Rockbox/Stock default for compatibility.

## Reducing Stock Scanner Annoyance

V22 should not try to patch stock scanner internals yet.

Safer V22 options:

- Add a boot delay before showing Y2 boot UI so stock scanning has time to appear/settle.
- Do not start Rockbox or Boot Settings while stock scanner dialogs are still likely to be foreground.
- Add a Rockbox external/menu entry for `Y2 Boot Settings`, so the user can adjust mappings after boot without relying only on the boot-time screen.
- Add a stock-selection lockout window after Stock is chosen, for example `60000-120000 ms`, during which all Rockbox reassert attempts are ignored and logged.

Possible later stock branch:

- investigate disabling or backgrounding the stock media scanner from the stock app/service side
- only attempt this after boot switching is stable, because it may affect normal stock music library behavior

## Database Prompt Direction

V22 should avoid automatic database prompting rather than patching Rockbox's database UI globally.

V22 should:

- keep Rockbox startup at root/Shortcuts
- avoid launching PictureFlow or Database automatically
- keep Database update manual
- if database files are incomplete, log it and continue to root/Shortcuts
- optionally remove PictureFlow from the first visible shortcut until database is complete

Do not hide every database prompt globally until the boot state machine is fixed. If Rockbox is intentionally launched and the user manually enters Database, Rockbox's prompt is legitimate.

## Theme Direction

V22 should default to the public-safe stock Rockbox look:

```text
MacClassic
```

Keep these selectable:

```text
MacClassic
MacClassic-Dark
iClassic
iClassic-MOD
PodOne
SNAZZ3
```

The generated V22 default config should use MacClassic resources or omit forced community theme lines if that matches normal Rockbox packaging better. Do not remove the community themes from the resource payload during V22; they are useful for testing and user choice.

## V22 Implementation Checklist

Source-level changes:

1. Bump build/config/resource versions to `22`.
2. Rename marker to `y2_rockbox_v22_boot_reliability_marker.txt`.
3. Add a centralized `canLaunchRockbox(reason)` guard.
4. Route every Rockbox activity/service/reassert launch through the guard.
5. Make `stock`, `settings`, and `none` actions explicitly block Rockbox launch.
6. Add a stock lockout timestamp after Stock is selected.
7. Make Boot Settings save/cancel finish without launching Rockbox.
8. Persist editable per-button actions for no-button, MENU, Center, Left, Right, and Play/Pause.
9. Ensure StorageReceiver only reasserts Rockbox for the current session when selected firmware is Rockbox.
10. Change default theme/config to MacClassic or stock default.
11. Keep community themes packaged and selectable.
12. Avoid automatic Database/PictureFlow entry at startup.

Marker additions:

```text
BootState: selectedFirmware=...
BootState: rockboxLaunchAllowed=...
BootState: stockLockoutUntilMs=...
RockboxLaunchGuard: allow|deny reason=... selectedFirmware=...
BootAction: source=... button=... action=...
BootSettings: save noButton=... menu=... center=... left=... right=... play=...
StorageReceiver: reassert allow|deny reason=...
DatabasePromptGuard: state=... action=avoid-startup-prompt
ThemeDefault: selected=MacClassic
```

## V22 Validation Gates

Offline validation should confirm:

- APK builds.
- Marker string is V22.
- Resource zip contains MacClassic and the selectable community themes.
- Flash package validates as Y2 package shape.
- Sparse `system.img` has no fill chunks.
- Injected `/app/Rockbox.apk` matches source APK.
- Injected `/system/lib/*.so` files match APK libraries.
- Boot guard strings exist in the APK/classes output or source grep.

Physical V22 test should be short and focused:

1. Flash V22.
2. First boot, no button:
   - Boot UI appears only after stock has had time to settle, or remains readable despite scanner dialogs.
   - No button launches Rockbox.
   - Rockbox starts at root/Shortcuts.
   - No database prompt appears automatically.
   - Default theme is MacClassic or stock default.
3. Reboot, hold MENU:
   - Stock remains active.
   - Rockbox does not foreground itself for at least two minutes.
   - Storage/media scanner dialogs may appear, but Y2 must not fight them by launching Rockbox.
4. Reboot, hold Center:
   - Boot Settings opens.
   - Save & Exit does not launch Rockbox.
   - Cancel does not launch Rockbox.
5. Change mappings:
   - Set a non-default mapping, save, reboot, verify the held button follows the saved action.
6. From Rockbox, use `Y2 Switch To Stock`:
   - Stock remains active.
   - Rockbox does not reassert.
7. Preserve marker files:

```text
F:\y2_rockbox_v22_boot_reliability_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v22_boot_reliability_marker.txt
```

## Later Branches

### FM Radio Branch

Start only after V22 boot switching is stable.

Goals:

- confirm whether stock FM activity can be launched reliably
- confirm whether headphones/antenna state is required
- confirm whether audio route works from Rockbox-side launcher entry
- avoid changing boot behavior

### Bluetooth Branch

Start only after V22 boot switching is stable.

Goals:

- confirm stock Bluetooth settings/activity launch
- confirm pairing and reconnect behavior
- confirm Rockbox playback can output to Bluetooth if Android route is active
- avoid changing boot behavior

### PictureFlow Branch

Start after boot, FM, or Bluetooth priority depending on user preference.

Goals:

- diagnose adjacent album-art preload/cache behavior
- increase buffering or cache warming if source supports it
- verify whether missing fuzzy side covers are decode timing, cache size, or missing art files
- avoid changing boot behavior

## Recommendation

Build V22 as a boot-only reliability test. The safest useful change is not more boot UI; it is stricter launch ownership. Once a user chooses Stock, Boot Settings, or None, Rockbox must have no code path that can foreground itself until the next explicit Rockbox choice.
