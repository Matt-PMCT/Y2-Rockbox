# Y2 V39 Physical Results and V40 Route Isolation

Date: 2026-07-16

## V39 physical results

V39 proved all four firmware-owned button routes:

| Buttons held before/during Power | Result |
| --- | --- |
| None | Stock Y2 Android UI |
| Volume Down | Rockbox route |
| Volume Up | Rockbox Boot Settings route |
| Volume Up + Volume Down | LK `FASTBOOT mode...` screen |

The both-volume result appears only after Power is released. This is expected LK input
handling and confirms the fastboot escape route remains intact.

### Rockbox route

Volume Down entered Rockbox without the old language selector or stock root menu first.
The route itself therefore passed. Two Innioasis-owned artifacts remained:

- the media scan/storage-changed dialogs appeared over Rockbox; and
- a narrow portion of the stock status UI remained visible in the upper-right corner.

These were not Rockbox pixels. Live process/activity evidence showed the Innioasis
package still starting its splash and main activities after the fixed route had been
selected.

### USB storage

Connecting USB from Rockbox opened the protected SystemUI USB-storage activity as V39
intended. Enabling mass storage exported the Y2 volumes to the PC and stopped Rockbox
while its runtime volume was unavailable. Turning USB storage off immediately returned
to Rockbox, but the Innioasis media-scan dialog returned as the volume remounted.

After a later unplug, the stock UI covered Rockbox. This initially looked like a reset,
but the logs proved otherwise:

- uptime continued;
- `y2.firmware.route` remained `rockbox`;
- Rockbox received `UMS_DISCONNECTED`; and
- the launch service logged `already-active` and skipped its foreground request because
  the Rockbox service/activity object still existed while paused behind the stock task.

The V39 USB mechanism therefore worked, but its task-foreground test was wrong.

### Boot Settings route

Volume Up selected `y2.firmware.route=settings` and launched
`Y2BootSettingsActivity`. The route passed, but the same Innioasis scan/rescan dialogs,
status overlay, and later stock task were still able to appear.

### Fastboot and visible branding

Both volume buttons kept the device in LK and displayed `FASTBOOT mode...` without the
Innioasis Android logos. Fastboot never loads an Android kernel, Android boot animation,
or Rockbox.

The Rockbox and Boot Settings routes still boot Android. Their early visible sequence is
controlled by multiple layers:

1. `logo.bin` / LK framebuffer;
2. Android boot animation; then
3. the selected Android activity.

V40 does not change `logo.bin` or the boot animation. Route-specific Rockbox branding or
a custom GIF belongs in a later build after route isolation is physically proven. The
desired future behavior is for the Rockbox route to show only Rockbox branding after the
power-on display wakes, while the stock route retains its own branding.

## V40 design

V40 fixes the two faults observed in V39 without changing route selection.

### Root-owned route guard

The Rockbox and Boot Settings init files now start `y2v40routeguard` in the proven root
`init_shell` domain. It accepts only the already-published `rockbox` or `settings` route,
performs an initial `am force-stop com.innioasis.y2`, and repeats that cleanup only if the
stock process returns.

The guard:

- does not disable or uninstall any package;
- does not target SystemUI, Settings, or Rockbox;
- exits if the fixed route changes;
- is absent from normal/no-key stock `init.rc`; and
- leaves the V39 Rockbox-only USB guard unchanged.

The normal stock init file in V40 is byte-identical to V39. An explicit stock launch on
the next no-key boot can start the Innioasis package even though an alternate-route boot
previously force-stopped it.

### Reliable USB return

`Y2BootLaunchService` no longer treats a running Rockbox service as proof that Rockbox is
visible. After an eligible storage-return event it starts the single-task
`RockboxActivity` with `NEW_TASK | CLEAR_TOP | SINGLE_TOP`, bringing either the existing
runtime or a new activity to the foreground.

The rejected app-level `su`, package-manager, and activity-manager foreground attempts
were removed from this path. Firmware root owns stock-task suppression; the Rockbox app
owns only its own activity foreground request.

## V40 artifact

