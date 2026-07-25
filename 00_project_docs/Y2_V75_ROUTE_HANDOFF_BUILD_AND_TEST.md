# Y2 V75 Route Handoff: Build, Findings and Physical Test

Date: 2026-07-22

Status: offline-complete and reproducible; physical validation required

## What the V74 USB evidence proved

The USB-off title page is a real native Rockbox restart, not Stock pretending to be
Rockbox. On the captured session, storage remounted at approximately 190.95 seconds,
the route owner launched a new Rockbox process, its first framebuffer arrived at
192.77 seconds, and the protection window closed at 192.96 seconds.

The cable-unplug path was different. Legacy `BatteryMonitor` code requested four
Rockbox launches at 0, 50, 150 and 350 milliseconds. Meanwhile the main Rockbox
process cleared the USB-return latch, but the separate `org.rockbox:route` process
kept a cached Android 4.4 SharedPreferences value. It therefore waited for a new frame
that could never arrive from the already-running activity, producing repeated flashes
and the roughly 10–12 second black interval.

## What V75 changes

- Android 4.4 route state is explicitly reloaded across the main and `:route`
  processes, and the route process can complete its own USB return.
- An existing Rockbox activity now sends a readiness signal; the shield no longer
  waits only for a newly created framebuffer.
- The four-shot cable-unplug relaunch is suppressed during the route-owned USB
  handoff. The non-USB fallback is one bounded launch.
- The unexplained black shield is now a dark branded `Rockbox / Restoring storage...`
  handoff while storage/native Rockbox actually restarts.
- The boot script no longer overwrites the physical-button property with the mapped
  destination. It broadcasts `physical_route` and effective `route` separately.
- No-button routing starts at `post-fs-data`, rather than waiting until Android boot
  completion has already exposed Stock HOME.
- Boot Settings uses the same authenticated overlay/readiness ownership as Rockbox.

Rockbox is HOME-like foreground ownership, not an Android package-manager HOME app.
V72's actual HOME declaration caused the chooser/loop behavior. Stock remains the
registered Android HOME because the vendor Android, USB and power boot path depends on
it; early authenticated routing and a system overlay make Rockbox or Boot Settings the
visible owner. This is why V75 can keep Stock's platform services without showing its
UI on a Rockbox route.

## Final artifact

- Package: `12_build_outputs/y2-v75-route-handoff/y2-v75-route-handoff.zip`
- Size: 365,492,240 bytes
- SHA-256: `C5386532B8E7A0FC20E5CB1EC347985D5FF5193643511E3A27C262D46FEA26BD`
- Validation: 15/15 focused checks plus generic Y2 firmware validation
- Reproducibility: two normalized APK builds, two system-image builds and two final
  package builds produced exact matching hashes
- V74 delta: only `boot.img`, `recovery.img` and `system.img`
- `logo.bin`, boot animation, boot/recovery kernels, V65 playback native libraries,
  OneBitMono resources and haptic behavior are retained

## V75 physical test order

Use the complete ZIP with Download Only. Never use Format All.

1. Cold boot with no button. It must go to Rockbox without a HOME chooser or visible
   Stock UI.
2. Cold boot holding Volume Up until the haptic. It must go cleanly to Y2 Stock.
3. Cold boot holding Volume Down until the haptic. It must open Boot Settings.
4. Confirm Boot Settings has exactly No button, Volume Up and Volume Down; each offers
   Rockbox, Y2 Stock or Boot Settings; Save & Exit is the only other button.
5. In Rockbox confirm OneBitMono, sleep/centre wake five times, no accidental Select,
   and the three-second power action.
6. Plug USB, enable storage, confirm both Windows drives, safely eject both, then press
   Turn off USB storage. A brief branded restoring screen is acceptable; Stock UI,
   blank black screens and repeated title cycles are failures.
7. Repeat USB storage, safely eject both drives, then unplug the cable. Rockbox must
   return once without repeated flashes or a 10-second black timeout.

## Boot branding and haptic map

The visible Innioasis sequence is split across two formats:

1. The first bright static logo is in the firmware package's `logo.bin`, written to
   the MediaTek `LOGO` partition at scatter offset `0x04400000`. The file contains a
   MediaTek header at `0x200` and 39 zlib-compressed RGB565 assets. Decoded indices 0
   and 38 are the 480x360 Innioasis logo; indices 1–3 are charging/error graphics.
2. The animated and dim held logos are `/system/media/bootanimation.zip` (internally
   `/media/bootanimation.zip` in `system.img`). Its `desc.txt` is `480 360 13`, with
   `part0` playing 75 JPEG frames once and `part1` holding frame 75 until bootanimation
   exits.
3. Init starts `/system/bin/boot_logo_updater` for the second static boot logo and
   `/system/bin/bootanimation` for the animation.
4. The haptic is not in the GIF, APK or logo files. Early logs show `system_server`
   holding the vibrator wake lock for about 53 ms during WindowManager's early key /
   safe-mode sampling. The hardware path is `/sys/class/timed_output/vibrator/enable`
   with the MediaTek vibrator driver. V75 does not change it.

Replacing the visuals is straightforward but not a raw GIF copy. The custom GIF must
be converted to 480x360 frames and repackaged as a boot animation; an appropriate
static frame must also be RGB565-compressed back into the relevant `logo.bin` slots.
The charging/error slots and haptic code should stay untouched. This should be a
separate branding-only build after V75 proves the boot/USB route stable, so its
partition delta can be audited independently.

Evidence is preserved at:

- `E:\Y2-RockBox-evidence\v74-usb-return-black-handoffs-20260722\sd-capture`
- `E:\Y2-RockBox-evidence\v75-boot-branding-map-20260722`
- `Progress logs/v75-offline-validation/validation.json`
