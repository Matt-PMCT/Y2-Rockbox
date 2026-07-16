# V40 physical USB remount-loop evidence

Captured read-only on 2026-07-16 after the second V40 USB storage return produced
a Rockbox/database relaunch loop.

See `../../00_project_docs/Y2_V40_PHYSICAL_USB_FAILURE_AND_V41_PLAN.md` for the
physical pass/fail record, evidence interpretation, and V41 repair priorities.

## Files

- `route-guard-events.txt`: root route-guard history showing stock-process
  suppression during the Rockbox route.
- `y2_boot_state.xml`: persisted Y2 route state at capture time.
- `y2_rockbox_v40_route_isolation_marker.txt`: detailed application lifecycle,
  config, theme, storage, database, and framebuffer markers.
- `y2_rockbox_v40_route_isolation_snapshot.txt`: storage/readability snapshots
  taken at launch/reassert points.

The Android events buffer additionally showed post-return Rockbox PIDs 5146 and
5921 dying without an ActivityManager kill/crash record before the route shield
launched PID 6078. The live events buffer was inspected read-only; it was not
cleared.
