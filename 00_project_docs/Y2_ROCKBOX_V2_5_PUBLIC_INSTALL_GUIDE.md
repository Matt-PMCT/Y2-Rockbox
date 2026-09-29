# Installing Rockbox Y2 V2.5

V2.5 is a complete, clean-install firmware package based on the official
Innioasis Y2 **Stock 3.2FM** release. It is not an in-place update. Installation
formats the firmware area and resets internal userdata and cache.

## Before starting

1. Confirm the player is an **Innioasis Y2**, not a Y1.
2. Back up every file you want to keep from internal storage and the microSD
   card. The V2.5 install erases internal user data.
3. Remove the microSD card. It is not required for installation.
4. Charge the Y2 and keep a paperclip/pinhole tool nearby.
5. Use a direct USB port and a known-good data cable; avoid hubs.
6. In Updater CE, choose **Install / Restore**, select Rockbox for Y2, and pick
   the release named exactly **V2.5**. For manual selection, browse to the
   unextracted file named `rom_y2.zip`.

Exact physically qualified release identity:

- Size: 361,644,736 bytes
- SHA-256: `bbdd139a9a52f90570ef04dec4aeb143a361a1d28a90f7be6d37d44c554bee9a`

Your starting firmware does not have to be Stock 3.2FM: the complete V2.5
package includes the required Stock 3.2FM partition set. Do not combine files
from different firmware ZIPs.

If Updater CE opens Smart Drop or shows the ZIP as loose files, cancel that
dialog, close and reopen Updater CE, choose **Install / Restore**, and select
the ZIP there. Do not copy the firmware through USB Storage mode.

## macOS

Updater CE does **not** write firmware directly to the Y2 on macOS. It selects
and saves the release, downloads the public Innioasis Y2 Install Tool, and then
hands the installation to that tool. Seeing the **Almost there — one small
step** window is expected and does not mean the update failed.

1. Start with the Y2 powered off and disconnected.
2. Select V2.5 in Updater CE, or browse to `rom_y2.zip` through Install / Restore.
3. In the **Almost there — one small step** window, click **Get Started**.
   Updater CE saves/confirms `rom_y2.zip`, downloads `manufacturer_tool.dmg`,
   and then steps aside. This hand-off is expected.
4. Open the Y2 Install Tool, select the same `rom_y2.zip`, and click Start Flash.
5. Connect the powered-off Y2 only when the tool asks.
6. Leave it connected until the tool explicitly reports completion. A long
   pause near the end can be verification rather than a stalled write.
7. Unplug only after the completion message. While unplugged, press and release
   the pinhole once, then boot normally without holding buttons.

## Windows

1. Start with the Y2 powered off and disconnected.
2. Select V2.5 in Updater CE, or browse to the unextracted `rom_y2.zip` through
   Install / Restore.
3. Confirm the full clean install after checking that backups are complete.
4. Connect the powered-off Y2 only when asked. The physically qualified public
   route completed with one powered-off connection.
5. Leave the Y2 connected while SP Flash Tool is writing. Updater CE 2.0.4 can
   remain on “Loading firmware” and may show an error after the underlying tool
   has already succeeded. Treat the write as complete only when the SP Flash
   Tool console reports `Download Succeeded`, `All command exec done!`, and
   `Disconnect!`. Never unplug merely because the graphical progress appears
   stuck.
6. After those success markers, unplug the Y2, press and release the pinhole once, and boot
   normally without holding buttons.

## Expected first boot

The first boot after a clean write can take a little longer. A normal subsequent
cold boot should reach the responsive Rockbox root in about 28 seconds, show a
clean black Rockbox title, and default to MacClassic-Dark. Persistent upper-screen
artifacts are not expected.

## Quick acceptance checks

- Automatic screen timeout; centre wake; power sleep/wake.
- USB Storage on, mount/eject safely, USB Storage off, clean Rockbox return.
- Boot Settings → Stock → save/restart; Stock Settings → About reports `3.2`
  from the official **3.2FM** baseline.
- Boot Settings → Rockbox → save/restart; clean title and responsive root.

If anything fails, stop and preserve the updater log before retrying. Include
the operating system, starting firmware, exact ZIP hash, and the last visible
prompt when reporting the problem.
