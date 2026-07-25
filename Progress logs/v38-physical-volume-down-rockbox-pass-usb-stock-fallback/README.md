# V38 Physical Volume Down Pass and USB Stock Fallback

Date: 2026-07-16

## Physical result

- Held Volume Down selected the recovery ramdisk.
- Boot sequence reached the Innioasis logo/splash, briefly showed the stock media/root UI,
  and then launched Rockbox.
- The route marker and live property both reported `route=rockbox`.
- The short V38 init service completed, proving the V37 service-name diagnosis and V38
  correction.

This is the first physical pass of the firmware-owned Volume Down to Rockbox route.

## USB result

On the first USB connection, the stock launcher task came to the foreground instead of
the USB storage activity. The USB storage screen required additional disconnect/connect
cycles.

The preserved log establishes the ordering:

- `00:07:27`: Rockbox receives `UMS_CONNECTED` but V38 deliberately skips reassertion.
- `00:07:31.817`: the already-running stock launcher process explicitly starts
  `com.innioasis.y1.activity.MainActivity`.
- `00:07:34.998`: SystemUI finally starts `UsbStorageActivity` after another connection.
- `00:07:42.313`: vold reports Rockbox has
  `/storage/sdcard0/.rockbox/fonts/21-Adobe-Helvetica-Bold.fnt` open.
- `00:07:42.478`: MountService kills `org.rockbox` to unmount and export the volume.

Rockbox stopping while USB mass storage is active is therefore required by this
Android-hosted design. The defect is the visible stock task and unreliable first prompt,
not the process stop during export.

## V39 direction

- Restore the proven high-priority Rockbox-owned HOME interception as an inert black
  route shield, not an Android key selector.
- Publish the LK-selected route from each ramdisk during `early-init`.
- Keep LK as the only held-button authority.
- Open the non-exported SystemUI USB storage activity from a root recovery-init guard on
  the first configured USB connection.
- Relaunch Rockbox only after exported storage is mounted again.