```text
12_build_outputs/y2-v40-route-isolation.zip
SHA-256 B232D654E0A6AF28671F3926426678B05BD43C91623BC0A2E8DB36D377B9729B
```

Component hashes:

```text
boot.img     1287BA77FE4E911CF47835032F0923E1E8623FC50369704E2F6DA955A7884940
recovery.img 6DADE7420DE44FBBD06444DB1C2A24D1D9D927FAD3E21A8EC1DA961FDBFB5AA3
system.img   B8219CEC02AF0B22C7ECE981E3205D75203E64B897230F98BC812ED579C5E89B
Rockbox APK  7A9C0B5283A2204FE2532CF7D3CAE1C1B750189A25ED62A519A87D8C792AD096
```

Changed from V39: `boot.img`, `recovery.img`, and `system.img` only.

Unchanged from V39:

- LK and all four key mappings;
- both kernels and outer boot-image headers;
- `logo.bin` and Android boot-animation resources;
- V39 USB-storage guard;
- preloader, partition tables, secro, cache, and userdata; and
- all 42 native Rockbox libraries, byte-for-byte.

## Offline validation

- V40-specific structural validation: 32/32 pass.
- Package ZIP integrity and exact output membership: pass.
- Generic MT6582/eastaeon82 Y2 package shape: pass; no Y1 markers.
- Boot CPIO delta from V39: only `factory_init.rc` and
  `sbin/y2v40routeguard.sh`.
- Recovery CPIO delta from V39: only `init.rc` and
  `sbin/y2v40routeguard.sh`.
- Normal stock `init.rc`: byte-identical to V39.
- Root guard route restrictions, target package, permissions, ordering, and service-name
  length: pass.
- Kernels, MTK labels, headers, route helper, and V39 USB helper: preserved.
- System sparse image: valid no-fill layout.
- APK dumped from ext4: exact match.
- V40 Java DEX markers present; faulty `already-active` skip absent.
- All 42 native Rockbox libraries: byte-identical to V39.
- Consecutive V40 package builds: byte-identical ZIP and checksum file.

Evidence: `Progress logs/v40-offline-validation/`.

## V40 physical test contract

Do not combine observations. Record a short boot video for each route and stop if the
first stock baseline fails.

1. Flash the complete V40 ZIP using the same proven **Download Only** workflow. Never use
   **Format All**.
2. Cold boot with no volume button held. Stock Y2 Android must load and remain usable.
   This proves the route guard did not leak into normal init.
3. Cold boot with Volume Down held. Innioasis logo/boot animation may still appear in
   V40; that is unchanged branding, not a failure of route isolation.
4. When Android finishes, Rockbox should become the first application UI. Wait at least
   30 seconds. The language selector, stock root menu, media scan/rescan dialogs, and
   upper-right stock status-strip artifact must not appear.
5. Connect USB once. The SystemUI USB-storage screen should replace Rockbox without the
   Innioasis root UI appearing.
6. Enable USB storage and confirm the intended PC volumes mount. Do not disconnect while
   the PC is writing.
7. Turn USB storage off while leaving the cable connected. After remount, Rockbox must
   return to the foreground without the stock scan dialog or root UI.
8. Repeat the enable/disable cycle once. Then safely eject/disable storage, wait for
   Rockbox, and unplug. Rockbox must remain visible; the stock UI must not cover it.
9. Cold boot with Volume Up held. Boot Settings must load and remain visible for at least
   30 seconds without Innioasis scan/rescan dialogs or the stock status/root UI.
10. Cold boot with no key again. Stock UI must still launch after both alternate routes.
11. Finally, hold both volume buttons during Power and confirm the unchanged
    `FASTBOOT mode...` escape route. Use reset/power-off to leave it; do not issue a
    fastboot write command.

After the Android-route tests, preserve when available:

```text
/data/local/tmp/Y2_V40_ROUTE_GUARD/events.txt
y2_rockbox_v40_route_isolation_marker.txt
y2_rockbox_v40_route_isolation_snapshot.txt
```

The V40 acceptance decision is based on the absence of stock overlays and reliable USB
return. The unchanged Innioasis power-on logo/animation is explicitly deferred and must
not be counted as a V40 failure.
