# Innioasis Support Email - ADB / APK Install Route

## 2026-07-13 - Sent Email And Support Response

Sent to Innioasis support on 2026-07-13 at 16:17:

```text
I'm working with an Innioasis Y2 running firmware v3.1.7-20260601.

I have the official flashing tutorial and firmware restore path using Innioasis Updater, but I'm trying to confirm whether there is a normal Android app
installation/debugging path available on the Y2 without reflashing firmware.

Could you please tell me if the Y2 supports any of the following?

1. Enabling Developer Options / USB debugging / ADB
2. Installing a normal APK through PackageInstaller
3. Opening APK files from the stock File Manager
4. A hidden settings screen or key combination for app installation/debugging
5. Any official/supported way to sideload a test APK

For context, I can copy an APK to both internal storage and microSD, and the stock File Manager can see the file, but selecting it does not open
PackageInstaller or show an unknown-sources prompt.

I'm not asking for firmware modification instructions. I'm only trying to install a harmless test APK through a supported Android path, if one exists.

Thanks,
Bryce
```

Received from Innioasis support on 2026-07-13 at 19:31:

```text
Hello,
Thank you for your message.
Currently, we can only provide firmware for flashing. The Y Player does not support the installation of other applications. Thank you for your understanding.
```

Follow-up response from Innioasis support after asking whether there is any developer/service/debug route:

```text
Hello,
Y2 does not support downloading third-party apps in APK format.
```

Interpretation:

- Innioasis did not provide an ADB, PackageInstaller, File Manager APK-open, hidden settings, or supported sideload route.
- Treat the normal Android APK install route as vendor-denied unless new independent evidence appears.
- This supports parking ADB/PackageInstaller as a primary workstream, but does not prove any modified firmware package is safe by itself.

## Original Draft

Subject:

```text
Y2 system 3.1.7 - supported way to enable USB debugging / install APK
```

Email:

```text
Hi Innioasis Support,

I have an Innioasis Y2 running system version 3.1.7.

I am trying to understand the supported way to install a normal Android APK or enable USB debugging/ADB on this device. I am not trying to replace the firmware; I want to use the standard Android application install path if one is supported.

I have the official Y2 v3.1.7 firmware package and flashing tutorial. That process appears to be for full firmware recovery/update only, so I do not want to use it for APK installation.

I checked the stock Y2 menus and could not find the normal Android controls:

- Settings opens, but device info only shows storage totals and system version 3.1.7.
- I cannot see a build number, so I cannot unlock Developer options using the normal repeated-click method.
- Developer options and USB debugging are not visible.
- Security / Unknown sources and Applications settings are not visible.
- USB settings only appear to offer USB storage mode.
- The stock File Manager can browse internal storage and SD card, but opening an APK does not show PackageInstaller or any error message.

Could you please confirm:

- Is there a supported or hidden way to enable Developer options / USB debugging on the Y2?
- Is there a supported way to make the Y2 expose ADB over USB?
- Is there a stock Settings screen or button sequence for installing a normal APK?
- Is there a way to launch the Android PackageInstaller from the Y2 file manager?
- Is there a separate File Manager or Applications menu that supports opening APK files?

For context, normal USB currently appears as storage only. The firmware appears to include normal Android PackageInstaller and Development Settings components, but I cannot find the stock UI path to reach them.

I only need the official supported method, not an unsupported firmware modification.

Thank you,
Bryce
```

Do not include unless support asks for technical detail:

```text
The firmware appears to contain Android 4.4 DevelopmentSettings and ADB-capable USB init configurations, but normal boot defaults to mass_storage and ADB secure/off.
```
