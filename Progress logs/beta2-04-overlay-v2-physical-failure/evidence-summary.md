# Beta V2 Item 4 Overlay V2 Physical Failure

Captured: 2026-08-14 AEST

Branch: `beta2/04-rockbox-stock-overlay-suppression`

## Physical result

- The exact guarded V2 flash completed with `STEP:DONE`, `PROGRESS:100`, and
  successful partition-table verification.
- No-button boot reached the Rockbox root UI after approximately 64 seconds.
- USB Storage appeared after about three seconds. Internal `NO NAME` and
  external `SD_CARD` both mounted on macOS and were safely ejected.
- Selecting `Turn off USB storage` left
  `Rockbox Restoring storage...` visible indefinitely. Cable removal did not
  recover the UI.

## Live read-only evidence

- ADB remained available before cable removal.
- Focus was `org.rockbox/.Y2FirmwareHomeActivity` while the route shield stayed
  above it.
- Processes `org.rockbox`, `org.rockbox:route`, and
  `org.rockbox:bootroutes` were alive.
- `/storage/sdcard0` and `/storage/sdcard1` were both mounted read/write.
- The internal marker snapshot copied over ADB was 156,215 bytes with SHA-256
  `1437498C64E90540CBECA4FAF5C1E7781FF12DF6FF887433F0F96C237F77C63A`.

## Exact failure sequence

- At `309398 ms`, `:route` recorded a mounted return candidate.
- A subsequent vendor `MEDIA_UNMOUNTED` event reverted the preference candidate,
  but the volumes remained live and writable; V2's live-mount path was designed
  to tolerate this.
- At `312883 ms`, `:route` prepared Rockbox for
  `route-shield-usb-storage-ready`; at `312975 ms` it launched the activity.
- At `313337 ms`, the new main process reported
  `default=ask selected=unset route=unset effectiveRoute=unset`.
- At `313621 ms`, `RockboxService` denied startup because
  `rockboxLaunchAllowed=false`.
- At `342934 ms`, the route shield logged that readiness was still pending and
  continued waiting. No Rockbox framebuffer could arrive because the service
  had already denied itself.

## Diagnosis

V2's live-storage repair was bypassed by an earlier gate. Android 4.4
cross-process `SharedPreferences` lost or overwrote the authenticated route
between `:route` and the newly created main process. This is the same primitive
that caused V1's stale mount flag, now affecting launch authorization.

No V3 fix may rely on `MODE_MULTI_PROCESS` for authoritative relaunch
permission. Authorization must be serialized by a single process and adopted
before the main-process launch guard executes.
