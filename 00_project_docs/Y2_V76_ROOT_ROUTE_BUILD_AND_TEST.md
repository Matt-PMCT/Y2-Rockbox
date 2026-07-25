# Y2 V76 Root Route Build and Test

Status: reproducible offline candidate; physical boot and USB validation required.

## What V75 proved

The final V75 SD capture showed that Rockbox itself did not crash. The failure was
ownership around it:

- The init route script attempted an Android broadcast before boot completion. Android
  rejected it with `Cannot broadcast before boot completed`, so Stock HOME started
  first and the Rockbox route arrived much later.
- On the Volume Down path, Boot Settings became foreground, but Stock reclaimed the
  screen about 3.6 seconds later when Android completed booting.
- On USB connect, the Rockbox app UID was denied access to SystemUI's non-exported
  `UsbStorageActivity`. The app nevertheless armed a USB handoff, then ignored the
  unplug return because no media-export event had created a pending return.
- Elapsed-time USB grace and Boot Settings state could survive into the next boot.

The verified SD evidence is preserved at
`E:\Y2-RockBox-evidence\v75-physical-usb-boot-failure-20260722\sd-capture`.

## V76 behavior

V76 keeps the same LK/ramdisk infrastructure and user mappings, but changes the
handoff owner:

- The root `init_shell` route script starts `Y2FirmwareHomeActivity` explicitly with
  the immutable physical route and mapped effective route. It no longer uses the
  pre-boot app broadcast that raced Stock.
- The black route shield remains above Stock while Android finishes vendor boot, then
  launches Rockbox or Boot Settings. Effective Stock routes do not start the shield.
- A root `init_shell` USB broker is installed in normal, factory and recovery boot
  paths. It reads the effective route and starts SystemUI's USB storage Activity only
  for Rockbox.
- An unplug with an armed USB window but no media-export event now triggers one bounded
  Rockbox recovery instead of leaving Stock foreground.
- Starting a firmware route clears stale Boot Settings, boot-key capture and USB grace
  state; completing USB return clears the grace window as well.

The default mapping is:

- No button: Rockbox
- Volume Up: Y2 Stock
- Volume Down: Boot Settings

Boot Settings retains three selectors with `Rockbox`, `Y2 Stock`, and `Boot Settings`
choices, plus `Save & Exit`.

## Preserved exactly

Boot branding work is deliberately deferred. `logo.bin`, `lk.bin`, both boot/recovery
kernels, the system boot animation, native playback libraries and the existing haptic
path are unchanged from V75. OneBitMono remains bundled.

## Artifact

`12_build_outputs/y2-v76-root-route/y2-v76-root-route.zip`

Size: 365,493,538 bytes

SHA-256: `0709F663BB6911D88D894EEA9B432B393DEAB1791CE559EDE39B1C4222C08AD1`

Build with:

```text
wsl bash 00_tools/build_rockbox_y2_v76_root_route_wsl.sh
wsl bash 00_tools/build_y2_rockbox_v76_system.sh
python 00_tools/build_y2_v76_root_route.py
python 00_tools/validate_y2_v76_root_route.py
```

Validation passed 17/17 focused gates plus the generic firmware validator. A second
complete package build reproduced the exact size and SHA-256 above.

## Physical test order

Flash the complete package using **Download Only**. Never use Format All.

1. Cold boot with no button. Rockbox must appear without a HOME chooser or visible
   Stock UI. Confirm OneBitMono is still selected.
2. Sleep and centre-wake five times. Wake must not select the highlighted item. Test
   the three-second power action once.
3. Cold boot holding Volume Up through the haptic. Stock must open cleanly and remain
   foreground.
4. Cold boot holding Volume Down through the haptic. Boot Settings must open cleanly
   and remain foreground. Verify the three mappings, then use `Save & Exit`.
5. Return to no-button Rockbox. Plug USB and confirm the storage screen opens. Enable
   storage and confirm both Windows drives appear. Safely eject both drives, press
   `Turn off USB storage`, and confirm one clean return to Rockbox.
6. Repeat USB storage, safely eject both Windows drives, then unplug the cable. Confirm
   one clean Rockbox return with no Stock foreground, repeated title flashes, or long
   unexplained black screen.
7. Power off before removing the SD card so V76 diagnostics can be captured safely.

Do not begin boot-logo replacement until these boot and USB gates pass.
