# Innioasis Support Source / BSP Request

Date: 2026-07-15

Subject: Request for Y2 firmware source/BSP details for developer compatibility work

```text
Hello Innioasis Support,

I am working on developer compatibility and recovery-safe firmware customization for the Innioasis Y2 running firmware version 3.1.7.

I already have the official Y2 v3.1.7 firmware package and flashing tool, and I have successfully restored the device with the stock firmware after testing. The stock restore path is working.

I would like to request the engineering source/BSP information for this exact Y2 model and firmware build, especially the boot and key handling parts. The goal is to improve third-party software compatibility and make the device more useful to enthusiasts. Better third-party compatibility would make the Y2 more attractive to advanced users and should help generate more interest and orders for the device.

Could you please provide any of the following for the Y2 firmware 3.1.7 build?

1. Linux kernel source for the exact Y2 firmware build.
2. Device tree / board configuration for `eastaeon82_wet_kk`.
3. LK / Little Kernel bootloader source or board configuration.
4. Preloader keypad/download-mode source or board configuration.
5. Button/keypad matrix mapping for:
   - MENU
   - Centre/select
   - Left
   - Right
   - Play/Pause
   - Volume Up
   - Volume Down
   - Power
6. Boot mode key definitions, including factory key, boot menu key, recovery key, and download key combinations.
7. Boot image build configuration, including ramdisk format and default USB/ADB properties.
8. Any engineering notes for safely restoring or testing preloader, LK, boot, and recovery partitions.
9. The exact Y2 v3.1.7 target files used for the bootloader build, especially:
   - `boot_mode.c`
   - `boot_mode_menu.c`
   - `recovery.c`
   - `mtk_key.c`
   - `cust_key.h`
   - `cust_gpio_usage.h`
   - the project makefile/config for `eastaeon82_wet_kk`
10. Source or protocol documentation for the APT32F/SPT511x front-button controller, including its LK/preloader initialization sequence and I2C register map. The running kernel identifies it on I2C bus 0 at address `0x51` and uses update address `0x60`.
11. Confirmation of the LK load/link map and the symbol/address used for `g_boot_mode` in this exact build.

I am not asking for private user data, DRM keys, paid app content, or anything related to bypassing security services. I am trying to understand the hardware key and boot-mode path so the device can support more third-party development while preserving the stock firmware restore path.

If you cannot provide the full BSP, even the keypad matrix and boot-mode key definitions would be extremely helpful.

Thank you.
```
