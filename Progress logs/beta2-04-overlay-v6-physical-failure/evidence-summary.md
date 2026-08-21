# Overlay V6 physical result

- Branch: `beta2/04-rockbox-stock-overlay-suppression`
- Build: `beta2-04-overlay-v6`
- Boot ID: `719236ca-d19f-4c19-8bde-836491151cb8`
- Result: partial pass; build remains failed overall

## Passed

- USB-storage screen appeared after approximately three seconds.
- Grey action-button focus behavior worked.
- USB storage enabled normally.
- Turning USB storage off showed `Rockbox restoring storage...` only briefly.
- Rockbox returned to the root UI.
- No upper-right artifacts appeared.
- No `Unfortunately, Y1 has stopped` popup appeared.
- The hidden Stock cleanup request `201432` was acknowledged before the route shield released.

## Failed

After Rockbox returned, the USB-storage screen resurfaced while the cable was still attached. Removing the cable then returned Rockbox to the foreground.

The root broker log identifies the cause. Turning storage off produced a transient USB state cycle:

- `CONFIGURED -> DISCONNECTED` at uptime 183.82 seconds
- hidden Stock cleanup at uptime 184.73 seconds
- `DISCONNECTED -> CONFIGURED` at uptime 185.76 seconds
- root broker started `UsbStorageActivity` again at uptime 186.83 seconds

The broker currently treats every new `CONFIGURED` state as a new cable connection. The short reconfiguration after disabling mass storage is part of the same physical cable session, so it must not reopen the USB UI.

## Required correction

Keep a per-cable-session latch in the root broker. A brief `DISCONNECTED -> CONFIGURED` reconfiguration after storage shutdown must preserve the completed session and suppress UI relaunch. Reset the latch only after `DISCONNECTED` remains stable long enough to prove a physical unplug; the next real cable connection may then open the USB UI once.

Physical SD-card removal also emits `MEDIA_EJECT`. That separate event must not be interpreted as a USB-storage session when the USB connection is not active.
